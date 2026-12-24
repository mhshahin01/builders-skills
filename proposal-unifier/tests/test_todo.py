import json
import re
import shutil
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

SCRIPTS = Path(__file__).resolve().parents[1] / "scripts"
sys.path.insert(0, str(SCRIPTS))

from proposal_master import anonymous, inclusion
from todo import FILE, check_todo
from validate_proposal import Report, internal_records, validate

OWNED = "Bid manager | 2026-12-20"
QUESTIONS = ("| Item ID | Type | Status |\n| --- | --- | --- |\n")


class TodoTest(unittest.TestCase):
    def setUp(self):
        sandbox = tempfile.TemporaryDirectory()
        self.addCleanup(sandbox.cleanup)
        self.root = Path(sandbox.name).resolve() / "proposal"

    def init(self, kind="both", project="Data Operations", *extra):
        cmd = [sys.executable, "-B", "-X", "utf8", str(SCRIPTS / "init_proposal.py"), str(self.root), "--type", kind,
               "--project", project, "--client", "Example Authority", *extra]
        result = subprocess.run(cmd, capture_output=True, encoding="utf-8", stdin=subprocess.DEVNULL)
        self.assertEqual(0, result.returncode, result.stderr)
        self.manifest = json.loads((self.root / "internal" / "manifest.json").read_text(encoding="utf-8"))
        self.todo = self.root / FILE

    def step(self, number, status, evidence="Checked", owner=OWNED):
        text, count = re.subn(rf"(?m)^(\| {number} \| [^|]+ \|) [^|]* \| [^|]* \| [^|]* \| [^|]* \|$",
                              rf"\1 {owner} | {status} | {evidence} |", self.todo.read_text(encoding="utf-8"), count=1)
        self.assertEqual(1, count)
        self.todo.write_text(text, encoding="utf-8")

    def close_steps(self, *numbers):
        for number in numbers:
            self.step(number, "Complete")

    def dates(self):
        text = self.todo.read_text(encoding="utf-8")
        text = text.replace("buyer due | - |", "buyer due | 2026-12-10 |").replace("Submission due | - |", "Submission due | 2026-12-30 |")
        self.todo.write_text(text, encoding="utf-8")

    def action(self, row):
        text = self.todo.read_text(encoding="utf-8")
        head, table, rest = text.partition("| ID | Step | Action | Source | Owner | Due | Status | Evidence |\n"
                                           "| --- | --- | --- | --- | --- | --- | --- | --- |\n")
        self.assertTrue(table)
        self.todo.write_text(head + table + row + "\n" + rest, encoding="utf-8")

    def internal(self, name, text):
        (self.root / "internal" / name).write_text(text, encoding="utf-8")

    def check(self, release=False):
        report = Report(release)
        check_todo(self.root, self.manifest, report)
        found = {c["check"]: c for c in report.checks}
        return (found["Presales to-do"]["evidence"]["errors"],
                found.get("Presales to-do awaiting completion", {"result": "Passed", "evidence": {"items": []}}))

    def test_init_blankTodo_isOpenInDraftAndBlocksRelease(self):
        self.init()
        for release, expected in ((False, "Partial"), (True, "Failed")):
            errors, waiting = self.check(release)
            self.assertEqual([], errors)
            self.assertEqual(expected, waiting["result"])
        self.assertIn("Step 1: Not started.", waiting["evidence"]["items"])
        self.assertNotIn("Step 6: Not started.", waiting["evidence"]["items"])
        self.assertIn("| Project | Data Operations |", self.todo.read_text(encoding="utf-8"))
        for name in ("README.md", "data-operations-proposal-master.md"):
            self.assertIn(f"]({FILE})", (self.root / name).read_text(encoding="utf-8"))

    def test_checkTodo_technicalOnly_priceStepIsNotApplicable(self):
        self.init("technical")
        self.assertRegex(self.todo.read_text(encoding="utf-8"), r"(?m)^\| 5 \|.*\| Not applicable \| This proposal has no financial part\. \|$")
        self.assertEqual([], self.check()[0])

    def test_checkTodo_priceStepSkippedWithFinancial_fails(self):
        self.init()
        self.step(5, "Not applicable", "No prices")
        self.assertIn("only step 5 can be Not applicable", str(self.check()[0]))

    def test_checkTodo_stepsOneToFiveClosed_passesBeforeSubmission(self):
        self.init()
        self.dates()
        self.close_steps(1, 2, 3, 4, 5)
        errors, waiting = self.check(release=True)
        self.assertEqual([], errors)
        self.assertEqual("Passed", waiting["result"])
        self.action("| TODO-001 | 6 | Upload the files | - | - | - | Open | - |")
        self.assertEqual("Passed", self.check(release=True)[1]["result"])

    def test_checkTodo_stepClosedOutOfOrderOrWithoutProof_fails(self):
        self.init()
        self.step(3, "Complete")
        errors, waiting = self.check()
        self.assertEqual([], errors)
        self.assertIn("Step 3: Complete while step 1, 2 is not", str(waiting["evidence"]["items"]))
        self.step(3, "In progress")
        self.step(1, "Complete", "-")
        self.assertIn("Step 1: Complete needs the proof", str(self.check()[0]))

    def test_checkTodo_openRegisterItem_needsActionAndKeepsStepOpen(self):
        self.init()
        self.internal("open-items.md", QUESTIONS + "| Q-001 | Decision | Decided, pending application |\n| Q-002 | Decision | Resolved |\n")
        self.assertIn("Q-001: open in internal/open-items.md with no action here.", self.check()[1]["evidence"]["items"])
        self.assertNotIn("Q-002", str(self.check()))
        self.action(f"| TODO-001 | 1 | Settle the support hours | Q-001 | {OWNED} | Done | Agreed |")
        self.assertIn("TODO-001: Done, but Q-001 is still open", str(self.check()[0]))
        self.step(1, "Complete")
        self.assertIn("Step 1: Complete while Q-001 is still open.", self.check()[0])

    def test_checkTodo_evidenceDueAfterBid_canBeDropped(self):
        self.init()
        self.internal("evidence-register.md", "| Evidence ID | Supplied/verified status |\n| --- | --- |\n"
                      "| EV-001 | Not supplied |\n| EV-002 | Verified for stated claim |\n")
        self.close_steps(1, 2)
        self.assertIn("Step 2: Complete while EV-001 is still open.", self.check()[0])
        self.action(f"| TODO-001 | 2 | Collect EV-001 | EV-001 | {OWNED} | Dropped | Due at handover, not with the bid |")
        self.assertEqual([], self.check()[0])

    def test_checkTodo_badAction_namesEachFault(self):
        self.init()
        self.action("| T-1 | 9 | - | - | - | soon | Finished | - |")
        text = str(self.check()[0])
        for part in ("its own ID", "is not 1 to 6", "say what to do", "is not one of Open", "write Due as a real date"):
            self.assertIn(part, text)

    def test_checkTodo_openAction_keepsItsStepOpen(self):
        self.init()
        self.action(f"| TODO-001 | 1 | Send round 1 | open-items.md | {OWNED} | Open | - |")
        self.step(1, "Complete")
        self.assertIn("Step 1: Complete while TODO-001 is still open.", self.check()[0])

    def test_checkTodo_missingFile_failsForNewProposalsOnly(self):
        self.init()
        self.todo.unlink()
        report = Report()
        check_todo(self.root, self.manifest, report)
        self.assertTrue(report.failed)
        master = self.root / "data-operations-proposal-master.md"
        master.write_text(master.read_text(encoding="utf-8").replace(f"]({FILE})", "]"), encoding="utf-8")
        self.manifest["skill_version"] = "0.7"
        report = Report()
        check_todo(self.root, self.manifest, report)
        self.assertEqual([], report.checks)

    def test_checkTodo_actionAfterBlankLine_isReported(self):
        self.init()
        self.action(f"\n| TODO-001 | 1 | Send round 1 | open-items.md | {OWNED} | Open | - |")
        self.assertIn("TODO-001: row outside the actions table", str(self.check()[0]))

    def test_checkTodo_faultyStepSix_neverBlocksRelease(self):
        self.init()
        self.dates()
        self.close_steps(1, 2, 3, 4, 5)
        self.step(6, "Blocked", "-")
        self.action("| TODO-001 | 6 | Upload the files | - | - | next week | Blocked | - |")
        report = Report(True)
        check_todo(self.root, self.manifest, report)
        self.assertFalse(report.failed, report.checks)
        self.assertEqual(3, len(report.checks[0]["evidence"]["step_6_notes"]))

    def test_checkTodo_deferredQuestion_canBeDroppedButOpenOneCannot(self):
        self.init()
        self.internal("open-items.md", QUESTIONS + "| Q-001 | Decision | Deferred |\n| Q-002 | Decision | Open |\n")
        self.action(f"| TODO-001 | 1 | Settle Q-001 to Q-002 | - | {OWNED} | Dropped | Nothing in the bid depends on it |")
        self.step(1, "Complete")
        self.assertEqual(["Step 1: Complete while Q-002 is still open."], self.check()[0])

    def test_checkTodo_registerSpellings_areRead(self):
        self.init()
        self.internal("open-items.md", "| Item ID | Type | \u0627\u0644\u062d\u0627\u0644\u0629 |\n| --- | --- | --- |\n"
                      "| **Q-001** | Decision | Open |\n| Q-002 | Decision | Resolved, pending application |\n| Q-003 | Decision | **Resolved** |\n")
        self.internal("evidence-register.md", "| Evidence ID | Supplied/verified status |\n| --- | --- |\n| EV-001 | Supplied, not verified |\n"
                      "| EV-002 | Supplied and verified |\n| EV-003 | Verified for the entity only; period insufficient |\n")
        items = str(self.check()[1]["evidence"]["items"])
        for item, still_open in (("Q-001", True), ("Q-002", True), ("Q-003", False), ("EV-001", True), ("EV-002", False), ("EV-003", True)):
            self.assertEqual(still_open, f"{item}: open" in items, item)

    def test_internalRecords_todoInClientText_found(self):
        self.assertEqual(["22-todo.md"], internal_records("See 22-todo.md."))
        self.assertTrue(internal_records("See the presales to-do."))

    def test_master_companyNames_neverWritten(self):
        self.init("both", "Example Authority portal", "--service-provider", "Example Co", "--tender-ref", "Example Co 7")
        master = next(self.root.glob("*-proposal-master.md"))
        text = master.read_text(encoding="utf-8")
        self.assertTrue(text.startswith("# Proposal master index | {client} portal"))
        self.assertNotRegex(text, r"Example (?:Co|Authority)")
        self.assertIn("| Client | {client} |", text)
        master.write_text(text + "\nPrepared by Example Co.\n", encoding="utf-8")
        for release, expected in ((False, "Partial"), (True, "Failed")):
            report = Report(release)
            validate(self.root, self.manifest, report)
            coverage = next(c for c in report.checks if c["check"] == "Proposal master coverage")
            self.assertEqual(expected, coverage["result"])
            self.assertIn("names the client or the service provider", str(coverage["evidence"]))

    def test_master_nameIsACommonWord_freshMasterPasses(self):
        for client in ("A", "Data", "Scope"):
            with self.subTest(client=client):
                self.init("both", "Example portal")
                self.manifest["client"] = client
                report = Report()
                validate(self.root, self.manifest, report)
                self.assertNotIn("names the client", str(report.checks))
                shutil.rmtree(self.root)

    def test_anonymous_spellingsOfTheName_replaced(self):
        names = {"client": "Ministry of Works (MOW)", "service_provider": "Smith & Sons"}
        self.assertEqual("{client} portal, {client}, {client}, `{service-provider}`",
                         anonymous("Ministry of Works portal, MOW, ministry  of works, `Smith & Sons`", names))
        arabic = "\u0648\u0632\u0627\u0631\u0629"
        self.assertEqual("\u0644{client}", anonymous("\u0644" + arabic, {"client": arabic}))
        self.assertEqual(("No", "Agreed with {service-provider}"),
                         inclusion({"include": False, "exclusion_reason": "Agreed with Smith & Sons"}, names))

    def test_anonymous_partOfAWord_isKept(self):
        names = {"client": "Core", "service_provider": "Core Labs"}
        self.assertEqual("{service-provider} for {client}, Corel", anonymous("Core Labs for Core, Corel", names))


if __name__ == "__main__":
    unittest.main()
