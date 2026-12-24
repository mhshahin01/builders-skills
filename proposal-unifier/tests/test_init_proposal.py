import hashlib
import json
import os
import re
import shutil
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

SCRIPTS = Path(__file__).resolve().parents[1] / "scripts"
sys.path.insert(0, str(SCRIPTS))

from proposal_template import parse_template
from validate_proposal import Report, check_sources, validate


class InitProposalTest(unittest.TestCase):
    def setUp(self):
        sandbox = tempfile.TemporaryDirectory()
        self.addCleanup(sandbox.cleanup)
        self.base = Path(sandbox.name).resolve()
        self.source = self.base / "tender.pdf"
        self.source.write_bytes(b"governing tender")
        self.root = self.base / "proposal"

    def run_init(self, *extra):
        cmd = [sys.executable, "-B", "-X", "utf8", str(SCRIPTS / "init_proposal.py"), str(self.root),
               "--project", "Data Operations", "--client", "Authority", "--source", str(self.source), *extra]
        return subprocess.run(cmd, capture_output=True, encoding="utf-8")

    def manifest(self):
        return json.loads((self.root / "internal" / "manifest.json").read_text(encoding="utf-8"))

    def test_init_both_createsPendingChunksPerAudience(self):
        result = self.run_init("--type", "both")
        self.assertEqual(0, result.returncode, result.stderr)
        manifest = self.manifest()
        self.assertEqual("data-operations", manifest["slug"])
        self.assertEqual("0.8", manifest["skill_version"])
        self.assertEqual(20, len(manifest["technical"]))
        self.assertEqual(["1", "2", "19", "20", "21"], [e["section"] for e in manifest["financial"]])
        self.assertNotIn("19", [e["section"] for e in manifest["technical"]])
        for audience in ("technical", "financial"):
            self.assertTrue((self.root / audience / "attachments").is_dir())
            for entry in manifest[audience]:
                self.assertEqual("Pending", entry["status"])
                self.assertTrue((self.root / entry["file"]).is_file(), entry["file"])
                text = (self.root / entry["file"]).read_text(encoding="utf-8")
                self.assertTrue(text.startswith("# "), entry["file"])
                self.assertNotIn("Edit the template, not this file.", text)

    def test_init_source_recordsRelativePathAndHash(self):
        addendum = self.base / "ملحق 1.pdf"
        addendum.write_bytes(b"addendum")
        result = self.run_init("--type", "technical", "--source", str(addendum))
        self.assertEqual(0, result.returncode, result.stderr)
        source, second = self.manifest()["sources"]
        self.assertEqual("../tender.pdf", source["path"])
        self.assertEqual(hashlib.sha256(b"governing tender").hexdigest(), source["sha256"])
        register = (self.root / "internal" / "source-register.md").read_text(encoding="utf-8")
        records = (SCRIPTS.parent / "references" / "records.md").read_text(encoding="utf-8")
        self.assertIn(next(line for line in records.splitlines() if line.startswith("| Source ID |")), register)
        self.assertIn("| SRC-001 | ../tender.pdf | " + "Pending | " * 6 + source["sha256"] + " |", register)
        self.assertIn("| SRC-002 | ../ملحق 1.pdf | " + "Pending | " * 6 + second["sha256"] + " |", register)

    def test_init_existingRegister_preservesReviewAndWritesNothingElse(self):
        register = self.root / "internal" / "source-register.md"
        register.parent.mkdir(parents=True)
        register.write_text("Review in progress", encoding="utf-8")
        result = self.run_init("--type", "technical")
        self.assertEqual(2, result.returncode)
        self.assertIn("internal/source-register.md", result.stderr)
        self.assertEqual("Review in progress", register.read_text(encoding="utf-8"))
        self.assertFalse((self.root / "technical").exists())
        self.assertFalse((register.parent / "manifest.json").exists())

    def test_checkSources_register_reportsPendingAndStaleEntries(self):
        self.run_init("--type", "technical")
        manifest = self.manifest()
        register = self.root / "internal" / "source-register.md"
        pending = register.read_text(encoding="utf-8")
        reviewed = pending.replace("Pending | " * 6, "Buyer | Rev 1 | English | Governing | Read pp. 1-3 | Scope | ")
        digest = manifest["sources"][0]["sha256"]
        for text, issue in (
            (pending, "Pending fields"),
            (reviewed.replace("| Buyer |", "| |"), "blank or Pending fields"),
            (reviewed.replace("Buyer | ", ""), "needs nine columns"),
            (reviewed.replace("SRC-001", "SRC-002"), "Missing source ID SRC-001"),
            (reviewed + reviewed.splitlines()[-1].replace("SRC-001", "SRC-002") + "\n", "missing from manifest"),
            (reviewed + reviewed.splitlines()[-1] + "\n", "Duplicate source ID SRC-001"),
            (reviewed.replace(digest, "0" * 64), "SHA-256 differs"),
            (reviewed.replace("../tender.pdf", "../wrong.pdf"), "path differs"),
            (reviewed.replace("../tender.pdf", ".././tender.pdf"), None),
            (reviewed.replace("../tender.pdf", self.source.as_posix()), None),
            (reviewed, None),
        ):
            for release in (False, True):
                with self.subTest(issue=issue, release=release):
                    register.write_text(text, encoding="utf-8")
                    report = Report(release)
                    check_sources(self.root, manifest, report)
                    check = report.checks[-1]
                    self.assertEqual("Source register reconciliation", check["check"])
                    self.assertEqual(("Failed" if release else "Partial") if issue else "Passed", check["result"])
                    if issue:
                        self.assertIn(issue, str(check["evidence"]))

    def test_checkSources_archiveMembersAndManualLegacyLabels_preservesNotation(self):
        archive = self.base / "attachments.zip"
        archive.write_bytes(b"archive")
        self.run_init("--type", "technical", "--source", str(archive))
        manifest = self.manifest()
        register = self.root / "internal" / "source-register.md"
        reviewed = register.read_text(encoding="utf-8").replace(
            "Pending | " * 6, "Buyer | Rev 1 | English | Governing | Read p. 1 | Scope | ")
        for path, legacy, failed in (("../attachments.zip!folder/spec.pdf", False, False),
                                     ("../wrong.zip!folder/spec.pdf", False, True),
                                     ("Original tender archive", True, False)):
            with self.subTest(path=path):
                register.write_text(reviewed.replace("../attachments.zip", path), encoding="utf-8")
                report = Report(True)
                check_sources(self.root, {**manifest, "source_register_required": not legacy}, report)
                self.assertEqual(failed, report.failed, report.checks)

    def test_checkSources_deletedRegister_blocksReleaseForNewProjectsOnly(self):
        self.run_init("--type", "technical")
        manifest = self.manifest()
        (self.root / "internal" / "source-register.md").unlink()
        for release in (False, True):
            report = Report(release)
            check_sources(self.root, manifest, report)
            self.assertEqual("Failed" if release else "Partial", report.checks[-1]["result"])
            self.assertIn("Missing internal/source-register.md", report.checks[-1]["evidence"])
        manifest.pop("source_register_required")
        report = Report(True)
        check_sources(self.root, manifest, report)
        self.assertFalse(report.failed, report.checks)

    def test_init_freshFolder_passesDraftValidation(self):
        for kind in ("technical", "financial", "both"):
            with self.subTest(kind=kind):
                self.root = self.base / f"proposal-{kind}"
                self.assertEqual(0, self.run_init("--type", kind).returncode)
                report = Report(False)
                validate(self.root, self.manifest(), report)
                self.assertFalse(report.failed, report.checks)

    def test_init_fromSowBrdFolder_registersEachChunkAndPassesDraftValidation(self):
        brd = self.base / "brd"
        (brd / ".drafts").mkdir(parents=True)
        (brd / "01-executive-summary.md").write_text("# 01 Summary\n", encoding="utf-8")
        (brd / "00-cover.md").write_text("# 00 Cover\n", encoding="utf-8")
        (brd / ".drafts" / "old.md").write_text("old", encoding="utf-8")
        cmd = [sys.executable, "-B", "-X", "utf8", str(SCRIPTS / "init_proposal.py"), str(self.root), "--type", "technical",
               "--project", "Service Desk Agent", "--client", "Design partner", "--input", "from-sow", "--source", str(brd)]
        result = subprocess.run(cmd, capture_output=True, encoding="utf-8")
        self.assertEqual(0, result.returncode, result.stderr)
        manifest = self.manifest()
        self.assertEqual("from-sow", manifest["input"])
        self.assertEqual(["../brd/00-cover.md", "../brd/01-executive-summary.md"], [s["path"] for s in manifest["sources"]])
        self.assertEqual(["SRC-001", "SRC-002"], [s["id"] for s in manifest["sources"]])
        master = (self.root / "service-desk-agent-proposal-master.md").read_text(encoding="utf-8")
        self.assertIn("| Input | from-sow |", master)
        self.assertIn("| SoW or BRD reference | - |", master)
        self.assertIn("Confirm the submission language with the bid owner.", (self.root / "README.md").read_text(encoding="utf-8"))
        report = Report(False)
        validate(self.root, manifest, report)
        self.assertFalse(report.failed, report.checks)

    def test_init_defaultInputAndBadInput_fromRfpOrFailure(self):
        self.assertEqual(0, self.run_init("--type", "technical").returncode)
        manifest = self.manifest()
        self.assertEqual("from-rfp", manifest["input"])
        self.assertIn("| Tender reference | - |", (self.root / "data-operations-proposal-master.md").read_text(encoding="utf-8"))
        manifest["input"] = "from-brief"
        report = Report(False)
        validate(self.root, manifest, report)
        self.assertTrue(report.failed)
        self.assertIn("input must be from-rfp or from-sow", str(report.checks))
        (self.base / "empty").mkdir()
        self.root = self.base / "other"
        result = self.run_init("--type", "technical", "--source", str(self.base / "empty"))
        self.assertEqual(2, result.returncode)
        self.assertIn("Source folder is empty", result.stderr)

    def test_init_requestedAudiences_linkOnlyTheirSectionsInOrder(self):
        for kind in ("technical", "financial", "both"):
            with self.subTest(kind=kind):
                self.root = self.base / kind
                result = self.run_init("--type", kind, "--slug", "my-bid", "--tender-ref", "RFP | 12")
                self.assertEqual(0, result.returncode, result.stderr)
                manifest = self.manifest()
                self.assertIs(manifest["proposal_master_required"], True)
                master = self.root / "my-bid-proposal-master.md"
                self.assertIn(f"[proposal master]({master.name})", (self.root / "README.md").read_text(encoding="utf-8"))
                text = master.read_text(encoding="utf-8")
                expected = [e["file"] for a in ("technical", "financial") for e in manifest[a]]
                self.assertEqual(expected, re.findall(r"\]\(([^()]+/chunks/[^()]+\.md)\)", text))
                self.assertIn("](internal/manifest.json)", text)
                self.assertIn("](internal/source-register.md)", text)
                self.assertIn("](open-items.md)", text)
                buyer = (self.root / "open-items.md").read_text(encoding="utf-8")
                self.assertIn("| Clarification ID | Clarification category |", buyer)
                self.assertIn("Working register of questions for the buyer", buyer)
                self.assertIn("Never sent to the buyer", (self.root / "internal" / "open-items.md").read_text(encoding="utf-8").split("\n\n")[1])
                self.assertIn("RFP &#124; 12", text)
                self.assertNotIn("brd-handoff.md", text)
                self.assertIn("```mermaid", text)
                self.assertIn("## Review progress", text)
                report = Report(False)
                validate(self.root, manifest, report)
                coverage = next(c for c in report.checks if c["check"] == "Proposal master coverage")
                self.assertEqual("Passed", coverage["result"], coverage)

    def test_init_noSources_linksOnlyExistingRecordsAndRequestedHandoff(self):
        result = self.run_script("init_proposal.py", "--project", "My Project", "--client", "Buyer",
                                 "--type", "both", "--brd-handoff", "--mode", "combined")
        self.assertEqual(0, result.returncode, result.stderr)
        text = (self.root / "my-project-proposal-master.md").read_text(encoding="utf-8")
        self.assertIn("](internal/brd-handoff.md)", text)
        self.assertNotIn("source-register.md", text)
        for link in re.findall(r"\]\(([^()]+)\)", text):
            self.assertTrue((self.root / link).is_file(), link)

    def test_init_existingMasterOrPointer_preservesFileBeforeWritingAnything(self):
        for name in ("README.md", "data-operations-proposal-master.md"):
            with self.subTest(name=name):
                self.root = self.base / name.split(".")[0]
                self.root.mkdir()
                path = self.root / name
                path.write_text("Existing review", encoding="utf-8")
                result = self.run_init("--type", "both")
                self.assertEqual(2, result.returncode)
                self.assertIn(name, result.stderr)
                self.assertEqual([path], list(self.root.iterdir()))
                self.assertEqual("Existing review", path.read_text(encoding="utf-8"))

    def test_init_existingManifest_refusesToOverwrite(self):
        self.run_init("--type", "technical")
        chunk = self.root / "technical" / "chunks" / "03-executive-summary.md"
        chunk.write_text("# 3. Executive Summary\n\nDraft work.\n", encoding="utf-8")
        result = self.run_init("--type", "technical")
        self.assertNotEqual(0, result.returncode)
        self.assertIn("Refusing to overwrite", result.stderr)
        self.assertEqual("# 3. Executive Summary\n\nDraft work.\n", chunk.read_text(encoding="utf-8"))

    def test_init_brdHandoff_copiesBlankInternalFileOnly(self):
        self.run_init("--type", "technical", "--brd-handoff")
        self.assertTrue(self.manifest()["brd_handoff"])
        self.assertTrue((self.root / "internal" / "brd-handoff.md").is_file())
        self.assertFalse(any("brd-handoff" in e["file"] for e in self.manifest()["technical"]))

    def test_init_dryRun_writesNothing(self):
        result = self.run_init("--type", "financial", "--dry-run")
        self.assertEqual(0, result.returncode, result.stderr)
        self.assertEqual("financial", json.loads(result.stdout)["proposal_type"])
        self.assertFalse(self.root.exists())

    def test_init_unusableSlug_namesOnlyTheSlugPart(self):
        result = self.run_init("--type", "technical", "--project", "!!!")
        self.assertEqual(2, result.returncode)
        self.assertIn("The project name '!!!' gives the slug ''", result.stderr)
        self.assertIn("Pass --slug", result.stderr)
        self.assertNotIn("audience", result.stderr)
        result = self.run_init("--type", "technical", "--slug", "bad slug")
        self.assertEqual(2, result.returncode)
        self.assertIn("--slug 'bad slug' must hold only letters", result.stderr)
        self.assertNotIn("audience", result.stderr)
        self.assertFalse(self.root.exists())

    def test_outputPath_badSlugOrAudience_namesOnlyTheFailingPart(self):
        from merge_proposal import output_path
        with self.assertRaisesRegex(ValueError, r"^Invalid project slug 'a b'\. Use only letters"):
            output_path(self.base, {"slug": "a b", "baseline": "v0.1"}, "technical")
        with self.assertRaisesRegex(ValueError, r"^Unknown audience 'other'\. Use technical or financial\.$"):
            output_path(self.base, {"slug": "ok", "baseline": "v0.1"}, "other")

    def test_init_invalidSlugOrMissingSource_fails(self):
        self.assertNotEqual(0, self.run_init("--type", "technical", "--slug", "bad slug").returncode)
        self.source.unlink()
        result = self.run_init("--type", "technical")
        self.assertIn("Source not found", result.stderr)
        self.assertFalse(self.root.exists())

    def run_script(self, name, *args):
        cmd = [sys.executable, "-B", "-X", "utf8", str(SCRIPTS / name), str(self.root), *args]
        return subprocess.run(cmd, capture_output=True, encoding="utf-8")

    def chunk(self, audience, prefix):
        return next((self.root / audience / "chunks").glob(prefix + "-*.md"))

    def entry(self, manifest, audience, section):
        return next(e for e in manifest[audience] if e["section"] == section)

    def test_init_arabicName_preservesUnicodeSlug(self):
        result = self.run_init("--type", "technical", "--project", "خدمات الأعمال", "--language", "Arabic")
        self.assertEqual(0, result.returncode, result.stderr)
        self.assertEqual("خدمات-الاعمال", self.manifest()["slug"])

    def test_init_arabicProjectWithRedirectedOutput_printsUtf8(self):
        project = "خدمات الأعمال"
        cmd = [sys.executable, "-B", str(SCRIPTS / "init_proposal.py"), str(self.root), "--type", "both",
               "--project", project, "--client", "Authority"]
        for options in (["--dry-run"], []):
            result = subprocess.run(cmd + options, capture_output=True, encoding="utf-8",
                                    env={**os.environ, "PYTHONIOENCODING": "cp1252"})
            self.assertEqual(0, result.returncode, result.stderr)
            if options:
                self.assertEqual(project, json.loads(result.stdout)["project"])
                self.assertFalse(self.root.exists())
            else:
                self.assertIn(f"{self.manifest()['slug']}-proposal-master.md", result.stdout)

    def test_init_technical_prefillsPricingNotApplicable(self):
        self.run_init("--type", "technical")
        text = self.chunk("technical", "20").read_text(encoding="utf-8")
        self.assertIn("## 20.7 ", text)
        self.assertIn("Not applicable: this technical volume excludes priced schedules.", text)
        self.assertIn("<!--", text)

    def test_markNotApplicable_wholeSection_setsStatusAndPassesValidation(self):
        self.run_init("--type", "technical")
        result = self.run_script("mark_not_applicable.py", "--audience", "technical", "--target", "8",
                                 "--reason", "The tender has no reporting or AI scope")
        self.assertEqual(0, result.returncode, result.stderr)
        text = self.chunk("technical", "08").read_text(encoding="utf-8")
        self.assertNotIn("<!--", text)
        self.assertEqual(4, text.count("Not applicable: The tender has no reporting or AI scope."))
        manifest = self.manifest()
        self.assertEqual("Not applicable", self.entry(manifest, "technical", "8")["status"])
        report = Report(False)
        validate(self.root, manifest, report)
        checks = {c["check"]: c["result"] for c in report.checks}
        self.assertEqual("Passed", checks["Included chunk headings, content and applicability"], report.checks)
        self.assertEqual("Passed", checks["Proposal master coverage"], report.checks)

    def test_markNotApplicable_sharedSection_updatesOnlyMatchingRowAndTimestamp(self):
        self.run_init("--type", "both")
        master = self.root / "data-operations-proposal-master.md"
        manifest = self.manifest()
        text = master.read_text(encoding="utf-8").replace(manifest["updated_utc"], "2000-01-01T00:00:00Z")
        row = next(line for line in text.splitlines() if "technical/chunks/21-" in line)
        custom = row.replace("Same as section", "Buyer declaration")
        text = text.replace(row, custom) + "\nBuyer instructions retained.\n"
        master.write_bytes(text.replace("\n", "\r\n").encode("utf-8-sig"))
        result = self.run_script("mark_not_applicable.py", "--audience", "technical", "--target", "21",
                                 "--reason", "No separate declarations")
        self.assertEqual(0, result.returncode, result.stderr)
        expected = text.replace(custom, custom.replace("Pending", "Not applicable"))
        expected = expected.replace("2000-01-01T00:00:00Z", self.manifest()["updated_utc"])
        self.assertEqual(expected.replace("\n", "\r\n").encode("utf-8-sig"), master.read_bytes())

    def test_markNotApplicable_customMaster_leavesHumanTextUntouched(self):
        self.run_init("--type", "technical")
        master = self.root / "data-operations-proposal-master.md"
        custom = "# Buyer-specific navigation\n\n" + next(
            line for line in master.read_text(encoding="utf-8").splitlines() if "technical/chunks/08-" in line)
        master.write_text(custom, encoding="utf-8")
        result = self.run_script("mark_not_applicable.py", "--audience", "technical", "--target", "8",
                                 "--reason", "No reporting scope")
        self.assertEqual(0, result.returncode, result.stderr)
        self.assertEqual(custom, master.read_text(encoding="utf-8"))

    def test_markNotApplicable_subsection_keepsOtherPromptsAndStatus(self):
        self.run_init("--type", "technical")
        result = self.run_script("mark_not_applicable.py", "--audience", "technical", "--target", "8.2",
                                 "--target", "8.4", "--reason", "No AI scope.")
        self.assertEqual(0, result.returncode, result.stderr)
        text = self.chunk("technical", "08").read_text(encoding="utf-8")
        self.assertEqual(2, text.count("Not applicable: No AI scope."))
        self.assertIn("<!-- Identify the user", text)
        self.assertEqual("Pending", self.entry(self.manifest(), "technical", "8")["status"])

    def test_markNotApplicable_draftedContent_refusesAndKeepsFile(self):
        self.run_init("--type", "technical")
        path = self.chunk("technical", "08")
        drafted = path.read_text(encoding="utf-8").replace("## 8.2 AI Models, Language Coverage and Evaluation",
                                                           "## 8.2 AI Models, Language Coverage and Evaluation\n\nArabic model.")
        path.write_text(drafted, encoding="utf-8")
        for target in ("8.2", "8"):
            with self.subTest(target=target):
                result = self.run_script("mark_not_applicable.py", "--audience", "technical", "--target", target,
                                         "--reason", "No AI scope")
                self.assertNotEqual(0, result.returncode)
                self.assertIn("Drafted content", result.stderr)
                self.assertEqual(drafted, path.read_text(encoding="utf-8"))

    def test_markNotApplicable_invalidReasonOrSection_fails(self):
        self.run_init("--type", "technical")
        for args in (("--target", "8", "--reason", "TBD"), ("--target", "19", "--reason", "Priced elsewhere"),
                     ("--target", "8.9", "--reason", "No scope"), ("--target", "8.1", "--target", "9.1", "--reason", "x"),
                     ("--target", "4.2", "--reason", "No stated problem"), ("--target", "4", "--reason", "Not needed"),
                     ("--target", "3.1", "--reason", "Covered elsewhere"), ("--target", "5.2", "--reason", "In contract"),
                     ("--target", "14", "--reason", "No support requested"), ("--target", "16.2", "--reason", "None")):
            with self.subTest(args=args):
                self.assertEqual(2, self.run_script("mark_not_applicable.py", "--audience", "technical", *args).returncode)

    def test_markNotApplicable_mandatoryRequirementHome_exits2(self):
        self.run_init("--type", "technical")
        register = self.root / "internal" / "requirement-register.md"
        register.write_text(register.read_text(encoding="utf-8") + "| REQ-001 | SRC-001 Clause 1 | Response time | Mandatory | "
                            "technical:6.6 | DEL-001 AT-001 | Included | Timing logs | None | PRB-001 OBJ-001 |\n", encoding="utf-8")
        before = self.chunk("technical", "18").read_text(encoding="utf-8")
        for target in ("18.1", "18", "6.1"):
            with self.subTest(target=target):
                result = self.run_script("mark_not_applicable.py", "--audience", "technical", "--target", target,
                                         "--reason", "The tender asks for no matrix")
                self.assertEqual(2, result.returncode)
                self.assertIn(f"{'18.1' if target == '18' else target} must be answered while internal/requirement-register.md "
                              "holds 1 mandatory requirement(s) (REQ-001).", result.stderr)
        self.assertEqual(before, self.chunk("technical", "18").read_text(encoding="utf-8"))
        result = self.run_script("mark_not_applicable.py", "--audience", "technical", "--target", "8",
                                 "--reason", "Covered in the full proposal")
        self.assertEqual(2, result.returncode)

    def test_markNotApplicable_lastBlankSubsection_removesSectionPromptAndSyncsStatus(self):
        self.run_init("--type", "technical")
        path = self.chunk("technical", "08")
        section = next(s for s in parse_template() if s.number == "8")
        first = section.subsections[0]
        text = path.read_text(encoding="utf-8")
        start = text.index(f"## {first.heading}")
        end = text.index(f"## {section.subsections[1].heading}")
        path.write_text(text[:start] + f"## {first.heading}\n\nMonthly service reports for the service owner.\n\n" + text[end:],
                        encoding="utf-8")
        master = self.root / "data-operations-proposal-master.md"
        rest = [s.number for s in section.subsections[1:]]
        result = self.run_script("mark_not_applicable.py", "--audience", "technical", *[a for n in rest[:-1] for a in ("--target", n)],
                                 "--reason", "The tender has no AI scope")
        self.assertEqual(0, result.returncode, result.stderr)
        self.assertIn(f"<!-- {section.comment} -->", path.read_text(encoding="utf-8"))
        self.assertEqual("Pending", self.entry(self.manifest(), "technical", "8")["status"])
        result = self.run_script("mark_not_applicable.py", "--audience", "technical", "--target", rest[-1],
                                 "--reason", "The tender has no AI scope")
        self.assertEqual(0, result.returncode, result.stderr)
        self.assertIn("set its status to Draft", result.stdout)
        text = path.read_text(encoding="utf-8")
        self.assertNotIn("<!--", text)
        self.assertTrue(text.startswith(f"# {section.heading}\n\n## {first.heading}\n"), text[:200])
        manifest = self.manifest()
        self.assertEqual("Draft", self.entry(manifest, "technical", "8")["status"])
        row = next(line for line in master.read_text(encoding="utf-8").splitlines() if "technical/chunks/08-" in line)
        self.assertIn("| Draft |", row)
        report = Report(False)
        validate(self.root, manifest, report)
        checks = {c["check"]: c for c in report.checks}
        self.assertEqual("Passed", checks["Proposal master coverage"]["result"], report.checks)
        self.assertNotIn("08-", str(checks["Included chunk headings, content and applicability"]["evidence"]))

    def test_markNotApplicable_handEditedStatus_syncsMasterRow(self):
        self.run_init("--type", "technical")
        manifest = self.manifest()
        self.entry(manifest, "technical", "8")["status"] = "Draft"
        (self.root / "internal" / "manifest.json").write_text(json.dumps(manifest), encoding="utf-8")
        result = self.run_script("mark_not_applicable.py", "--audience", "technical", "--target", "8.2",
                                 "--reason", "The tender has no AI scope")
        self.assertEqual(0, result.returncode, result.stderr)
        master = (self.root / "data-operations-proposal-master.md").read_text(encoding="utf-8")
        self.assertIn("| Draft |", next(line for line in master.splitlines() if "technical/chunks/08-" in line))

    def test_markNotApplicable_unplannedAudienceOrStockReason_explains(self):
        self.run_init("--type", "technical")
        result = self.run_script("mark_not_applicable.py", "--audience", "financial", "--target", "19", "--reason", "Priced elsewhere")
        self.assertEqual(2, result.returncode)
        self.assertIn("plans no financial proposal", result.stderr)
        result = self.run_script("mark_not_applicable.py", "--audience", "technical", "--target", "19", "--reason", "Priced elsewhere")
        self.assertIn("financial proposals use 1, 2, 19, 20 and 21", result.stderr)
        for reason in ("N/A", "will be confirmed with the client", "to follow"):
            with self.subTest(reason=reason):
                result = self.run_script("mark_not_applicable.py", "--audience", "technical", "--target", "8.2", "--reason", reason)
                self.assertEqual(2, result.returncode)
        (self.root / "internal" / "manifest.json").write_text("", encoding="utf-8")
        result = self.run_script("mark_not_applicable.py", "--audience", "technical", "--target", "8.2", "--reason", "No AI scope")
        self.assertEqual(2, result.returncode)
        self.assertIn("manifest.json is not valid JSON", result.stderr)

    def test_init_emptySource_refusedWithName(self):
        empty = self.base / "blank.pdf"
        empty.write_bytes(b"")
        result = self.run_init("--type", "technical", "--source", str(empty))
        self.assertEqual(2, result.returncode)
        self.assertIn("blank.pdf", result.stderr)
        self.assertFalse(self.root.exists())
        folder = self.base / "brd"
        folder.mkdir()
        (folder / "01.md").write_text("# Scope\n", encoding="utf-8")
        (folder / "02.md").write_text("", encoding="utf-8")
        self.root = self.base / "second"
        result = self.run_init("--type", "technical", "--source", str(folder))
        self.assertEqual(2, result.returncode)
        self.assertIn("02.md", result.stderr)

    def test_slug_arabicHamza_keptOnCarriersAndAlefNormalized(self):
        from proposal_template import slugify
        self.assertEqual("المؤسسات-المسؤولة", slugify("المؤسسات المسؤولة"))
        self.assertEqual("هيئة-انظمة-ادارة", slugify("هيئة أنظمة إدارة"))
        self.assertEqual("cafe-uber", slugify("Café Über"))

    def test_master_emDashInProjectName_writtenAsHyphen(self):
        from proposal_master import cell
        self.assertEqual("Portal - phase 1", cell("Portal \u2014 phase 1"))

    def test_validate_emptyManifest_namesTheFile(self):
        self.run_init("--type", "technical")
        (self.root / "internal" / "manifest.json").write_text("", encoding="utf-8")
        out = self.base / "result.json"
        result = self.run_script("validate_proposal.py", "--out", str(out))
        self.assertEqual(1, result.returncode)
        self.assertIn("manifest.json is not valid JSON", out.read_text(encoding="utf-8"))
        result = self.run_script("merge_proposal.py", "--audience", "technical")
        self.assertIn("manifest.json is not valid JSON", result.stderr)

    def test_mergePreview_skipsPendingAndBlocksRelease(self):
        self.run_init("--type", "technical", "--slug", "ops")
        path = self.chunk("technical", "03")
        manifest = self.manifest()
        section = next(s for s in parse_template() if s.number == "3")
        body = ["# " + section.heading]
        for sub in section.subsections:
            body += ["## " + sub.heading, f"Response for {sub.number}. See [design](06-proposed-solution-and-technical-architecture.md)."]
        path.write_text("\n\n".join(body) + "\n", encoding="utf-8")
        self.entry(manifest, "technical", "3")["status"] = "Draft"
        (self.root / "internal" / "manifest.json").write_text(json.dumps(manifest), encoding="utf-8")
        result = self.run_script("merge_proposal.py", "--audience", "technical")
        self.assertEqual(2, result.returncode)
        self.assertTrue(result.stderr.startswith("merge_proposal.py: error:"), result.stderr)
        self.assertNotIn("usage:", result.stderr)
        result = self.run_script("merge_proposal.py", "--audience", "technical", "--preview")
        self.assertEqual(0, result.returncode, result.stderr)
        preview = self.root / "TECHNICAL-ops-v0.1-PREVIEW.md"
        text = preview.read_text(encoding="utf-8")
        self.assertIn("Not for submission. Pending sections: 1, 2, 4,", text)
        self.assertIn("## 3. Executive Summary", text)
        self.assertNotIn("proposal-master.md", text)
        self.assertNotIn("Proposal master index", text)
        self.assertNotIn("## 1. ", text)
        self.assertIn("[design] (pending)", text)
        self.assertNotEqual(0, self.run_script("merge_proposal.py", "--audience", "technical", "--preview",
                                               "--submission").returncode)
        report = Report(True)
        validate(self.root, manifest, report)
        outputs = next(c for c in report.checks if c["check"] == "Current merged and submission drafts")
        self.assertEqual("Failed", outputs["result"])
        self.assertIn("Remove the internal preview", str(outputs["evidence"]))


    def test_template_subsectionWithSeveralTables_keepsAllLabelsAndRows(self):
        subs = {sub.number: sub for section in parse_template() for sub in section.subsections}
        self.assertEqual("In Scope and Out of Scope", subs["5.2"].title)
        self.assertEqual("Qualifications", subs["16.3"].title)
        for label in ("**In scope**", "**Out of scope**", "| Area |", "| Excluded item |"):
            self.assertIn(label, subs["5.2"].table)
        for row in ("L1", "L2", "L3", "Operations", "Preventive", "Corrective", "Enhancements", "Warranty"):
            self.assertIn(f"| {row}", subs["14.1"].table)
        self.assertEqual("Governance and Responsibility Matrix", subs["10.4"].title)
        self.assertEqual("**Tag:** Decision Rights", subs["10.4"].tag)
        rows = [[c.strip() for c in line.strip("|").split("|")] for line in subs["10.4"].table.split("\n")]
        self.assertEqual(["Category", "Activity", "{service-provider}", "Client", "Third party"], rows[0])
        activities = [row[1] for row in rows[2:]]
        self.assertEqual(len(activities), len(set(activities)))
        for activity in ("Requirements", "Source control and CI/CD pipeline", "User acceptance testing", "Production deployment",
                         "L1 support", "L2 support", "L3 support", "Warranty"):
            self.assertIn(activity, activities)
        categories = [row[0] for row in rows[2:]]
        self.assertTrue(all(categories))
        self.assertEqual(len(set(categories)), 1 + sum(a != b for a, b in zip(categories, categories[1:])))

    def proposal_text(self):
        return {p.relative_to(self.root).as_posix(): p.read_text(encoding="utf-8") for p in self.root.rglob("*.md")}

    def test_init_serviceProviderGiven_replacesPlaceholderEverywhere(self):
        result = self.run_init("--type", "both", "--brd-handoff", "--service-provider", "Example | Co")
        self.assertEqual(0, result.returncode, result.stderr)
        self.assertEqual("Example | Co", self.manifest()["service_provider"])
        texts = self.proposal_text()
        master = "data-operations-proposal-master.md"
        self.assertEqual([master], [name for name, text in texts.items() if "{service-provider}" in text])
        self.assertNotIn("Example", texts[master])
        chunk = next(text for name, text in texts.items() if "/10-" in name)
        self.assertIn("| Category | Activity | Example \\| Co | Client | Third party |", chunk)

    def test_init_noServiceProvider_keepsPlaceholderAndFillsItLater(self):
        result = self.run_init("--type", "both")
        self.assertEqual(0, result.returncode, result.stderr)
        self.assertIn("set_service_provider.py", result.stdout)
        self.assertEqual("", self.manifest()["service_provider"])
        self.assertTrue([name for name, text in self.proposal_text().items() if "{service-provider}" in text])
        def fill(name):
            return subprocess.run([sys.executable, "-B", "-X", "utf8", str(SCRIPTS / "set_service_provider.py"), str(self.root),
                                   "--name", name], capture_output=True, encoding="utf-8")
        merged = self.root / "TECHNICAL-data-operations-v0.1-MERGED.md"
        merged.write_text("{service-provider}", encoding="utf-8")
        self.assertEqual(2, fill("Bad {name}").returncode)
        self.assertEqual(0, fill("Example Co").returncode)
        self.assertEqual("{service-provider}", merged.read_text(encoding="utf-8"))
        merged.unlink()
        texts = self.proposal_text()
        master = "data-operations-proposal-master.md"
        self.assertEqual([master], [name for name, text in texts.items() if "{service-provider}" in text])
        self.assertNotIn("Example Co", texts[master])
        self.assertEqual("Example Co", self.manifest()["service_provider"])
        self.assertEqual(0, fill("Example Co").returncode)
        other = fill("Other Co")
        self.assertEqual(2, other.returncode)
        self.assertIn("already 'Example Co'", other.stderr)

    def test_template_measuresTargetsAndChecks_haveOneHome(self):
        subs = {sub.number: sub for section in parse_template() for sub in section.subsections}
        def columns(number):
            return [c.strip() for c in subs[number].table.split("\n")[0].strip("|").split("|")]
        self.assertEqual(["Objective ID and objective", "Problems addressed", "Baseline", "Target",
                          "Measure, method and source", "Frequency", "Owner"], columns("4.3"))
        self.assertFalse(subs["13.5"].table)
        self.assertEqual(["Deliverable ID and output", "Requirement", "Quantity and timing", "Owner",
                          "Acceptance check", "Approver"], columns("5.3"))
        self.assertEqual(["Requirement", "Target and conditions", "Design response", "Acceptance check"], columns("6.6"))
        self.assertEqual(["Acceptance check", "Requirement and deliverable", "Verification", "Pass condition",
                          "Owner", "Record"], columns("13.2"))

    def test_markNotApplicable_untouchedSupportDetail_keepsSupportBoundary(self):
        self.run_init("--type", "technical")
        result = self.run_script("mark_not_applicable.py", "--audience", "technical", "--target", "14.2",
                                 "--target", "14.3", "--reason", "Support is out of scope in 14.1")
        self.assertEqual(0, result.returncode, result.stderr)
        self.assertIn("| L3 support |", self.chunk("technical", "14").read_text(encoding="utf-8"))


    def test_init_fromSowWithoutSource_failsWithClearMessage(self):
        result = self.run_script("init_proposal.py", "--type", "technical", "--input", "from-sow",
                                 "--project", "Service Desk", "--client", "Client")
        self.assertEqual(2, result.returncode)
        self.assertIn("from-sow needs at least one --source", result.stderr)
        self.assertFalse(self.root.exists())

    def test_init_writesEmptyRegistersFromRecords_andKeepsExistingOnes(self):
        log = self.root / "internal" / "decision-log.md"
        log.parent.mkdir(parents=True)
        log.write_text("Decision in progress", encoding="utf-8")
        result = self.run_init("--type", "technical")
        self.assertEqual(0, result.returncode, result.stderr)
        self.assertEqual("Decision in progress", log.read_text(encoding="utf-8"))
        records = (SCRIPTS.parent / "references" / "records.md").read_text(encoding="utf-8")
        for name, title, first, intro in (("requirement-register.md", "Requirement register", "| Requirement ID |", ""),
                                          ("open-items.md", "Internal open items", "| Item ID |",
                                           "Internal questions, decisions and findings for the bid team. Never sent to the buyer. "
                                           "Questions for the buyer go in ../open-items.md.\n\n")):
            text = (self.root / "internal" / name).read_text(encoding="utf-8")
            header = next(line for line in records.splitlines() if line.startswith(first))
            self.assertTrue(text.startswith(f"# {title}\n\n{intro}{header}\n"), text)
            self.assertIn("| --- |", text)
        report = Report(False)
        validate(self.root, self.manifest(), report)
        self.assertFalse(report.failed, report.checks)
        log.unlink()
        self.root = self.base / "second"
        self.assertEqual(0, self.run_init("--type", "technical").returncode)
        self.assertIn("| Question ID | Original question |", (self.root / "internal" / "decision-log.md").read_text(encoding="utf-8"))

    def test_markNotApplicable_technicalSection20_keepsPricingLine(self):
        self.run_init("--type", "technical")
        result = self.run_script("mark_not_applicable.py", "--audience", "technical", "--target", "20",
                                 "--reason", "No appendices are requested")
        self.assertEqual(0, result.returncode, result.stderr)
        text = self.chunk("technical", "20").read_text(encoding="utf-8")
        section = next(s for s in parse_template() if s.number == "20")
        self.assertEqual(len(section.subsections) - 1, text.count("Not applicable: No appendices are requested."))
        self.assertRegex(text, r"## 20\.7 [^\n]+\n\nNot applicable: this technical volume excludes priced schedules\.\n")

    def test_markNotApplicable_deferredReason_refusedWithMarkerAdvice(self):
        self.run_init("--type", "technical")
        for reason in ("Pending the support decision", "Covered in 6.2 once drafted", "See Q-003"):
            with self.subTest(reason=reason):
                result = self.run_script("mark_not_applicable.py", "--audience", "technical", "--target", "8.2",
                                         "--reason", reason)
                self.assertEqual(2, result.returncode)
                self.assertIn("NEEDS CLARIFICATION", result.stderr)

    def test_markNotApplicable_untilOrConditionalReason_refused(self):
        self.run_init("--type", "technical")
        for reason in ("until the client answers", "Once the client confirms the sites", "Depends on the final scope",
                       "The client will provide the data later in the project"):
            with self.subTest(reason=reason):
                result = self.run_script("mark_not_applicable.py", "--audience", "technical", "--target", "8.2",
                                         "--reason", reason)
                self.assertEqual(2, result.returncode)
                self.assertIn("NEEDS CLARIFICATION", result.stderr)

    def test_markNotApplicable_existingReason_refusedUnlessReplace(self):
        self.run_init("--type", "technical")
        args = ("--audience", "technical", "--target", "8.2", "--reason")
        self.assertEqual(0, self.run_script("mark_not_applicable.py", *args, "The pilot builds no new software").returncode)
        before = self.chunk("technical", "08").read_text(encoding="utf-8")
        result = self.run_script("mark_not_applicable.py", *args, "The tender has no AI scope")
        self.assertEqual(2, result.returncode)
        self.assertIn("--replace", result.stderr)
        self.assertIn("The pilot builds no new software", result.stderr)
        self.assertEqual(before, self.chunk("technical", "08").read_text(encoding="utf-8"))
        self.assertEqual(0, self.run_script("mark_not_applicable.py", *args, "The pilot builds no new software").returncode)
        result = self.run_script("mark_not_applicable.py", *args, "The tender has no AI scope", "--replace")
        self.assertEqual(0, result.returncode, result.stderr)
        text = self.chunk("technical", "08").read_text(encoding="utf-8")
        self.assertIn("Not applicable: The tender has no AI scope.", text)
        self.assertNotIn("new software", text)

    def test_proposalMasterSync_copiesManifestStatusesToMaster(self):
        self.run_init("--type", "technical")
        manifest = self.manifest()
        for section, status in (("3", "Draft"), ("4", "Reviewed")):
            self.entry(manifest, "technical", section)["status"] = status
        (self.root / "internal" / "manifest.json").write_text(json.dumps(manifest, indent=2), encoding="utf-8")
        report = Report(False)
        validate(self.root, manifest, report)
        self.assertEqual("Partial", {c["check"]: c["result"] for c in report.checks}["Proposal master coverage"])
        cmd = [sys.executable, "-B", "-X", "utf8", str(SCRIPTS / "proposal_master.py"), "sync", str(self.root)]
        result = subprocess.run(cmd, capture_output=True, encoding="utf-8")
        self.assertEqual(0, result.returncode, result.stderr)
        self.assertIn("2 master row(s) updated.", result.stdout)
        report = Report(False)
        validate(self.root, manifest, report)
        self.assertEqual("Passed", {c["check"]: c["result"] for c in report.checks}["Proposal master coverage"])
        self.assertIn("0 master row(s) updated.", subprocess.run(cmd, capture_output=True, encoding="utf-8").stdout)
        cmd[-1] = str(self.base / "missing")
        result = subprocess.run(cmd, capture_output=True, encoding="utf-8")
        self.assertEqual(2, result.returncode)
        self.assertIn("manifest.json", result.stderr)

    def test_init_writesEvidenceRegisterAndReviewChecklist_skippingExisting(self):
        checklist = self.root / "internal" / "review-checklist.md"
        checklist.parent.mkdir(parents=True)
        checklist.write_text("CHK-001 kept", encoding="utf-8")
        self.assertEqual(0, self.run_init("--type", "technical").returncode)
        self.assertEqual("CHK-001 kept", checklist.read_text(encoding="utf-8"))
        evidence = (self.root / "internal" / "evidence-register.md").read_text(encoding="utf-8")
        self.assertTrue(evidence.startswith("# Evidence register\n\n| Evidence ID | Requirement or claim |"), evidence)
        self.root = self.base / "second"
        self.assertEqual(0, self.run_init("--type", "technical").returncode)
        text = (self.root / "internal" / "review-checklist.md").read_text(encoding="utf-8")
        self.assertTrue(text.startswith("# Review checklist\n\n| Check ID | Area and scope |"), text)

    def test_template_missingOrUndecodable_namesFileAndExits2(self):
        from proposal_template import parse_template as parse
        missing = self.base / "missing-template.md"
        with self.assertRaisesRegex(ValueError, "missing-template.md"):
            parse(missing)
        broken = self.base / "broken-template.md"
        broken.write_bytes(b"\xff\xfe# 1. Title")
        with self.assertRaisesRegex(ValueError, "broken-template.md.*not UTF-8"):
            parse(broken)
        skill = self.base / "skill"
        (skill / "assets").mkdir(parents=True)
        shutil.copytree(SCRIPTS, skill / "scripts", ignore=shutil.ignore_patterns("__pycache__"))
        cmd = [sys.executable, "-B", "-X", "utf8", str(skill / "scripts" / "build_template_chunks.py"), "--check"]
        result = subprocess.run(cmd, capture_output=True, encoding="utf-8")
        self.assertEqual(2, result.returncode)
        self.assertIn("proposal-template.md", result.stderr)
        self.assertNotIn("Traceback", result.stderr)
        (skill / "assets" / "proposal-template.md").write_bytes(b"\xff\xfe")
        result = subprocess.run(cmd, capture_output=True, encoding="utf-8")
        self.assertEqual(2, result.returncode)
        self.assertIn("not UTF-8", result.stderr)
        init = [sys.executable, "-B", "-X", "utf8", str(skill / "scripts" / "init_proposal.py"), str(self.root),
                "--type", "technical", "--project", "P", "--client", "C"]
        result = subprocess.run(init, capture_output=True, encoding="utf-8")
        self.assertEqual(2, result.returncode)
        self.assertIn("proposal-template.md", result.stderr)

    def test_proposalMasterSync_excludedSection_copiesIncludeAndReason(self):
        self.run_init("--type", "technical")
        manifest = self.manifest()
        entry = self.entry(manifest, "technical", "8")
        entry["include"] = False
        entry["exclusion_reason"] = "Drafted in Part 2"
        (self.root / "internal" / "manifest.json").write_text(json.dumps(manifest, indent=2), encoding="utf-8")
        report = Report(False)
        validate(self.root, manifest, report)
        coverage = next(c for c in report.checks if c["check"] == "Proposal master coverage")
        self.assertEqual("Partial", coverage["result"])
        self.assertIn("master Include in merge 'Yes' differs from manifest 'No'. Run proposal_master.py sync", str(coverage["evidence"]))
        report = Report(True)
        validate(self.root, manifest, report)
        self.assertEqual("Failed", {c["check"]: c["result"] for c in report.checks}["Proposal master coverage"])
        cmd = [sys.executable, "-B", "-X", "utf8", str(SCRIPTS / "proposal_master.py"), "sync", str(self.root)]
        result = subprocess.run(cmd, capture_output=True, encoding="utf-8")
        self.assertEqual(0, result.returncode, result.stderr)
        self.assertIn("1 master row(s) updated.", result.stdout)
        master = (self.root / "data-operations-proposal-master.md").read_text(encoding="utf-8")
        self.assertRegex(master, r"\| 8 \| \[8\. [^]]+\]\([^)]+\) \| Same as section \| Pending \| No \| Drafted in Part 2 \|")
        report = Report(False)
        validate(self.root, manifest, report)
        self.assertEqual("Passed", {c["check"]: c["result"] for c in report.checks}["Proposal master coverage"])
        lines = master.replace("| No | Drafted in Part 2 |", "| No | - |")
        (self.root / "data-operations-proposal-master.md").write_text(lines, encoding="utf-8")
        report = Report(False)
        validate(self.root, manifest, report)
        coverage = next(c for c in report.checks if c["check"] == "Proposal master coverage")
        self.assertIn("master gives no Exclusion reason. Run proposal_master.py sync", str(coverage["evidence"]))

    def test_init_badSourceOrProject_namesTheFix(self):
        (self.base / "empty").mkdir()
        result = self.run_init("--type", "technical", "--source", str(self.base / "empty"))
        self.assertEqual(2, result.returncode)
        self.assertIn("Source folder is empty", result.stderr)
        self.assertIn("Put the source files in it, or pass another --source.", result.stderr)
        result = self.run_init("--type", "technical", "--source", str(self.base / "nowhere.pdf"))
        self.assertIn("Check the path, or pass another --source.", result.stderr)
        result = self.run_init("--type", "technical", "--project", " ")
        self.assertIn("Pass --project and --client with the names to use.", result.stderr)

    def test_init_missingClarificationsTemplate_namesFileAndFix(self):
        skill = self.base / "skill"
        shutil.copytree(SCRIPTS.parent / "assets", skill / "assets")
        shutil.copytree(SCRIPTS.parent / "references", skill / "references")
        shutil.copytree(SCRIPTS, skill / "scripts", ignore=shutil.ignore_patterns("__pycache__"))
        (skill / "assets" / "open-items.md").unlink()
        cmd = [sys.executable, "-B", "-X", "utf8", str(skill / "scripts" / "init_proposal.py"), str(self.root),
               "--type", "technical", "--project", "P", "--client", "C", "--source", str(self.source)]
        result = subprocess.run(cmd, capture_output=True, encoding="utf-8")
        self.assertEqual(2, result.returncode, result.stdout)
        self.assertIn("open-items.md. Restore it from the skill package.", result.stderr)
        self.assertNotIn("Traceback", result.stderr)
        self.assertFalse((self.root / "internal" / "manifest.json").exists())

    def test_merge_pendingOrMissingChunk_namesCauseAndFix(self):
        self.run_init("--type", "technical", "--slug", "ops")
        result = self.run_script("merge_proposal.py", "--audience", "technical")
        self.assertEqual(2, result.returncode)
        self.assertIn("Pending technical chunk: 01-", result.stderr)
        self.assertIn("Draft it and set its status to Draft", result.stderr)
        self.assertIn("--preview", result.stderr)
        manifest = self.manifest()
        for entry in manifest["technical"]:
            entry["status"] = "Draft"
        (self.root / "internal" / "manifest.json").write_text(json.dumps(manifest), encoding="utf-8")
        self.chunk("technical", "01").unlink()
        result = self.run_script("merge_proposal.py", "--audience", "technical")
        self.assertIn("Missing technical chunk: 01-", result.stderr)
        self.assertIn("set include to false with an exclusion_reason", result.stderr)
        manifest["technical"][1]["status"] = "Done"
        (self.root / "internal" / "manifest.json").write_text(json.dumps(manifest), encoding="utf-8")
        result = self.run_script("merge_proposal.py", "--audience", "technical")
        self.assertIn("Missing technical chunk", result.stderr)

    def test_markNotApplicable_unknownSubsection_listsValidOnes(self):
        self.run_init("--type", "technical")
        result = self.run_script("mark_not_applicable.py", "--audience", "technical", "--target", "8.9",
                                 "--reason", "The tender has no AI scope")
        self.assertEqual(2, result.returncode)
        self.assertIn("Unknown subsection(s) for section 8: 8.9. Use one of 8.1, 8.2", result.stderr)
        self.assertIn("or 8 for the whole section.", result.stderr)
        self.assertNotIn("['", result.stderr)
        result = self.run_script("mark_not_applicable.py", "--audience", "technical", "--target", "8.2", "--target", "10.1",
                                 "--reason", "The tender has no AI scope")
        self.assertIn("The targets span sections 8, 10. Mark one section per run.", result.stderr)

    def test_merge_noManifestOrNoIncludeFlag_namesCauseAndFix(self):
        self.root.mkdir()
        result = self.run_script("merge_proposal.py", "--audience", "technical")
        self.assertEqual(2, result.returncode)
        self.assertIn("Missing internal/manifest.json in", result.stderr)
        self.assertIn("Create the proposal with init_proposal.py", result.stderr)
        shutil.rmtree(self.root)
        self.run_init("--type", "technical")
        manifest = self.manifest()
        del manifest["technical"][0]["include"]
        (self.root / "internal" / "manifest.json").write_text(json.dumps(manifest), encoding="utf-8")
        result = self.run_script("merge_proposal.py", "--audience", "technical")
        self.assertIn("has no true or false include flag. Set include to true, or to false with an exclusion_reason.", result.stderr)


if __name__ == "__main__":
    unittest.main()
