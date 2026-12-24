import hashlib
import re
import sys
import tempfile
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "scripts"))

from merge_proposal import merge
from proposal_master import render_master
from proposal_template import TEMPLATE_PATH, parse_template
from validate_proposal import Report, validate

CLARIFICATIONS_TEMPLATE = TEMPLATE_PATH.parent / "open-items.md"
CLOSED_TODO = re.sub(r"(?m)^(\| [1-5] \| [^|]+ \| )- \| - \| Not started \| - \|$", r"\1Bid manager | 2026-12-20 | Complete | Checked |",
                     (TEMPLATE_PATH.parent / "22-todo.md").read_text(encoding="utf-8")).replace(
                         "buyer due | - |", "buyer due | 2026-12-10 |").replace("Submission due | - |", "Submission due | 2026-12-30 |")

PROBLEM = (
    "Applicants cannot see where their service requests stand, so they call the contact centre to ask. "
    "The agency's 2025 service report records about 40 percent of calls as status enquiries, which keeps "
    "agents from complex cases and lengthens waiting times. The root cause is that status changes stay inside "
    "the case system and are not shared with applicants. If nothing changes, call volumes grow with demand "
    "and the waiting-time target in the service charter remains out of reach.\n\n"
    "| Problem ID | Problem / Pain Point | Affected Stakeholders | Business Impact | Evidence / Source | Related Objective |\n"
    "| --- | --- | --- | --- | --- | --- |\n"
    "| PRB-001 | Applicants cannot see the status of their own requests | Applicants and contact centre agents "
    "| Repeat calls and longer waiting times | 2025 service report, p. 3 | OBJ-001 |\n"
)
OBJECTIVES = (
    "| Objective ID and objective | Problems addressed | Baseline | Target | Measure and source | Owner |\n"
    "| --- | --- | --- | --- | --- | --- |\n"
    "| OBJ-001 Reduce status calls | PRB-001 | 40 percent of calls | Agreed after design | Call reports | Service owner |\n"
)
SCOPE = (
    "**In scope**\n\n| Area | Included | Limits |\n| --- | --- | --- |\n"
    "| Applicant portal | Status view and history | Web channel only |\n\n"
    "**Out of scope**\n\n| Excluded item | Reason or boundary | Who covers it |\n| --- | --- | --- |\n"
    "| Case system changes | Owned by another supplier | Client IT |\n"
)
RESPONSIBILITIES = (
    "| Category | Activity | Example Co | Client | Third party |\n| --- | --- | --- | --- | --- |\n"
    "| Design | Requirements | Clarify and document | Approve within the review period | None |\n"
)
T_ZERO = "T0 is the kickoff date agreed by both parties after contract signature. Every later date counts from T0."
SUPPORT_ROWS = {
    "L1 support": "Out of scope | Client service desk | From launch",
    "L2 support": "Out of scope | Client IT | From launch",
    "L3 support": "Optional | Provider support lead | 12 months after warranty, business hours",
    "Operations": "Out of scope | Client IT | From launch",
    "Preventive maintenance": "Out of scope | Client IT | From launch",
    "Corrective maintenance": "In scope | Provider support lead | During warranty",
    "Enhancements": "Out of scope | Client product owner | Through change control",
    "Warranty": "In scope | Provider support lead | One month after final release",
}
SUPPORT = "| Service | Status | Owner | Period and coverage |\n| --- | --- | --- | --- |\n" + "".join(
    f"| {k} | {v} |\n" for k, v in SUPPORT_ROWS.items())
DEPENDENCIES = (
    "| Dependency | Owner | Needed by | Affects | Effect on ETA if late |\n| --- | --- | --- | --- | --- |\n"
    "| Named client project manager | Client sponsor | Before kickoff | T0 | T0 and all later dates move day for day |\n"
    "| Test environment access | Client IT | T0 + 2 weeks | Integration milestone | The milestone moves day for day |\n"
)
SPECIAL = {
    "5.2": SCOPE,
    "10.4": RESPONSIBILITIES,
    "11.1": T_ZERO,
    "14.1": SUPPORT,
    "16.2": DEPENDENCIES,
    "3.1": "Applicants lack visibility of their requests, which drives avoidable calls. The intended outcome is fewer status calls.",
    "4.2": PROBLEM,
    "4.3": OBJECTIVES,
    "5.3": "DEL-001 supplies the status view for clause 1. The service owner accepts it on AT-001 evidence.",
    "6.2": "Request tracking addresses PRB-001 and OBJ-001.",
    "6.6": "The applicant sees each saved status within five minutes.",
    "13.2": "AT-001 verifies that DEL-001 shows each saved change within five minutes against timestamped logs.",
    "13.5": "OBJ-001 is measured monthly by the service owner from status calls divided by all logged calls after launch.",
}


class ProposalTest(unittest.TestCase):
    def setUp(self):
        sandbox = tempfile.TemporaryDirectory()
        self.addCleanup(sandbox.cleanup)
        self.root = Path(sandbox.name).resolve()
        self.internal = self.root / "internal"
        self.internal.mkdir()
        source = self.root / "tender.txt"
        source.write_bytes(b"Test the response time and provide a separate price schedule.")
        self.manifest = dict(project="Portal", client="Agency", slug="portal", baseline="v0.1",
                             language="English", proposal_type="both",
                             sources=[dict(id="SRC-001", path=source.name, sha256=hashlib.sha256(source.read_bytes()).hexdigest())])
        self.paths = {}
        for audience in ("technical", "financial"):
            folder = self.root / audience / "chunks"
            folder.mkdir(parents=True)
            rows = self.manifest[audience] = []
            for section in parse_template():
                n = section.number
                if audience == "technical" and n == "19":
                    continue
                if audience == "financial" and n not in {"1", "2", "19", "20", "21"}:
                    continue
                path = self.paths[audience, n] = folder / section.filename
                rows.append(dict(section=n, order=int(n), status="Reviewed", include=True,
                                 file=path.relative_to(self.root).as_posix()))
                lines = [f"# {section.heading}"]
                for sub in section.subsections:
                    value = f"Response for {sub.number}."
                    if audience == "technical" and sub.number in SPECIAL:
                        value = SPECIAL[sub.number]
                    if audience == "financial" and sub.number == "19.3":
                        value = "The tracking service is priced in the signed schedule."
                    if audience == "technical" and sub.number == "20.7":
                        value = "Not applicable: priced schedules are submitted separately."
                    lines.extend([f"## {sub.heading}", value])
                path.write_text("\n\n".join(lines) + "\n", encoding="utf-8")
        self.home("technical:6.6, financial:19.3")

    def home(self, value, link="PRB-001 OBJ-001"):
        delivery = "DEL-001 AT-001" if "technical:" in value else ""
        if not delivery:
            link = ""
        (self.internal / "requirement-register.md").write_text(
            f"| REQ-001 | SRC-001 Clause 1 | Response time | Mandatory | {value} | {delivery} | Included | "
            f"Timing logs | None | {link} |\n", encoding="utf-8")

    def change(self, section, key, replacement):
        path = self.paths["technical", section]
        text = path.read_text(encoding="utf-8")
        self.assertIn(key, text)
        path.write_text(text.replace(key, replacement), encoding="utf-8")

    def check(self, name=None, result="Passed", release=True):
        report = Report(release)
        validate(self.root, self.manifest, report)
        self.assertEqual(result == "Failed", report.failed, report.checks)
        if name:
            checks = {c["check"]: c["result"] for c in report.checks}
            self.assertEqual(result, checks.get(name), report.checks)

    def test_validate_bothAudiences_passesWithSeparateOutputs(self):
        technical, financial = [merge(self.root, self.manifest, a).read_text(encoding="utf-8")
                                for a in ("technical", "financial")]
        self.assertNotIn("## 19.", technical)
        self.assertIn("## 19.", financial)
        self.assertIn("### 18.4 ", technical)
        self.assertNotIn("### 18.4 ", financial)
        self.check()

    def test_validate_singleAudience_usesOnlyRequestedSections(self):
        for kind, home in (("technical", "technical:6.6"), ("financial", "financial:19.3")):
            with self.subTest(kind=kind):
                other = "financial" if kind == "technical" else "technical"
                saved = self.manifest.pop(other)
                self.manifest["proposal_type"] = kind
                self.home(home)
                merge(self.root, self.manifest, kind)
                self.check()
                self.manifest[other] = saved

    def test_validate_emptyOrUnfilledSubsection_fails(self):
        previous = "Response for 4.4."
        for value in ("Not applicable: <reason>.", "| Owner |\n| --- |\n|   |", "REQ-001", ""):
            with self.subTest(value=value):
                self.change("4", previous, value)
                self.check("Included chunk headings, content and applicability", "Failed")
                previous = value

    def test_validate_excludedOnlyResponse_failsEvenWhenIdAppearsElsewhere(self):
        self.manifest["technical"][5].update(include=False, exclusion_reason="Excluded in error")
        self.change("18", "Response for 18.1.", "REQ-001 appears in the matrix.")
        self.check("Requirement coverage", "Failed")

    def test_validate_missingAudienceCoverage_blocksRelease(self):
        self.home("technical:6.6")
        self.check(result="Failed")

    def test_validate_subsectionAnchor_resolvesWithinResponseOnly(self):
        self.change("6", SPECIAL["6.6"], "### Load testing\n\nRecord the longest response time.")
        self.home("technical:6.6#load-testing, financial:19.3")
        self.check()
        self.home("technical:6.5#load-testing, financial:19.3")
        self.check("Requirement coverage", "Failed")

    def test_validate_tenderOmitsRequiredSubsection_failsDespiteCompleteCanonicalDraft(self):
        groups = [dict(section=r["section"], heading="Part " + r["section"]) for r in self.manifest["technical"]]
        self.manifest["submission_order"] = dict(technical=dict(
            title="Tender response", sections=groups, omit={"6.6": "Excluded in error"}))
        draft = merge(self.root, self.manifest, "technical")
        final = merge(self.root, self.manifest, "technical", submission=True)
        self.assertIn("### 6.6 ", draft.read_text(encoding="utf-8"))
        self.assertNotIn("### 6.6 ", final.read_text(encoding="utf-8"))
        self.check("Requirement coverage", "Failed")

    def test_merge_tenderOrder_preservesReferencesAndCanonicalDraft(self):
        file = self.paths["technical", "6"].name
        self.change("3", "Response for 3.2.", f"[Results]({file}#66-nonfunctional-requirements)")
        draft = merge(self.root, self.manifest, "technical")
        groups = [dict(section="3", heading="1. Overview"), dict(section=["6", "7"], heading="2. Design")]
        groups.extend(dict(section=r["section"], heading="Part " + r["section"])
                      for r in self.manifest["technical"] if r["section"] not in {"3", "6", "7", "8"})
        self.manifest["submission_order"] = dict(technical=dict(
            title="Tender response", sections=groups, omit={"8": "No analytics scope"},
            headings={"6.6": "2.1 Performance"}))
        final = merge(self.root, self.manifest, "technical", submission=True).read_text(encoding="utf-8")
        self.assertTrue(final.startswith("# Tender response\n\n## 1. Overview"))
        self.assertIn("[Results](#21-performance)", final)
        self.assertNotIn("### 20.7 ", final)
        self.assertNotIn("### 8.1 ", final)
        self.assertIn("### 8.1 ", draft.read_text(encoding="utf-8"))
        self.check()

    def test_validate_bidEvidence_requiresVerifiedFileForRelease(self):
        file = "technical/attachments/proof.pdf"
        item = dict(id="EV-001", audience="technical", file=file, verified=False)
        self.manifest["attachments"] = [item]
        self.home("technical:EV-001, financial:19.3")
        self.check("Missing or unverified bid evidence", "Partial", release=False)
        (self.root / file).parent.mkdir()
        (self.root / file).write_bytes(b"sample evidence")
        self.check("Missing or unverified bid evidence", "Failed")
        item["verified"] = True
        self.check("Missing or unverified bid evidence", "Failed")
        item["sha256"] = hashlib.sha256((self.root / file).read_bytes()).hexdigest()
        self.check()
        (self.root / file).write_bytes(b"replacement")
        self.check("Missing or unverified bid evidence", "Failed")

    def completed_handoff(self, marker="Recorded input"):
        template = (TEMPLATE_PATH.parent / "internal" / "brd-handoff.md").read_text(encoding="utf-8")
        values = {
            "Technical proposal file": "Portal v0.1 draft",
            "PRB ID and problem": "PRB-001 Applicants cannot see the status of their own requests.",
            "Operational, financial": "Repeat status calls per SRC-001 clause 1",
            "OBJ IDs from": "OBJ-001",
            "OBJ ID, business": "OBJ-001 Reduce status calls. The service owner tracks the share monthly.",
            "REQ ID, product": "REQ-001 SRC-001 Clause 1",
            "§, DEL": "5.3 DEL-001. Confirm AT-001 timing checks.",
            "Authorizing": "Pending",
            "PRB and OBJ": "PRB-001 OBJ-001 REQ-001",
            "AT ID": "AT-001 verifies response time from saved changes.",
            " ": "[x]",
        }

        def fill(match):
            return next((v for k, v in values.items() if match[1].startswith(k)), marker)
        return re.sub(r"\[([^\]\n]+)\]", fill, template)

    def test_validate_requestedHandoff_requiresSeparateCompletedFile(self):
        self.manifest["brd_handoff"] = True
        self.check("Internal BRD handoff", "Failed")
        path = self.internal / "brd-handoff.md"
        template = (TEMPLATE_PATH.parent / "internal" / path.name).read_text(encoding="utf-8")
        path.write_text(template, encoding="utf-8")
        self.check("Internal BRD handoff", "Failed")
        path.write_text("\n".join(line for line in template.splitlines() if line.startswith("## ")), encoding="utf-8")
        self.check("Internal BRD handoff", "Failed")
        path.write_text(re.sub(r"\[[^\]\n]+\]", "Recorded input", template), encoding="utf-8")
        self.check("Internal BRD handoff", "Failed")
        path.write_text(self.completed_handoff(), encoding="utf-8")
        self.check("Internal BRD handoff")
        path.write_text(path.read_text(encoding="utf-8") + "\nConsult Q-456.\n", encoding="utf-8")
        self.check("Clarification IDs resolve", "Failed")
        (self.internal / "open-items.md").write_text("| Q-456 | Clarify scope |\n", encoding="utf-8")
        self.check()
        self.change("3", "Response for 3.2.", "[Private](../../internal/brd-handoff.md)")
        self.check("Included chunk headings, content and applicability", "Failed")
        with self.assertRaises(ValueError):
            merge(self.root, self.manifest, "technical")

    def test_merge_requestedHandoff_staysSeparateFromAllClientDrafts(self):
        handoff = self.internal / "brd-handoff.md"
        marker = "Private BRD review 857"
        template = (TEMPLATE_PATH.parent / "internal" / handoff.name).read_text(encoding="utf-8")
        content = self.completed_handoff(marker).encode("utf-8")
        handoff.write_bytes(content)
        self.manifest.update(brd_handoff=True, submission_order={})
        master = self.master()
        with master.open("a", encoding="utf-8") as stream:
            stream.write("[BRD handoff](internal/brd-handoff.md)\nPrivate master note 127\n")
        for audience in ("technical", "financial"):
            rows = self.manifest[audience]
            groups = [dict(section=r["section"], heading="Part " + r["section"]) for r in rows]
            self.manifest["submission_order"][audience] = dict(title="Portal offer", sections=groups)
            diverted = [dict(rows[0], file="internal/brd-handoff.md"), *rows[1:]]
            for submission in (False, True):
                with self.subTest(audience=audience, submission=submission):
                    draft = merge(self.root, self.manifest, audience, submission).read_text(encoding="utf-8")
                    self.assertIn("Response for 1.1.", draft)
                    self.assertNotIn(marker, draft)
                    self.assertNotIn(handoff.name, draft)
                    self.assertNotIn(master.name, draft)
                    self.assertNotIn("Private master note 127", draft)
                    with self.assertRaisesRegex(ValueError, "brd-handoff"):
                        merge(self.root, {**self.manifest, audience: diverted}, audience, submission)
        self.assertEqual(content, handoff.read_bytes())
        self.check("Internal BRD handoff")

    def test_validate_submissionLabels_checksPriceAndUnresolvedQuestions(self):
        groups = [dict(section=r["section"], heading="Part " + r["section"]) for r in self.manifest["technical"]]
        plan = dict(title="Portal total USD 500", sections=groups)
        self.manifest["submission_order"] = dict(technical=plan)
        merge(self.root, self.manifest, "technical", submission=True)
        self.check("Technical price warnings", "Failed")
        plan.update(title="Portal", headings={"13.2": "[NEEDS CLARIFICATION Q-099: Which test?]"})
        merge(self.root, self.manifest, "technical", submission=True)
        self.check("Clarification IDs resolve", "Failed")
        (self.internal / "open-items.md").write_text("| Q-099 | Which test? |\n", encoding="utf-8")
        self.check("Unresolved markers in output headings", "Failed")

    def test_validate_windowsBom_readsAndMergesCover(self):
        path = self.paths["technical", "1"]
        path.write_text(path.read_text(encoding="utf-8"), encoding="utf-8-sig")
        merge(self.root, self.manifest, "technical")
        self.check()

    def test_validate_pendingRequirementWithTwoHomes_countsOneUnfinishedItem(self):
        self.home("technical:6.6, technical:6.1, financial:19.3")
        self.manifest["technical"][5]["status"] = "Pending"
        report = Report()
        validate(self.root, self.manifest, report)
        self.assertFalse(report.failed, report.checks)
        details = next(c for c in report.checks if c["check"] == "Unfinished requirement mapping")
        self.assertEqual("Partial", details["result"])
        self.assertEqual(["REQ-001"], details["evidence"]["pending"])
        self.check("Unfinished requirement mapping", "Failed")

    def test_validate_unreviewedPrice_warnsOnDraftAndBlocksRelease(self):
        self.change("17", "Response for 17.3.", "Previous contract value SAR 500")
        self.check("Technical price warnings", "Partial", release=False)
        self.check("Technical price warnings", "Failed")
        value = self.paths["technical", "17"].read_text(encoding="utf-8")
        self.manifest["price_reviews"] = [dict(section="17", sha256=hashlib.sha256(value.encode()).hexdigest(),
                                               reason="Historic contract value required for qualification")]
        self.check("Technical price warnings")
        self.change("17", "SAR 500", "SAR 600")
        self.check("Technical price warnings", "Failed")

    def test_validate_notApplicableWithExtraLines_fails(self):
        cases = (("20", "Not applicable: priced schedules are submitted separately.", "\n\nSAR 100 total"),
                 ("8", "Response for 8.4.", "\n\n| Model | Use |"))
        for section, original, extra in cases:
            with self.subTest(section=section):
                reasoned = original if original.startswith("Not applicable") else "Not applicable: no AI scope."
                self.change(section, original, reasoned)
                self.check(release=False)
                self.change(section, reasoned, reasoned + extra)
                self.check("Included chunk headings, content and applicability", "Failed", release=False)
                self.change(section, reasoned + extra, original)

    def test_validate_problemFraming_rejectsWeakOrUntracedProblems(self):
        row = "| PRB-001 | Applicants cannot see the status of their own requests |"
        cases = {
            "NotApplicable": ("4", PROBLEM, "Not applicable: the tender states no problem."),
            "HeadingOnly": ("4", PROBLEM, PROBLEM.split("\n\n")[1]),
            "NoTable": ("4", PROBLEM, PROBLEM.split("\n\n")[0]),
            "SolutionAsProblem": ("4", row, "| PRB-001 | Implement a new customer portal for all applicants |"),
            "Label": ("4", row, "| PRB-001 | Poor visibility |"),
            "OneWordImpact": ("4", "| Repeat calls and longer waiting times |", "| Slow |"),
            "NoId": ("4", "| PRB-001 |", "| P1 |"),
            "UnknownObjective": ("4", "p. 3 | OBJ-001 |", "p. 3 | OBJ-009 |"),
            "NoObjective": ("4", "p. 3 | OBJ-001 |", "p. 3 | Faster service |"),
            "NotInSolution": ("6", "Request tracking addresses PRB-001 and OBJ-001.", "Request tracking for applicants."),
            "SalesPitch": ("3", SPECIAL["3.1"], "Our experienced team offers a digital platform with a full suite of services."),
            "SummaryNotApplicable": ("3", SPECIAL["3.1"], "Not applicable: covered in section 4."),
        }
        for name, (section, old, new) in cases.items():
            with self.subTest(case=name):
                self.change(section, old, new)
                self.check("Business problem framing and traceability", "Failed", release=False)
                self.change(section, new, old)
        self.check()

    def test_validate_problemOutsideScope_needsNoSolutionTrace(self):
        self.change("4", "p. 3 | OBJ-001 |", "p. 3 | Outside proposed scope: staffing is a client decision |")
        self.change("6", "Request tracking addresses PRB-001 and OBJ-001.", "Request tracking for applicants.")
        self.change("4", OBJECTIVES, "Not applicable: no client objective falls within this bid.")
        self.change("13", SPECIAL["13.5"], "Not applicable: the client owns post-launch reporting.")
        self.home("technical:6.6, financial:19.3", "Not applicable: administrative condition only")
        self.check("Business problem framing and traceability")

    def test_validate_problemTraceWithPendingSolution_isPartialNotFailed(self):
        self.change("6", "Request tracking addresses PRB-001 and OBJ-001.", "Request tracking for applicants.")
        self.manifest["technical"][6]["status"] = "Pending"
        self.check("Problem traceability awaiting solution sections", "Partial", release=False)

    def test_validate_marketingLanguageInProblem_warnsThenBlocksRelease(self):
        self.change("3", "drives avoidable calls", "drives avoidable calls despite a world-class team")
        self.check("Generic language in problem framing", "Partial", release=False)
        self.check("Generic language in problem framing", "Failed")

    def test_release_knownCurrencyPositions_failOnlyOnTechnicalSide(self):
        for fee in ("500 USD", "٥٠٠ ر.س", "500 SR", "500 EUR", "SAR 500", "٥٠٠ ريال", "500 SAR",
                    "ر. س ٥٠٠", "USD\u00a0 1,000.00", "٥٬٠٠٠٫٢٥\u200f ر.س", "€500", "500 $", "٢٥٠ ريالاً", "| USD | 500 |", "ريالاً ٢٥٠", "Fee (USD): 500",
                    "| Item | Fee (USD) |\n| --- | --- |\n| Training | 500 |"):
            with self.subTest(fee=fee):
                self.change("17", "Response for 17.3.", fee)
                self.check("Technical price warnings", "Failed")
                self.change("17", fee, "Response for 17.3.")
        self.change("17", "Response for 17.3.", "500 licenses with 99.9 percent availability under SR-001.")
        with self.paths["financial", "19"].open("a", encoding="utf-8") as stream:
            stream.write("\nThe fee is ٥٠٠ ر.س per service period.\n")
        self.check("Technical price warnings")

    def test_release_previousPreviewAndMissingCombined_blockRelease(self):
        self.manifest["mode"] = "combined"
        self.check("Current merged and submission drafts", "Failed")
        for audience in ("technical", "financial"):
            merge(self.root, self.manifest, audience)
        self.check()
        (self.root / "TECHNICAL-portal-v0.0-PREVIEW.md").write_text("Old draft", encoding="utf-8")
        self.check("Current merged and submission drafts", "Failed")

    def test_release_unregisteredLinkedProof_andPricedText_fail(self):
        path = self.root / "technical" / "attachments" / "certificate.txt"
        path.parent.mkdir()
        path.write_bytes(b"Certificate supplied for the stated service.")
        self.change("17", "Response for 17.3.", "[Letter](../attachments/certificate.txt)")
        self.check("Release inventory", "Failed")
        item = dict(id="EV-001", audience="technical", file="technical/attachments/certificate.txt",
                    verified=True, sha256=hashlib.sha256(path.read_bytes()).hexdigest())
        self.manifest["attachments"] = [item]
        self.check()
        path.write_bytes(b"Delivery fee 500 USD")
        item["sha256"] = hashlib.sha256(path.read_bytes()).hexdigest()
        self.check("Audience attachment locations", "Failed")

    def test_release_mappedDraft_takesPrecedenceInInventory(self):
        self.manifest.update(submission_order={}, mode="combined", brd_handoff=True)
        (self.internal / "brd-handoff.md").write_text(self.completed_handoff(), encoding="utf-8")
        for audience in ("technical", "financial"):
            merge(self.root, self.manifest, audience)
            groups = [dict(section=r["section"], heading="Part " + r["section"])
                      for r in reversed(self.manifest[audience])]
            self.manifest["submission_order"][audience] = dict(title="عرض الخدمات", sections=groups)
            merge(self.root, self.manifest, audience, submission=True)
        report = Report(True)
        validate(self.root, self.manifest, report)
        self.assertFalse(report.failed, report.checks)
        self.assertEqual({"technical", "financial"}, {row["audience"] for row in report.inventory})
        self.assertEqual(2, len(report.inventory))
        for row in report.inventory:
            self.assertTrue(row["file"].endswith("-SUBMISSION.md"))
            self.assertEqual(row["sha256"], hashlib.sha256((self.root / row["file"]).read_bytes()).hexdigest())

    def test_release_mappedDraftLosesOnlySolutionOrObjective_fails(self):
        groups = [dict(section=r["section"], heading="Part " + r["section"]) for r in self.manifest["technical"]]
        for key in ("4.3", "6.2"):
            with self.subTest(key=key):
                self.manifest["submission_order"] = dict(technical=dict(
                    title="Tender response", sections=groups, omit={key: "Omitted in error"}))
                merge(self.root, self.manifest, "technical", submission=True)
                self.check("Business problem framing and traceability", "Failed")

    def test_release_handoffReferencesOrAuthorityDoNotMatch_rejects(self):
        self.manifest["brd_handoff"] = True
        path = self.internal / "brd-handoff.md"
        good = self.completed_handoff()
        for old, new in (("PRB-001", "PRB-009"), ("OBJ-001", "OBJ-005"), ("SRC-001", "SRC-007"),
                         ("REQ-001", "REQ-007"), ("DEL-001", "DEL-099"), ("AT-001", "AT-789"),
                         ("v0.1", "v0.2"), ("Pending", "Authorized today"), ("Pending", "SRC-001"),
                         ("PRB-001 OBJ-001 REQ-001", "PRB-001 OBJ-001"),
                         ("Confirm AT-001 timing checks.", "Confirm timing checks."),
                         ("AT-001 verifies response time", "Verify response time"), ("[x]", "[ ]"),
                         ("Repeat status calls", "Budget ٥٠٠ ر.س")):
            with self.subTest(old=old):
                self.assertIn(old, good)
                path.write_text(good.replace(old, new), encoding="utf-8")
                self.check("Internal BRD handoff", "Failed")
        path.write_text(good, encoding="utf-8")
        self.manifest["handoff_requirements"] = ["REQ-001"]
        self.check()
        self.manifest["handoff_requirements"] = ["REQ-777"]
        self.check("Internal BRD handoff", "Failed")

    def test_release_handoffCopiedAsEvidence_blocksEvenWhenRenamed(self):
        self.manifest["brd_handoff"] = True
        data = self.completed_handoff().encode()
        (self.internal / "brd-handoff.md").write_bytes(data)
        path = self.root / "technical" / "attachments" / "notes.pdf"
        path.parent.mkdir()
        path.write_bytes(data)
        self.manifest["attachments"] = [dict(id="EV-001", audience="technical",
            file="technical/attachments/notes.pdf", verified=True, sha256=hashlib.sha256(data).hexdigest())]
        self.check("Audience attachment locations", "Failed")

    def test_release_outcomeTable_needsCompleteMeasurements(self):
        table = ("| Objective | Success measure | Baseline | Target | Method and source | Frequency | Owner |\n"
                 "| --- | --- | --- | --- | --- | --- | --- |\n"
                 "| OBJ-001 | Status call share | Prior month | Confirm at discovery | Call log ratio | Weekly | Owner |")
        self.change("13", SPECIAL["13.5"], table)
        self.check("Business outcome verification")
        self.change("13", table, table.replace("Confirm at discovery", "قيد التحديد"))
        self.check("Business outcome verification", "Failed")
        self.change("13", "قيد التحديد", "Confirm at discovery")
        self.change("13", table, table.replace("| Weekly |", "|  |"))
        self.check("Business outcome verification", "Failed")

    def test_release_measurementPlanInObjectives_needsCompleteRows(self):
        table = ("| Objective ID and objective | Problems addressed | Baseline | Target | Measure, method and source "
                 "| Frequency | Owner |\n| --- | --- | --- | --- | --- | --- | --- |\n"
                 "| OBJ-001 Reduce status calls | PRB-001 | Prior month | Agree after design | Call log ratio | Weekly | Owner |\n")
        self.change("4", OBJECTIVES, table)
        self.change("13", SPECIAL["13.5"], "The service owner reviews the results four weeks after launch.")
        self.check("Business outcome verification")
        for value in ("Unknown", "قيد التحديد", "To be determined."):
            with self.subTest(value=value):
                self.change("4", "Call log ratio", value)
                self.check("Business outcome verification", "Failed")
                self.change("4", value, "Call log ratio")
        self.change("4", "| Weekly |", "|  |")
        self.check("Business outcome verification", "Failed")

    def test_release_unresolvedQuestionAlone_requiresCitedAnswerOrAssumption(self):
        self.change("4", "2025 service report, p. 3", "Q-001")
        (self.internal / "open-items.md").write_text("| Q-001 | Evidence needed | Open |\n", encoding="utf-8")
        self.check("Problem evidence awaiting confirmation", "Failed")
        self.change("4", "Q-001", "Assumption pending Q-001")
        self.assertIsNone(self.clarification_check("Problem evidence awaiting confirmation", release=True))
        self.clarifications()
        self.check("Internal question IDs in client text", "Failed")
        (self.internal / "open-items.md").write_text("", encoding="utf-8")
        self.clarifications("Q-001 | Scope & Requirements | How many enquiries a month? | Tender p. 3 | 40 a month | Reply 2, 2026-11-25 | 4.2 | Round 1, 2026-11-20, inquiry 4 | Applied")
        self.check()

    def test_release_bareObjectiveIDs_doNotDemonstrateOutcomes(self):
        for value in ("OBJ-001", "The measurement details for OBJ-001 remain entirely undecided."):
            self.change("13", SPECIAL["13.5"], value)
            self.check("Business outcome verification", "Failed")
            self.change("13", value, SPECIAL["13.5"])

    def test_release_arabicSubmissionWithUnmappedHeadings_needsTranslation(self):
        self.manifest["language"] = "Arabic"
        groups = [dict(section=r["section"], heading="الجزء " + r["section"]) for r in self.manifest["technical"]]
        self.manifest["submission_order"] = dict(technical=dict(title="خدمات المواعيد", sections=groups))
        merge(self.root, self.manifest, "technical", submission=True)
        self.check("Current merged and submission drafts", "Failed")

    def test_release_emptyReviewRecord_needsCompletion(self):
        (self.internal / "review-checklist.md").write_text("  \n", encoding="utf-8")
        self.check("Internal review records", "Failed")

    def clarifications(self, *rows):
        header = CLARIFICATIONS_TEMPLATE.read_text(encoding="utf-8")
        (self.root / "open-items.md").write_text(header + "".join(f"| {row} |\n" for row in rows), encoding="utf-8")

    def clarification_check(self, name="Buyer clarifications", release=False):
        report = Report(release)
        validate(self.root, self.manifest, report)
        return {c["check"]: c for c in report.checks}.get(name)

    def test_validate_bidTeamRowInBuyerRegister_reported(self):
        self.change("16", "Response for 16.1.", "Assumption for Q-102: all data stays in the Kingdom.")
        self.clarifications(
            "Q-101 | Network & Connectivity | Should we offer a discount to beat competitors? | Ask the bid owner | Pending | - | 6.4 | - | Open",
            "Q-102 | Security and Privacy | Should the service provider assume data is hosted in-country? | Cyber clause 11 | No reply by the deadline. Assumption in 16.1. | - | 9.4, 16.1 | Round 1, 2026-11-20, inquiry 4 | Closed without answer")
        found = self.clarification_check("Internal questions in the buyer register")
        self.assertEqual("Partial", found["result"])
        self.assertIn("Q-101", str(found["evidence"]))
        self.assertNotIn("Q-102", str(found["evidence"]))
        self.assertEqual("Failed", self.clarification_check("Internal questions in the buyer register", release=True)["result"])

    def test_validate_firstPersonQuestionInBuyerRegister_reported(self):
        name = "Internal questions in the buyer register"
        for question, flagged in (("Do we have a reference for this work?", True), ("Can we reuse the old design?", True),
                                  ("We still need to ask the team about hosting.", True),
                                  ("Should the service provider assume hosting in-country?", False),
                                  ("Will the client provide test data?", False)):
            with self.subTest(question=question):
                self.clarifications(f"Q-101 | Network & Connectivity | {question} | Clause 4 | Pending | - | 6.4 | - | Open")
                found = self.clarification_check(name)
                self.assertEqual(flagged, found is not None and "Q-101" in str(found["evidence"]), found)

    def test_validate_buyerClarifications_validRows_pass(self):
        self.change("16", "Response for 16.1.", "Assumption for Q-102: all data stays in the Kingdom.")
        marker = "[NEEDS CLARIFICATION Q-104: Which sites?](../../open-items.md)"
        self.change("5", "| Web channel only |", f"| {marker} |")
        self.clarifications(
            "Q-101 | Network & Connectivity | Which VPN is used? | Tender clause 4.2 | Site-to-site IPsec | Portal reply 12, 2026-12-01 | 6.4, technical:7.3 | Round 1, 2026-11-20, inquiry 7 | Applied",
            "Q-102 | Security and Privacy | Is data hosted in-country? | Cyber clause 11 | No reply by the deadline. Assumption in 16.1. | - | 9.4, 16.1 | Round 1, 2026-11-20, inquiry 4 | Closed without answer",
            "Q-103 | Commercial & Contractual | Is VAT included? | Pricing form | Yes, 15 percent | Addendum 2 | financial:19.4 | - | Applied",
            "Q-104 | Scope & Requirements | Which sites? | Clause 3.2 | Pending | - | 5.2 | Round 1, 2026-11-20, inquiry 4 | Sent",
            "Q-105 | Operations & Support | Which hours? | Clause 9 | Riyadh hours | Addendum 3 | 14.1 | - | Superseded")
        self.assertEqual("Passed", self.clarification_check()["result"])
        self.assertIsNone(self.clarification_check("Buyer clarifications without markers for manual review"))

    def test_validate_buyerClarifications_blockingStatuses_partialUntilRelease(self):
        for row in ("Q-101 | Scope & Requirements | Which sites? | Clause 3.2 | Pending | - | 5.2, 5.5 | - | Open",
                    "Q-101 | Scope & Requirements | Which sites? | Clause 3.2 |  | - | 5.2 | Round 1, 2026-11-20, inquiry 4 | Sent",
                    "Q-101 | Scope & Requirements | Which sites? | Clause 3.2 | Riyadh only | Reply 4 | 5.2 | Round 1, 2026-11-20, inquiry 4 | Answered"):
            with self.subTest(row=row):
                self.clarifications(row)
                self.check("Buyer clarifications awaiting answers", "Partial", release=False)
                self.check("Buyer clarifications awaiting answers", "Failed")
                self.assertEqual("Not run", self.clarification_check("Buyer clarifications without markers for manual review")["result"])

    def test_validate_buyerClarifications_invalidRows_fail(self):
        base = "Q-101 | Scope & Requirements | Which sites? | Clause 3.2 | {a} | {s} | {sec} | {sent} | {st}"
        cases = {
            "category": ("Q-101 | Hardware | Which sites? | Clause 3.2 | Pending | - | 5.2 | - | Open", "Scope & Requirements; Solution"),
            "status": (base.format(a="Pending", s="-", sec="5.2", sent="-", st="Waiting"), "status"),
            "section": (base.format(a="Pending", s="-", sec="5.9, 30", sent="-", st="Open"), "not included"),
            "audience": (base.format(a="Pending", s="-", sec="technical:19.4", sent="-", st="Open"), "not included"),
            "lettered": (base.format(a="Pending", s="-", sec="5A.99, 20Z", sent="-", st="Open"), "not included"),
            "no section": (base.format(a="Pending", s="-", sec="", sent="-", st="Open"), "name every affected section"),
            "id": ("CQ-1 | Scope & Requirements | Which sites? | Clause 3.2 | Pending | - | 5.2 | - | Open", "Q-NNN"),
            "open answered": (base.format(a="Riyadh", s="-", sec="5.2", sent="-", st="Open"), "set the status to Answered"),
            "open sent": (base.format(a="Pending", s="-", sec="5.2", sent="Round 1", st="Open"), "set the status to Sent"),
            "sent empty": (base.format(a="Pending", s="-", sec="5.2", sent="-", st="Sent"), "round, date and buyer reference"),
            "applied tbd": (base.format(a="TBD", s="Reply 4", sec="5.2", sent="Round 1, 2026-11-20, inquiry 4", st="Applied"), "answer text and its source"),
            "applied no source": (base.format(a="Riyadh", s="-", sec="5.2", sent="Round 1, 2026-11-20, inquiry 4", st="Applied"), "answer text and its source"),
            "superseded": (base.format(a="Riyadh", s="", sec="5.2", sent="-", st="Superseded"), "later question"),
            "closed number": (base.format(a="No reply; we assume 2 sites", s="-", sec="5.2", sent="Round 1, 2026-11-20, inquiry 4", st="Closed without answer"), "such as 16.1"),
            "closed no assumption": (base.format(a="No reply. See 16.1.", s="-", sec="5.2", sent="Round 1, 2026-11-20, inquiry 4", st="Closed without answer"), "must state the assumption"),
            "closed unrelated assumption": (base.format(a="No reply. Assumption in 16.1.", s="-", sec="5.2", sent="Round 1, 2026-11-20, inquiry 4", st="Closed without answer"), "cite Q-101"),
            "closed never sent": (base.format(a="No reply. Assumption in 16.1.", s="-", sec="5.2", sent="-", st="Closed without answer"), "only a sent question"),
            "sent date only": (base.format(a="Pending", s="-", sec="5.2", sent="2026-11-20", st="Sent"), "round, the date"),
            "superseded unknown": (base.format(a="Riyadh", s="Q-999", sec="5.2", sent="-", st="Superseded"), "later question"),
            "details": ("Q-101 | Scope & Requirements | Which sites? |  | Pending | - | 5.2 | - | Open", "document and clause"),
            "internal ids": ("Q-101 | Scope & Requirements | Which sites? | SRC-001 clause 3 | Pending | - | 5.2 | - | Open", "internal IDs"),
            "internal": ("Q-004 | Scope & Requirements | Which sites? | Clause 3.2 | Riyadh | Reply 4 | 5.2 | Round 1, 2026-11-20, inquiry 4 | Applied", "internal/open-items.md"),
            "sent no date": (base.format(a="Pending", s="-", sec="5.2", sent="yes", st="Sent"), "YYYY-MM-DD"),
            "long internal id": ("Q-101 | Scope & Requirements | Which sites? | See REQ-P-004-001 | Pending | - | 5.2 | - | Open", "internal IDs"),
            "question cross reference": ("Q-101 | Scope & Requirements | Which sites? | Clause 3, see Q-029 | Pending | - | 5.2 | - | Open", "internal IDs"),
            "cells": ("Q-101 | Scope & Requirements | Which `a|b` sites? | Clause 3.2 | Pending | - | 5.2 | - | Open", "expected 9"),
        }
        (self.internal / "open-items.md").write_text("| Item ID | Question |\n| --- | --- |\n| Q-004 | Internal |\n", encoding="utf-8")
        for name, (row, message) in cases.items():
            with self.subTest(case=name):
                self.clarifications(row)
                found = self.clarification_check()
                self.assertEqual("Failed", found["result"])
                self.assertIn(message, str(found["evidence"]))

    def test_validate_buyerClarifications_markers_mustSitInListedSections(self):
        marker = "[NEEDS CLARIFICATION Q-101: Which sites?](../../open-items.md)"
        self.change("5", "| Web channel only |", f"| {marker} |")
        row = "Q-101 | Scope & Requirements | Which sites? | Clause 3.2 | {a} | {s} | {sec} | {sent} | {st}"
        self.clarifications(row.format(a="Pending", s="-", sec="5.2", sent="-", st="Open"))
        self.check("Clarification IDs resolve", "Passed", release=False)
        self.assertEqual("Passed", self.clarification_check()["result"])
        self.clarifications(row.format(a="Pending", s="-", sec="6.1", sent="-", st="Open"))
        self.assertIn("technical:5.2 is not listed", str(self.clarification_check()["evidence"]))
        self.clarifications(row.format(a="Riyadh only", s="Reply 4", sec="5", sent="Round 1, 2026-11-20, inquiry 4", st="Applied"))
        self.assertIn("marker remains", str(self.clarification_check()["evidence"]))
        self.manifest["technical"][4]["status"] = "Pending"
        self.assertEqual("5", self.manifest["technical"][4]["section"])
        self.assertIn("marker remains", str(self.clarification_check()["evidence"]))
        self.change("5", f"| {marker} |", "| Riyadh only |")
        self.assertEqual("Passed", self.clarification_check()["result"])

    def test_validate_buyerClarifications_everyTableAndCrossReference(self):
        header = CLARIFICATIONS_TEMPLATE.read_text(encoding="utf-8")
        second = header.split("\n", 4)[-1]
        (self.root / "open-items.md").write_text(
            header + "| Q-101 | Scope & Requirements | Which sites? | Clause 3.2 | Riyadh | Reply 4 | 5.2 | Round 1, 2026-11-20, inquiry 4 | Applied |\n\n## Round 2\n\n"
            + second + "| Q-102 | Hardware | x | Clause 1 | Pending | - | 99 | - | Whatever |\n", encoding="utf-8")
        self.assertIn("Q-102", str(self.clarification_check()["evidence"]))
        self.clarifications("Q-101 | Scope & Requirements | Which sites? | Clause 3.2 | Riyadh | Reply 4 | 5.2 | Round 1, 2026-11-20, inquiry 4 | Applied")
        (self.internal / "open-items.md").write_text("| Internal | Buyer |\n| --- | --- |\n| Q-101 | Q-201 |\n", encoding="utf-8")
        self.assertEqual("Passed", self.clarification_check()["result"])

    def test_buyerClarifications_recordsTable_matchesValidator(self):
        from clarifications import CATEGORIES
        records = (TEMPLATE_PATH.parents[1] / "references" / "records.md").read_text(encoding="utf-8")
        section = records.split("## Buyer clarifications")[1].split("\n## ")[0]
        rows = re.findall(r"^\| ([^|]+?) \| [^|]+ \| ([\d, ]+) \|$", section, re.M)
        self.assertEqual({k: v for k, v in CATEGORIES.items()},
                         {name: tuple(x.strip() for x in homes.split(",")) for name, homes in rows})
        from clarifications import STATUSES
        self.assertEqual(list(STATUSES), re.findall(r"^\| `([^`]+)` \|", section, re.M))
        header = next(line for line in CLARIFICATIONS_TEMPLATE.read_text(encoding="utf-8").splitlines() if line.startswith("| Clarification ID"))
        self.assertIn(header, section)

    def test_exportClarifications_writesBuyerColumnsForOpenRowsOnly(self):
        from export_clarifications import export
        self.clarifications(
            "Q-101 | Scope & Requirements | Which sites? | Clause 3.2 | Pending | - | 5.2 | - | Open",
            "Q-102 | Scope & Requirements | Which hours? | Clause 4 | Pending | - | 5.2 | Round 1 | Sent")
        out, count = export(self.root, 2, "Clarification requests")
        text = out.read_text(encoding="utf-8")
        self.assertEqual((1, "open-items-round-2-BUYER.md"), (count, out.name))
        self.assertIn("| Q-101 | Scope & Requirements | Which sites? | Clause 3.2 |", text)
        self.assertIn("| Clarification ID | Clarification category |", text)
        self.assertNotIn("Q-102", text)
        self.assertNotIn("Affected", text)
        with self.assertRaisesRegex(ValueError, "already in open-items-round-2-BUYER.md"):
            export(self.root, 3, "Clarification requests")
        out.unlink()
        self.clarifications("Q-101 | Scope & Requirements | Which `a\\|b` sites? | See REQ-P-004-001 | Pending | - | 5.2 | - | Open")
        with self.assertRaisesRegex(ValueError, "internal IDs"):
            export(self.root, 2, "Clarification requests")
        self.clarifications("Q-101 | Scope & Requirements | Which `a\\|b` sites? | Clause 3.2 | Pending | - | 5.2 | - | Open")
        out, _ = export(self.root, 2, "Clarification requests", ("A", "B", "C", "D"))
        text = out.read_text(encoding="utf-8")
        self.assertIn("| A | B | C | D |", text)
        self.assertIn("`a\\|b`", text)
        self.assertNotIn("\\\\|", text)

    def test_validate_buyerCopies_mustMatchRegister(self):
        from export_clarifications import export
        self.clarifications("Q-101 | Scope & Requirements | Which sites? | Clause 3.2 | Pending | - | 5.2 | - | Open")
        out, _ = export(self.root, 1, "Clarification requests")
        self.assertEqual("Passed", self.clarification_check()["result"])
        self.assertEqual(["Q-101: open, already in open-items-round-1-BUYER.md. Set it to Sent once sent, or delete the copy."],
                         self.clarification_check("Buyer clarifications awaiting answers")["evidence"])
        self.clarifications("Q-101 | Scope & Requirements | Which sites? | Clause 3.2 | Pending | - | 5.2 | Round 1, 2026-11-20, inquiry 4 | Sent")
        self.assertEqual("Passed", self.clarification_check()["result"])
        self.assertNotIn("already in", str(self.clarification_check("Buyer clarifications awaiting answers")["evidence"]))
        text = out.read_text(encoding="utf-8")
        for changed, message in ((text.replace("Clause 3.2", "SRC-001 clause 3, SAR 1,200,000"), "differs"),
                                 (text + "| Q-109 | Hardware | x | y |\n", "Q-109 is not in"),
                                 (text.replace("| Clarification details |", "| Clarification details | Affected sections |")
                                  .replace("| --- | --- | --- | --- |", "| --- | --- | --- | --- | --- |")
                                  .replace("Clause 3.2 |", "Clause 3.2 | 5.2 |"), "only the 4 buyer columns")):
            with self.subTest(message=message):
                out.write_text(changed, encoding="utf-8")
                found = self.clarification_check()
                self.assertEqual("Failed", found["result"])
                self.assertIn(message, str(found["evidence"]))

    def test_validate_buyerClarifications_closedStatusesRemoveMarkers(self):
        marker = "[NEEDS CLARIFICATION Q-101: Which sites?](../../open-items.md)"
        self.change("5", "| Web channel only |", f"| {marker} |")
        self.change("16", "Response for 16.1.", "Assumption for Q-101: two sites.")
        for answer, source, status in (("No reply. Assumption in 16.1.", "-", "Closed without answer"),
                                       ("Riyadh only", "Addendum 2", "Superseded")):
            with self.subTest(status=status):
                self.clarifications(f"Q-101 | Scope & Requirements | Which sites? | Clause 3.2 | {answer} | {source} | 5.2, 16.1 | Round 1, 2026-11-20, inquiry 4 | {status}")
                self.assertIn("marker remains in technical:5.2", str(self.clarification_check()["evidence"]))

    def test_validate_buyerClarifications_tenderIdsAndWholeIdMatching(self):
        self.clarifications("Q-101 | Scope & Requirements | Which sites? | RFP Annex B, requirement REQ-12 | Pending | - | 5.2 | - | Open")
        self.assertEqual("Passed", self.clarification_check()["result"])
        self.change("16", "Response for 16.1.", "Assumption for Q-1012: two sites.")
        self.clarifications("Q-101 | Scope & Requirements | Which sites? | Clause 3.2 | No reply. Assumption in 16.1. | - | 5.2, 16.1 | Round 1, 2026-11-20, inquiry 4 | Closed without answer")
        self.assertIn("cite Q-101", str(self.clarification_check()["evidence"]))
        self.clarifications("Q-101 | Scope & Requirements | Which sites? | Clause 3.2 | Riyadh | Q-102 | 5.2 | - | Superseded",
                            "Q-102 | Scope & Requirements | Which sites now? | Clause 3.2 | Riyadh and Jeddah | Reply 6 | 5.2 | Round 1, 2026-11-20, inquiry 4 | Applied")
        self.assertEqual("Passed", self.clarification_check()["result"])

    def test_validate_buyerClarifications_answersMarkersAndCopies_reportEachError(self):
        from export_clarifications import export
        base = "Q-101 | Scope & Requirements | Which sites? | {d} | {a} | {s} | 5.2 | {sent} | {st}"
        self.clarifications(base.format(d="Clause 3.2", a="Pending approval of the matrix, client hours apply", s="Reply 4, 2026-11-25",
                                        sent="Round 1, 2026-11-20, inquiry 4", st="Answered"))
        self.assertEqual("Passed", self.clarification_check()["result"])
        for row, message in ((base.format(d="See src-001", a="Pending", s="-", sent="-", st="Open"), "internal IDs"),
                             (base.format(d="Clause 3.2", a="Pending", s="-", sent="2026-12-18 x", st="Sent"), "round, the date")):
            with self.subTest(message=message):
                self.clarifications(row)
                self.assertIn(message, str(self.clarification_check()["evidence"]))
        self.change("5", "| Web channel only |", "| [NEEDS CLARIFICATION Q-101: Which branches?](../../open-items.md) |")
        self.clarifications(base.format(d="Clause 3.2", a="Pending", s="-", sent="-", st="Open"))
        self.assertIn("repeat the description", str(self.clarification_check()["evidence"]))
        self.change("5", "Which branches?", "Which sites?")
        out, _ = export(self.root, 1, "Clarification requests")
        self.assertEqual("Passed", self.clarification_check()["result"])
        out.write_text(out.read_text(encoding="utf-8") + "\nInternal note: our margin depends on this.\n", encoding="utf-8")
        self.assertIn("outside the title", str(self.clarification_check()["evidence"]))

    def test_validate_buyerClarifications_datesLinksAndArabic_reportEachError(self):
        from export_clarifications import export
        base = "Q-101 | Scope & Requirements | {q} | Clause 3.2 | {a} | {s} | 5.2, 16.1 | {sent} | {st}"
        for row, message in ((base.format(q="Which sites?", a="Riyadh", s="No addendum issued", sent="-", st="Superseded"), "later question"),
                             (base.format(q="Which sites?", a="Pending", s="-", sent="Round 1, 2026-13-45, inquiry 4", st="Sent"), "round, the date")):
            with self.subTest(message=message):
                self.clarifications(row)
                self.assertIn(message, str(self.clarification_check()["evidence"]))
        self.clarifications(base.format(q="Which sites?", a="Riyadh", s="Addendum 2, 2026-11-30", sent="-", st="Superseded"))
        self.assertEqual("Passed", self.clarification_check()["result"])
        question = "Does clause 5[b] cover sites?"
        self.change("5", "| Web channel only |", f"| [NEEDS CLARIFICATION Q-101: {question}](../../open-items.md) |")
        self.clarifications(base.format(q=question, a="Pending", s="-", sent="-", st="Open"))
        self.assertEqual("Passed", self.clarification_check()["result"])
        self.assertIsNone(self.clarification_check("Links to private registers in client text"))
        self.change("16", "Response for 16.1.", "See [the register](../../open-items.md).")
        self.assertEqual("Partial", self.clarification_check("Links to private registers in client text")["result"])
        self.assertEqual("Failed", self.clarification_check("Links to private registers in client text", release=True)["result"])
        self.change("16", "See [the register](../../open-items.md).", "Response for 16.1.")
        arabic = "هل يشمل البند 5[ب] المواقع؟"
        self.change("5", question, arabic)
        self.clarifications(base.format(q=arabic, a="Pending", s="-", sent="-", st="Open").replace("Clause 3.2", "البند 3.2"))
        out, _ = export(self.root, 1, "طلبات الاستيضاح", ("رقم الاستفسار", "فئة الاستفسار", "وصف الاستفسار", "تفاصيل الاستفسار"), True)
        self.assertIn("| Q-101 | النطاق والمتطلبات |", out.read_text(encoding="utf-8"))
        self.assertEqual("Passed", self.clarification_check()["result"])
        text = out.read_text(encoding="utf-8")
        for changed in (text.replace("# طلبات الاستيضاح", "# Requests SRC-001"), text + "\n| Internal | note | x | y |\n| --- | --- | --- | --- |\n"):
            with self.subTest(changed=changed[:30]):
                out.write_text(changed, encoding="utf-8")
                self.assertIn("one title and one buyer table", str(self.clarification_check()["evidence"]))

    def test_validate_buyerClarifications_loopsAmountsAndIds_reportEachError(self):
        from export_clarifications import export
        base = "| Q-{n} | Scope & Requirements | {q} | Clause 3.2 | {a} | {s} | 5.2 | - | {st} |"
        self.clarifications(base.format(n="101", q="Which sites?", a="Riyadh", s="Q-102", st="Superseded").strip("| ")
                            + " |\n" + base.format(n="102", q="Which regions?", a="Riyadh", s="Q-101", st="Superseded"))
        self.assertIn("not itself superseded", str(self.clarification_check()["evidence"]))
        self.clarifications("Q-101 | Scope & Requirements | Which sites? | Our price of SAR 1,200,000 excludes migration | Pending | - | 5.2 | - | Open")
        self.assertEqual("Not run", self.clarification_check("Buyer columns with amounts for manual review")["result"])
        with self.assertRaises(ValueError):
            export(self.root, 1, "Requests")
        self.assertTrue(export(self.root, 1, "Requests", amounts_checked=True)[0].is_file())
        (self.root / "open-items-round-1-BUYER.md").unlink()
        for row, message in (("Q-101 | Scope & Requirements | Which sites? | Clause 3.2 <!-- pad it --> | Pending | - | 5.2 | - | Open", "comment in the buyer columns"),
                             ("Q-101 | Scope & Requirements | Which sites? | Clause 3.2 | Riyadh | Reply 3 | 5.2 | - | Applied", "record Sent"),
                             ("Q-101 | Scope & Requirements | Which sites? | Clause 3.2 | Pending reply | - | 5.2 | Round 1, 2026-11-20, inquiry 4 | Sent", None)):
            with self.subTest(message=message):
                self.clarifications(row)
                check = self.clarification_check()
                self.assertIn(message, str(check["evidence"])) if message else self.assertEqual("Passed", check["result"])
        for rows in ("Q-5 | Scope & Requirements | Which sites? | Clause 3.2 | Pending | - | 5.2 | - | Open",
                     "Q-101 | Scope & Requirements | Which sites? | Clause 3.2 | Pending | - | 5.2 | - | Open |\n| Q-101 | Scope & Requirements | Which regions? | Clause 3.3 | Pending | - | 5.2 | - | Open"):
            with self.subTest(rows=rows[:20]):
                self.clarifications(rows)
                with self.assertRaises(ValueError):
                    export(self.root, 1, "Requests")

    def test_validate_buyerClarifications_unsentIdsAndArabicInternalHeader_reportEachError(self):
        from export_clarifications import export
        self.clarifications("Q-101 | Scope & Requirements | Which sites? | Clause 3.2 | Riyadh | Addendum 1, 2026-11-30 | 5.2 | - | Applied")
        self.assertEqual("Passed", self.clarification_check()["result"])
        self.change("16", "Response for 16.1.", "Sites as confirmed in Q-101.")
        self.assertEqual("Failed", self.clarification_check("Internal question IDs in client text", release=True)["result"])
        self.change("16", "Sites as confirmed in Q-101.", "See [the questions](../../open-items-round-1-BUYER.md).")
        self.assertIsNone(self.clarification_check("Links to private registers in client text"))
        self.change("16", "See [the questions](../../open-items-round-1-BUYER.md).", "Response for 16.1.")
        self.clarifications("Q-101 | Scope & Requirements | Which sites? | Clause 3.2 | Pending | - | 5.2 | Round 1, 2026-11-20, inquiry 4 | Open")
        with self.assertRaises(ValueError):
            export(self.root, 2, "Requests")
        self.clarifications("Q-101 | Scope & Requirements | Which sites? | Clause 3.2 | Pending | - | 5.2 | - | Open")
        self.change("5", "| Web channel only |", "| [NEEDS CLARIFICATION Q-101: Which sites?](../../open-items.md) |")
        self.assertIsNone(self.clarification_check("Internal question IDs in client text"))
        self.clarifications("Q-101 | Scope & Requirements | Which sites? | Clause 3.2, see [notes](internal/open-items.md) | Pending | - | 5.2 | - | Open")
        self.assertIn("link in the buyer columns", str(self.clarification_check()["evidence"]))
        self.clarifications("Q-101 | Scope & Requirements | Which sites? | Clause 3.2 | Pending | - | 5.2 | - | Open")
        (self.internal / "open-items.md").write_text("| رقم البند | الوصف |\n| --- | --- |\n| Q-101 | x |\n", encoding="utf-8")
        self.assertIn("also defined in internal", str(self.clarification_check()["evidence"]))
        (self.internal / "open-items.md").write_text("| Item ID | Note |\n| --- | --- |\n| Q-201 | x |\n| Q-201 | y |\n", encoding="utf-8")
        self.assertIn("Q-201: defined twice in internal", str(self.clarification_check()["evidence"]))
        with self.assertRaises(ValueError):
            export(self.root, 1, "Requests", arabic=True)

    def test_validate_buyerClarifications_strayRowsScaleAmountsAndCase_reportEachError(self):
        from export_clarifications import export
        row = "Q-10{n} | operations and support (sla) | Which hours{n}? | Clause 3.{n} | Pending | - | 5.2 | - | Open"
        header = CLARIFICATIONS_TEMPLATE.read_text(encoding="utf-8")
        (self.root / "open-items.md").write_text(header + f"| {row.format(n=1)} |\n\n| {row.format(n=2)} |\n", encoding="utf-8")
        self.assertIn("Q-102: row outside the register table", str(self.clarification_check()["evidence"]))
        with self.assertRaises(ValueError):
            export(self.root, 1, "Requests")
        self.clarifications(row.format(n=1))
        out, _ = export(self.root, 1, "Requests")
        self.assertIn("| Operations & Support (SLA) |", out.read_text(encoding="utf-8"))
        out.unlink()
        self.clarifications("Q-101 | Commercial & Contractual | Is the cap USD 300k or 1.2 million SAR? | Clause 9 | Pending | - | 5.2 | - | Open")
        self.assertEqual("Not run", self.clarification_check("Buyer columns with amounts for manual review")["result"])
        self.clarifications()
        (self.internal / "open-items.md").write_text("| Item ID | Note |\n| --- | --- |\n| Q-201 | x |\n", encoding="utf-8")
        self.change("16", "Response for 16.1.", "As settled in q\u2011201.")
        self.assertEqual("Failed", self.clarification_check("Internal question IDs in client text", release=True)["result"])
        self.change("16", "As settled in q\u2011201.", "Response for 16.1.")
        (self.root / f"{self.manifest['slug']}-proposal-master.md").write_text("Ask the buyer through [open items](open-items.md).\n", encoding="utf-8")
        (self.root / "open-items.md").unlink()
        self.assertIn("is missing but the master links it", str(self.clarification_check()["evidence"]))

    def test_exportClarifications_badStatusAndRoundCopy_reportEachError(self):
        from export_clarifications import export
        row = "Q-10{n} | Scope & Requirements | Which sites {n}? | Clause 3.{n} | Pending | - | 5.2 | - | {st}"
        self.clarifications(row.format(n=1, st="Open"), row.format(n=2, st="Draft"))
        with self.assertRaises(ValueError):
            export(self.root, 1, "Requests")
        self.clarifications(row.format(n=1, st="Open"))
        export(self.root, 1, "Requests")
        sent = row.replace("| - | {st}", "| Round 1, 2026-11-20, inquiry 4 | Sent")
        self.clarifications(sent.format(n=1), sent.format(n=2))
        self.assertIn("Q-102: Sent names round 1", str(self.clarification_check()["evidence"]))
        self.clarifications(sent.format(n=1), sent.format(n=2).replace("Round 1, 2026-11-20", "الجولة 1، 2026-11-20"))
        self.assertIn("Q-102: Sent names round 1", str(self.clarification_check()["evidence"]))
        self.clarifications(sent.format(n=1).replace("Clause 3.1", "Clause 3.1, see Q\u2011005 in internal/open-items.md"))
        self.assertIn("internal IDs or file names in the buyer columns", str(self.clarification_check()["evidence"]))
        self.clarifications(sent.format(n=1), "Q-102 | Scope & Requirements | Which sites 2? | Clause 3.2 | Riyadh | Published answer 3, 2026-11-22 | 5.2 | - | Answered")
        self.assertEqual("Passed", self.clarification_check()["result"])

    def test_validate_buyerClarifications_changedHeaderTableFails(self):
        header = CLARIFICATIONS_TEMPLATE.read_text(encoding="utf-8")
        table = header.split("\n", 4)[-1].replace("Clarification category", "Category", 1)
        (self.root / "open-items.md").write_text(header + "\n" + table + "| Q-131 | Hardware | x | y | Pending | - | 5.2 | - | Whatever |\n",
                                                encoding="utf-8")
        self.assertIn("Use exactly", str(self.clarification_check()["evidence"]))

    def test_validate_buyerClarifications_noneIsAnAnswerWithSource(self):
        row = "Q-101 | Scope & Requirements | Any extra sites? | Clause 3.2 | {a} | {s} | 5.2 | Round 1, 2026-11-20, inquiry 4 | Answered"
        self.clarifications(row.format(a="None", s="Portal reply 4, 2026-11-25"))
        self.assertEqual("Passed", self.clarification_check()["result"])
        self.clarifications(row.format(a="None", s="-"))
        self.assertEqual("Failed", self.clarification_check()["result"])

    def test_validate_buyerClarifications_masterMustLink(self):
        self.master()
        self.clarifications()
        self.check("Proposal master coverage", "Partial", release=False)
        master = self.master()
        master.write_text(master.read_text(encoding="utf-8") + "[Open items](open-items.md)\n", encoding="utf-8")
        self.check("Proposal master coverage")

    def master(self):
        self.manifest["proposal_master_required"] = True
        master = self.root / f"{self.manifest['slug']}-proposal-master.md"
        (self.root / "README.md").write_text(f"[Proposal master]({master.name})\n", encoding="utf-8")
        (self.internal / "manifest.json").write_text("{}", encoding="utf-8")
        links = ["# Proposal master index", "[Manifest](internal/manifest.json)"]
        links += [f"[Section {row['section']}]({row['file']})" for audience in ("technical", "financial")
                  for row in self.manifest[audience] if row["include"] and row["section"].isdigit()]
        master.write_text("\n".join(links) + "\n", encoding="utf-8")
        return master

    def test_validate_masterMissingOrEmpty_partialUntilRelease(self):
        master = self.master()
        self.check("Proposal master coverage")
        master.unlink()
        self.check("Proposal master coverage", "Partial", release=False)
        self.check("Proposal master coverage", "Failed")
        master.write_text("  \n", encoding="utf-8")
        self.check("Proposal master coverage", "Partial", release=False)
        self.check("Proposal master coverage", "Failed")
        self.master()
        (self.root / "README.md").write_text(master.name, encoding="utf-8")
        self.check("Proposal master coverage", "Partial", release=False)
        self.check("Proposal master coverage", "Failed")

    def test_validate_masterSourceRegister_linksRequiredRecord(self):
        master = self.master()
        self.manifest["source_register_required"] = True
        digest = self.manifest["sources"][0]["sha256"]
        (self.internal / "source-register.md").write_text(
            "| ID | File | Issuer | Version | Language | Authority | Read | Use | SHA-256 |\n"
            "| --- | --- | --- | --- | --- | --- | --- | --- | --- |\n"
            f"| SRC-001 | tender.txt | Agency | 1 | English | Governing | Read line 1 | Scope | {digest} |\n",
            encoding="utf-8")
        self.check("Proposal master coverage", "Partial", release=False)
        self.check("Proposal master coverage", "Failed")
        with master.open("a", encoding="utf-8") as stream:
            stream.write("[Sources](internal/source-register.md)\n")
        self.check("Proposal master coverage")

    def test_validate_generatedMasterStaleStatus_partialUntilRelease(self):
        master = self.master()
        self.manifest.update(tender_ref="123", mode="chunks", generation="parts", status="Draft",
                             updated_utc="2026-12-14T00:00:00Z", brd_handoff=False)
        (self.internal / "source-register.md").write_text(
            "| ID | File | Issuer | Version | Language | Authority | Read | Use | SHA-256 |\n"
            "| --- | --- | --- | --- | --- | --- | --- | --- | --- |\n"
            f"| SRC-001 | tender.txt | Agency | 1 | English | Governing | Read p1 | Scope | {self.manifest['sources'][0]['sha256']} |\n",
            encoding="utf-8")
        (self.root / "open-items.md").write_text(CLARIFICATIONS_TEMPLATE.read_text(encoding="utf-8"), encoding="utf-8")
        (self.root / "22-todo.md").write_text(CLOSED_TODO, encoding="utf-8")
        text = render_master(parse_template(), self.manifest)
        master.write_text(text, encoding="utf-8")
        self.check("Proposal master coverage")
        row = next(line for line in text.splitlines() if "financial/chunks/01-" in line)
        master.write_text(text.replace(row, row.replace("Reviewed", "Pending")), encoding="utf-8")
        self.check("Proposal master coverage", "Partial", release=False)
        self.check("Proposal master coverage", "Failed")

    def test_validate_masterLinks_requireVisibleRelativeLinksForBothAudiences(self):
        master = self.master()
        text = master.read_text(encoding="utf-8")
        for target in ("internal/manifest.json", self.manifest["technical"][0]["file"], self.manifest["financial"][0]["file"]):
            link = next(line for line in text.splitlines() if target in line)
            for replacement in (target, f"<!-- {link} -->", f"`{link}`", f"[Absolute]({(self.root / target).as_uri()})"):
                with self.subTest(target=target, replacement=replacement):
                    master.write_text(text.replace(link, replacement), encoding="utf-8")
                    self.check("Proposal master coverage", "Partial", release=False)
                    self.check("Proposal master coverage", "Failed")

    def test_validate_masterPendingExcludedAndLetteredSections_checksActiveBaseSections(self):
        self.manifest["technical"][7].update(include=False, exclusion_reason="No analytics required")
        self.manifest["technical"][8]["status"] = "Pending"
        self.manifest["technical"].append(dict(order=22, section="21A", include=True, status="Pending",
                                               file="technical/chunks/21a-annex.md"))
        master = self.master()
        self.check("Proposal master coverage", release=False)
        target = self.manifest["technical"][8]["file"]
        master.write_text(master.read_text(encoding="utf-8").replace(target, "technical/chunks/missing.md"),
                          encoding="utf-8")
        self.check("Proposal master coverage", "Partial", release=False)

    def test_validate_masterHandoffLink_requiredOnlyWhenRequested(self):
        master = self.master()
        (self.internal / "brd-handoff.md").write_text(self.completed_handoff(), encoding="utf-8")
        self.manifest["brd_handoff"] = True
        self.check("Proposal master coverage", "Partial", release=False)
        self.check("Proposal master coverage", "Failed")
        with master.open("a", encoding="utf-8") as stream:
            stream.write("[BRD](internal/brd-handoff.md)\n")
        self.check("Proposal master coverage")
        self.manifest["brd_handoff"] = False
        self.check("Proposal master coverage", "Failed")

    def test_validate_masterInClientLinksAndSubmissionLabels_rejected(self):
        self.master()
        self.change("3", "Response for 3.2.", "[Private](../../portal-proposal-master.md)")
        self.check("Included chunk headings, content and applicability", "Failed", release=False)
        self.change("3", "[Private](../../portal-proposal-master.md)", "Response for 3.2.")
        groups = [dict(section=row["section"], heading="Part " + row["section"]) for row in self.manifest["technical"]]
        plan = dict(title="Portal", sections=groups)
        self.manifest["submission_order"] = dict(technical=plan)
        for value in ("proposal-master.md", "portal-proposal-master%2Emd", "Proposal master index"):
            with self.subTest(value=value):
                plan["title"] = value
                self.check("Internal documents in output headings", "Failed", release=False)

    def test_validate_masterInEvidence_rejectsNameLinkAndRenamedCopy(self):
        master = self.master()
        folder = self.root / "financial" / "attachments"
        folder.mkdir()
        for name, data in (("proposal-master.md", b"Record"), (master.name, b"Record"),
                           ("proof.md", b"[Private](../../portal-proposal-master.md)"), ("copy.pdf", master.read_bytes())):
            with self.subTest(name=name):
                path = folder / name
                path.write_bytes(data)
                self.manifest["attachments"] = [dict(id="EV-001", audience="financial", verified=True,
                    file=path.relative_to(self.root).as_posix(), sha256=hashlib.sha256(data).hexdigest())]
                self.check("Audience attachment locations", "Failed")

    def test_validate_privateRecordAsEvidence_rejectsRenamedCopies(self):
        self.master()
        folder = self.root / "financial" / "attachments"
        folder.mkdir()
        (self.internal / "decision-log.md").write_text("Internal review notes", encoding="utf-8")
        self.clarifications("Q-101 | Scope & Requirements | Which sites? | Clause 3.2 | Pending | - | 5.2 | - | Open")
        for source in (self.root / "README.md", self.internal / "manifest.json", self.internal / "decision-log.md",
                       self.internal / "requirement-register.md", self.root / "open-items.md"):
            with self.subTest(source=source.name):
                data = source.read_bytes()
                (folder / "proof.pdf").write_bytes(data)
                self.manifest["attachments"] = [dict(id="EV-001", audience="financial", verified=True,
                    file="financial/attachments/proof.pdf", sha256=hashlib.sha256(data).hexdigest())]
                self.check("Audience attachment locations", "Failed")

    def test_release_undeclaredAttachmentInClientProse_fails(self):
        self.change("18", "Response for 18.3.", "The required qualification file EV-999 is attached.")
        self.check("Requirement coverage", "Failed")

    def test_validate_olderSkillVersion_pointsToMigration(self):
        for version in ("0.3", "0.4"):
            with self.subTest(version=version):
                self.manifest["skill_version"] = version
                report = Report(False)
                validate(self.root, self.manifest, report)
                self.assertTrue(report.failed)
                self.assertIn("Upgrade an existing proposal", str(report.checks))

    def test_merge_submissionOmitsProblemStatement_fails(self):
        groups = [dict(section=r["section"], heading="Part " + r["section"]) for r in self.manifest["technical"]]
        self.manifest["submission_order"] = dict(technical=dict(
            title="Tender response", sections=groups, omit={"4.2": "Not in buyer template"}))
        with self.assertRaisesRegex(ValueError, "business problem"):
            merge(self.root, self.manifest, "technical", submission=True)

    def test_validate_deliveryBoundaries_rejectsMissingOrVagueAnswers(self):
        cases = {
            "NoExclusions": ("5", SCOPE, SCOPE.split("**Out of scope**")[0], "5.2"),
            "ExclusionWithoutBoundary": ("5", "| Owned by another supplier |", "|  |", "5.2"),
            "NoInclusions": ("5", SCOPE, "**Out of scope**" + SCOPE.split("**Out of scope**")[1], "5.2"),
            "ScopeNotApplicable": ("5", SCOPE, "Not applicable: covered in the contract.", "5.2"),
            "NoMatrix": ("10", RESPONSIBILITIES, "A steering committee meets monthly.", "10.4"),
            "MatrixWithoutClientDuty": ("10", "| Approve within the review period |", "|  |", "10.4"),
            "NoStartDefinition": ("11", T_ZERO, "The engagement runs for twelve months from the start.", "11.1"),
            "StartNamedButUndefined": ("11", T_ZERO, "Dates count from T0.", "11.1"),
            "NoL3": ("14", "| L3 support |", "| Other support |", "L3"),
            "VagueL3": ("14", "| L3 support | Optional |", "| L3 support | To be discussed |", "L3"),
            "NegatedL3": ("14", "| L3 support | Optional |", "| L3 support | Not in scope yet |", "L3"),
            "OptionalWithoutPeriod": ("14", "| 12 months after warranty, business hours |", "|  |", "L3"),
            "StartUsedButUndefined": ("11", T_ZERO, "We complete release two at T0 plus eight weeks after the design approval.", "11.1"),
            "StartWithoutEvent": ("11", T_ZERO, "T0 is the reference point that we use for every date in this plan.", "11.1"),
            "OfferedWithoutOwner": ("14", "| Optional | Provider support lead |", "| Optional | None |", "L3"),
            "NoExclusionNamed": ("5", "| Case system changes | Owned by another supplier | Client IT |", "| None | None | None |", "5.2"),
            "NoCategory": ("10", "| Design | Requirements |", "|  | Requirements |", "give the category of 'Requirements'"),
            "SplitCategory": ("10", "| Design | Requirements | Clarify and document | Approve within the review period | None |\n",
                              "| Design | Requirements | Clarify | Approve | None |\n| Support | L3 support | Fix | None | None |\n"
                              "| Design | Architecture | Design | Approve | None |\n", "keep the rows of one category together"),
            "DutyForNobody": ("10", "| Clarify and document | Approve within the review period |", "| None | None |", "10.4"),
            "DependencyWithoutOwner": ("16", "| Test environment access | Client IT |", "| Test environment access | None |", "16.2"),
            "DependencyVagueEffect": ("16", "| The milestone moves day for day |", "| Possible delay |", "16.2"),
            "DependencyReplanOnly": ("16", "| The milestone moves day for day |", "| T0 stays and the milestone is re-planned |", "16.2"),
            "DependencyUnexplainedNone": ("16", "| Integration milestone | The milestone moves day for day |", "| None | None |", "16.2"),
            "SupportNotApplicable": ("14", SUPPORT, "Not applicable: support is not requested.", "14.1"),
            "NoDependencies": ("16", DEPENDENCIES, "The client supports delivery.", "16.2"),
            "DependencyWithoutEffect": ("16", "| The milestone moves day for day |", "|  |", "16.2"),
            "DependencyUnknownEffect": ("16", "| The milestone moves day for day |", "| TBD |", "16.2"),
        }
        for name, (section, old, new, expected) in cases.items():
            path = self.paths["technical", section]
            original = path.read_text(encoding="utf-8")
            with self.subTest(case=name):
                try:
                    self.change(section, old, new)
                    report = Report(False)
                    validate(self.root, self.manifest, report)
                finally:
                    path.write_text(original, encoding="utf-8")
                found = {c["check"]: c for c in report.checks}["Delivery boundaries and dependencies"]
                self.assertEqual("Failed", found["result"], report.checks)
                self.assertIn(expected, str(found["evidence"]))
        self.check("Delivery boundaries and dependencies")

    def test_validate_deliveryBoundaries_acceptsNamedPartiesAndCombinedRows(self):
        self.change("10", "| Category | Activity | Example Co | Client | Third party |", "| Category | Activity | Supplier | Buyer | Others |")
        rows = SUPPORT.splitlines(keepends=True)
        self.change("14", rows[2] + rows[3], "| L1 and L2 support | Out of scope | Client service desk | From launch |\n")
        self.check("Delivery boundaries and dependencies")

    def test_validate_draftFromOlderTemplate_acceptsFormerHeadingsAndMatrix(self):
        self.change("1", "Service Provider and Contact Information", "Bidder and Contact Information")
        self.change("10", "Governance and Responsibility Matrix", "Governance and Decision Rights")
        self.change("10", RESPONSIBILITIES, "| Activity | Bidder | Client | Third party |\n| --- | --- | --- | --- |\n"
                    "| Requirements | Clarify and document | Approve within the review period | None |\n")
        self.manifest["skill_version"] = "0.6"
        self.check("Included chunk headings, content and applicability")
        self.check("Delivery boundaries and dependencies")
        for version in ("0.7", "0.8"):
            with self.subTest(version=version):
                self.manifest["skill_version"] = version
                report = Report(True)
                validate(self.root, self.manifest, report)
                self.assertEqual("Failed", {c["check"]: c["result"] for c in report.checks}["Included chunk headings, content and applicability"])

    def test_validate_serviceProviderPlaceholder_isOpenInDraftAndBlocksRelease(self):
        self.change("10", "| Example Co |", "| {service-provider} |")
        for release, expected in ((False, "Partial"), (True, "Failed")):
            with self.subTest(release=release):
                report = Report(release)
                validate(self.root, self.manifest, report)
                found = {c["check"]: c for c in report.checks}["Placeholders in client text"]
                self.assertEqual(expected, found["result"])
                self.assertIn("set_service_provider.py", str(found["evidence"]))
                boundaries = {c["check"]: c for c in report.checks}["Delivery boundaries and dependencies"]
                self.assertEqual("Passed", boundaries["result"], boundaries)

    def test_validate_deliveryBoundaries_acceptsArabicTables(self):
        self.change("5", SCOPE, (
            "| المجال | المشمول | الحدود |\n| --- | --- | --- |\n| البوابة | عرض حالة الطلب | قناة الويب |\n\n"
            "| البند المستبعد | السبب أو الحد | الجهة المسؤولة |\n| --- | --- | --- |\n| نظام الحالات | لدى مورد آخر | تقنية العميل |\n"))
        self.change("10", RESPONSIBILITIES, (
            "| النشاط | مقدم العرض | العميل |\n| --- | --- | --- |\n| المتطلبات | التوضيح والتوثيق | الاعتماد |\n"))
        self.change("11", T_ZERO, "يمثل T0 تاريخ الانطلاق المتفق عليه بين الطرفين بعد توقيع العقد.")
        self.change("14", SUPPORT, (
            "| الخدمة | الحالة | المسؤول | الفترة والتغطية |\n| --- | --- | --- | --- |\n"
            "| دعم المستوى الأول | خارج النطاق | مكتب خدمة العميل | بعد الإطلاق |\n"
            "| دعم المستوى الثاني | خارج النطاق | تقنية العميل | بعد الإطلاق |\n"
            "| دعم المستوى الثالث | اختياري | مقدم العرض | سنة بعد الضمان |\n"
            "| التشغيل | خارج النطاق | العميل | بعد الإطلاق |\n"
            "| الصيانة الوقائية | خارج النطاق | العميل | بعد الإطلاق |\n"
            "| الصيانة التصحيحية | ضمن النطاق | مقدم العرض | خلال الضمان |\n"
            "| التحسينات | خارج النطاق | العميل | عبر إدارة التغيير |\n"
            "| الضمان | ضمن النطاق | مقدم العرض | شهر بعد الإصدار الأخير |\n"))
        self.change("16", DEPENDENCIES, (
            "| الاعتمادية | المسؤول | مطلوب قبل | يؤثر على | الأثر عند التأخر |\n| --- | --- | --- | --- | --- |\n"
            "| بيئة الاختبار | تقنية العميل | أسبوعان بعد الانطلاق | مرحلة التكامل | تتأخر المرحلة يوما بيوم |\n"))
        self.check("Delivery boundaries and dependencies")

    def test_validate_deliveryBoundaries_acceptsStatedEffectsAndDefinitions(self):
        for effect in ("D2 moves by two weeks", "T0 and all later dates move day-for-day", "Release 1 slips 10 working days",
                       "No change, because the team tests with simulated data first"):
            with self.subTest(effect=effect):
                path = self.paths["technical", "16"]
                original = path.read_text(encoding="utf-8")
                self.change("16", "| The milestone moves day for day |", f"| {effect} |")
                self.check("Delivery boundaries and dependencies")
                path.write_text(original, encoding="utf-8")
        for text in ("We define T0 as the agreed start date, once the client has signed the contract.",
                     "The agreed kickoff date (T0) follows contract signature and access approval.",
                     "T0 means the date of the first work order issued by the client."):
            with self.subTest(text=text):
                path = self.paths["technical", "11"]
                original = path.read_text(encoding="utf-8")
                self.change("11", T_ZERO, text)
                self.check("Delivery boundaries and dependencies")
                path.write_text(original, encoding="utf-8")

    def test_validate_deliveryBoundariesOpenQuestion_isPendingInDraftAndFailsRelease(self):
        marker = "[NEEDS CLARIFICATION Q-004: question](../../internal/open-items.md)"
        (self.internal / "open-items.md").write_text(
            "| ID | Question | Owner |\n| --- | --- | --- |\n| Q-004 | Which position applies? | Bid owner |\n", encoding="utf-8")
        cases = {
            "L3": ("14", "| Optional | Provider support lead | 12 months after warranty, business hours |", f"| {marker} |  |  |", "14.1"),
            "Exclusion": ("5", "| Owned by another supplier | Client IT |", f"| {marker} |  |", "5.2"),
            "Duty": ("10", "| Approve within the review period |", f"| {marker} |", "10.4"),
            "Start": ("11", T_ZERO, f"The tender does not settle the start event. {marker}", "11.1"),
            "Dependency": ("16", "| T0 + 2 weeks | Integration milestone |", f"| {marker} |  |", "16.2"),
        }
        for name, (section, old, new, expected) in cases.items():
            path = self.paths["technical", section]
            original = path.read_text(encoding="utf-8")
            with self.subTest(case=name):
                try:
                    self.change(section, old, new)
                    self.check("Delivery boundaries and dependencies", release=False)
                    self.check("Delivery boundaries awaiting decisions", "Partial", release=False)
                    self.check("Delivery boundaries awaiting decisions", "Failed")
                    report = Report(False)
                    validate(self.root, self.manifest, report)
                    found = {c["check"]: c for c in report.checks}["Delivery boundaries awaiting decisions"]
                    self.assertIn(expected, str(found["evidence"]))
                finally:
                    path.write_text(original, encoding="utf-8")

    def test_validate_deliveryBoundariesOpenQuestion_doesNotHideOtherGaps(self):
        marker = "[NEEDS CLARIFICATION Q-004: question](../../internal/open-items.md)"
        (self.internal / "open-items.md").write_text(
            "| ID | Question | Owner |\n| --- | --- | --- |\n| Q-004 | Which position applies? | Bid owner |\n", encoding="utf-8")
        self.change("14", "| Optional | Provider support lead | 12 months after warranty, business hours |", f"| {marker} |  |  |")
        self.change("14", "| In scope | Provider support lead | One month after final release |", "| In scope |  |  |")
        self.check("Delivery boundaries and dependencies", "Failed", release=False)

    def test_validate_deliveryBoundariesPending_isPartialNotFailed(self):
        next(e for e in self.manifest["technical"] if e["section"] == "14")["status"] = "Pending"
        self.check("Delivery boundaries awaiting sections", "Partial", release=False)

    def test_validate_financialOnly_skipsDeliveryBoundaries(self):
        self.manifest.pop("technical")
        self.manifest["proposal_type"] = "financial"
        self.home("financial:19.3")
        report = Report(False)
        validate(self.root, self.manifest, report)
        self.assertNotIn("Delivery boundaries and dependencies", [c["check"] for c in report.checks])

    def listed(self, name):
        report = Report(False)
        validate(self.root, self.manifest, report)
        found = {c["check"]: c for c in report.checks}[name]
        self.assertFalse(report.failed, report.checks)
        return found["result"], str(found["evidence"])

    def test_validate_authorNoteInClientText_listsItForReview(self):
        name = "Author notes for manual review"
        self.assertEqual("Passed", self.listed(name)[0])
        for note in ("The sources do not rate the likelihood.",
                     "The strongest cases show managed support. Each case needs the client's permission and a verified result.",
                     "The bid team should confirm the final wording.",
                     "لم تحدد المصادر مدة الضمان."):
            path = self.paths["technical", "17"]
            original = path.read_text(encoding="utf-8")
            with self.subTest(note=note):
                self.change("17", "Response for 17.2.", note)
                result, evidence = self.listed(name)
                path.write_text(original, encoding="utf-8")
                self.assertEqual("Not run", result)
                self.assertIn("17.2", evidence)

    def test_validate_explicitAuthorNote_partialThenFailsRelease(self):
        name = "Author notes in client text"
        self.assertIsNone(self.clarification_check(name))
        for note in ("Note to self: check the price with finance.", "Internal note: shorten this.",
                     "Reminder: add the diagram.", "TODO add the hosting region.", "FIXME: wrong date."):
            with self.subTest(note=note):
                self.change("17", "Response for 17.2.", note)
                self.check(name, "Partial", release=False)
                self.check(name, "Failed")
                self.assertIn("17.2", str(self.clarification_check(name)["evidence"]))
                self.assertNotIn("17.2", str(self.clarification_check("Author notes for manual review")["evidence"]))
                self.change("17", note, "Response for 17.2.")
        self.change("17", "Response for 17.2.", "The bid team should confirm the final wording.")
        self.assertIsNone(self.clarification_check(name))
        self.check("Author notes for manual review", "Not run")

    def test_validate_mandatoryHomeNotApplicable_failsDraftAndRelease(self):
        name = "Responses to mandatory requirements"
        self.check(name)
        for section, old in (("18", "Response for 18.1."), ("6", "Response for 6.1.")):
            with self.subTest(section=section):
                self.change(section, old, "Not applicable: the tender asks for no matrix.")
                self.check(name, "Failed", release=False)
                self.check(name, "Failed")
                evidence = str(self.clarification_check(name)["evidence"])
                self.assertIn(f"{section}.1 is marked Not applicable, but internal/requirement-register.md holds 1 mandatory "
                              "requirement(s) (REQ-001).", evidence)
                self.change(section, "Not applicable: the tender asks for no matrix.", old)
        self.obligation("Response time", kind="Optional")
        self.change("18", "Response for 18.1.", "Not applicable: the tender asks for no matrix.")
        self.assertIsNone(self.clarification_check(name))

    def test_validate_notApplicableWithLaterDraftReason_rejected(self):
        name = "Included chunk headings, content and applicability"
        for reason in ("covered in the full proposal", "the full proposal answers this", "added in the next draft",
                       "a later draft covers it", "we will add it", "details will follow", "to follow"):
            with self.subTest(reason=reason):
                self.change("8", "Response for 8.2.", f"Not applicable: {reason}.")
                self.check(name, "Failed", release=False)
                self.change("8", f"Not applicable: {reason}.", "Response for 8.2.")

    def test_validate_internalRecordNamesAsWords_partialThenFailsRelease(self):
        name = "Internal record names and IDs in client text"
        old = "Request tracking addresses PRB-001 and OBJ-001."
        for ref in ("the decision log", "our review checklist", "the evidence register", "the requirements register"):
            with self.subTest(ref=ref):
                new = f"{old} See {ref}."
                self.change("6", old, new)
                self.check(name, "Partial", release=False)
                self.check(name, "Failed")
                self.change("6", new, old)

    def test_conflictingDurations_daysAgainstWeeks_comparedInDays(self):
        from editorial import conflicting_durations
        texts = {("technical", "3.2"): "The pilot runs for 12 weeks.", ("technical", "11.1"): "The pilot runs for 90 days."}
        self.assertEqual(1, len(conflicting_durations(texts)))
        self.assertIn("pilot: 12 weeks in 3.2; 90 days in 11.1.", conflicting_durations(texts)[0])
        texts[("technical", "11.1")] = "The pilot runs for 84 days."
        self.assertEqual([], conflicting_durations(texts))
        texts[("technical", "11.1")] = "The pilot runs for 3 months."
        self.assertEqual([], conflicting_durations(texts))
        texts[("technical", "11.1")] = "The pilot runs for 4 months."
        self.assertEqual(1, len(conflicting_durations(texts)))

    def test_cli_missingFolderOrDashedPath_argparseErrorExits2(self):
        import os
        import subprocess
        missing = self.root / "bid \u2013 draft"
        env = {k: v for k, v in os.environ.items() if k not in ("PYTHONUTF8", "PYTHONIOENCODING")}
        env["PYTHONIOENCODING"] = "cp1252"
        script = Path(__file__).resolve().parents[1] / "scripts" / "validate_proposal.py"
        result = subprocess.run([sys.executable, "-B", str(script), str(missing)], capture_output=True, env=env)
        self.assertEqual(2, result.returncode)
        stderr = result.stderr.decode("utf-8")
        self.assertIn("usage: validate_proposal.py", stderr)
        self.assertIn(f"validate_proposal.py: error: Proposal folder not found: {missing}.", stderr)
        self.assertNotIn("Traceback", stderr)

    def test_validate_noteToAuthor_listedForReview(self):
        name = "Author notes for manual review"
        for note in ("Note to author: confirm this with the bid owner before sending.", "Notes for the bid team: check the dates.",
                     "Editor's note: shorten."):
            with self.subTest(note=note):
                self.change("17", "Response for 17.2.", note)
                result, evidence = self.listed(name)
                self.assertEqual("Not run", result)
                self.assertIn("17.2", evidence)
                self.change("17", note, "Response for 17.2.")
        self.change("17", "Response for 17.2.", "Agents add internal notes to each ticket and send a note to the client.")
        self.assertEqual("Passed", self.listed(name)[0])

    def test_validate_reminderOrInternalNote_listedAsAuthorNote(self):
        name = "Author notes for manual review"
        for note in ("Check with the pricing team before sending.", "Please confirm with the bid owner before release."):
            with self.subTest(note=note):
                self.change("17", "Response for 17.2.", note)
                result, evidence = self.listed(name)
                self.assertEqual("Not run", result)
                self.assertIn("17.2", evidence)
                self.change("17", note, "Response for 17.2.")
        self.change("17", "Response for 17.2.", "The team sends a reminder to approvers and keeps internal notes on each ticket.")
        self.assertEqual("Passed", self.listed(name)[0])

    def test_validate_openAnswerInClientText_listedForReview(self):
        name = "Open answers for manual review"
        self.assertEqual("Passed", self.listed(name)[0])
        for note in ("The go-live date is pending the client's reply.", "Hosting stays open until the buyer confirms the region.",
                     "The number of sites is to be confirmed."):
            with self.subTest(note=note):
                self.change("10", "Response for 10.2.", note)
                result, evidence = self.listed(name)
                self.assertEqual("Not run", result)
                self.assertIn("10.2", evidence)
                self.change("10", note, "Response for 10.2.")
        self.change("10", "Response for 10.2.", "Each deliverable waits for the client's written approval before the next phase.")
        self.assertEqual("Passed", self.listed(name)[0])

    def test_validate_internalRecordWordsAndLowercaseIds_reported(self):
        from validate_proposal import internal_records
        self.assertEqual(["source register", "d-004", "Chk-012"],
                         internal_records("Traced in the source register, see d-004 and [Chk-012]."))
        self.assertEqual(["BRD handoff"], internal_records("Listed in the BRD handoff."))
        self.assertEqual([], internal_records("The D-Day plan, a 3D-001 model, the risk register and the Submission Evidence Register."))
        self.assertEqual(["decision log", "review checklist"], internal_records("Kept in the decision log and the review checklist."))

    def test_validate_decisionLogWithOtherColumns_listedForReview(self):
        name = "Internal record columns for manual review"
        self.assertEqual("Passed", self.listed(name)[0])
        (self.internal / "decision-log.md").write_text(
            "# Decision log\n\n| Decision | Question | Selected answer | Status |\n| --- | --- | --- | --- |\n| D-001 | Hosting? | Cloud | Applied |\n",
            encoding="utf-8")
        result, evidence = self.listed(name)
        self.assertEqual("Not run", result)
        self.assertIn("internal/decision-log.md: no column question id", evidence)
        self.assertIn("decided at utc", evidence)

    def test_validate_ordinaryClientWording_isNotListedAsAuthorNote(self):
        self.change("17", "Response for 17.2.", (
            "The service owner should confirm each restored file. Data sources are refreshed daily. "
            "Each change needs the client's written approval."))
        self.assertEqual("Passed", self.listed("Author notes for manual review")[0])

    def test_validate_schedulePrerequisiteMissingFromDependencies_listsItForReview(self):
        name = "Schedule prerequisites for manual review"
        self.change("11", "Response for 11.2.", (
            "| Phase | Indicative length | Critical dependency |\n| --- | --- | --- |\n"
            "| Discovery | 4 weeks | Test environment access, signed data agreement |\n"))
        self.change("11", "Response for 11.3.", (
            "| Milestone | Timing | Prerequisite | Approval |\n| --- | --- | --- | --- |\n"
            "| M1 | Week 4 | M0 and DEL-001 | Sponsor |\n| M2 | Week 8 | Named project manager; labeled incidents | Sponsor |\n"))
        result, evidence = self.listed(name)
        self.assertEqual("Not run", result)
        self.assertIn("11.2: signed data agreement", evidence)
        self.assertIn("11.3: labeled incidents", evidence)
        for covered in ("environment", "M0", "DEL-001", "project manager"):
            self.assertNotIn(covered, evidence)

    def test_validate_arabicPrerequisiteMissingFromDependencies_listsItForReview(self):
        self.change("11", "Response for 11.3.", (
            "| المرحلة | المتطلبات المسبقة | الاعتماد |\n| --- | --- | --- |\n| التصميم | توقيع اتفاقية البيانات | العميل |\n"))
        self.assertIn("توقيع اتفاقية البيانات", self.listed("Schedule prerequisites for manual review")[1])

    def test_validate_prerequisiteSharingOneWordWithDependency_isStillListed(self):
        self.change("11", "Response for 11.2.", (
            "| Phase | Critical dependency |\n| --- | --- |\n| Discovery | Records access |\n"))
        self.assertIn("11.2: Records access", self.listed("Schedule prerequisites for manual review")[1])

    def test_validate_prerequisitesAllInDependencies_passes(self):
        self.change("11", "Response for 11.2.", (
            "| Phase | Critical dependency |\n| --- | --- |\n| Discovery | Test environment access |\n| Closure | None |\n"))
        self.assertEqual("Passed", self.listed("Schedule prerequisites for manual review")[0])

    def test_validate_sentenceRepeatedAcrossSubsections_listsBothLocations(self):
        name = "Repeated content for manual review"
        self.assertEqual("Passed", self.listed(name)[0])
        sentence = "The exception desk answers every unfinished case within one working hour and records the cause for the weekly review."
        self.change("10", "Response for 10.5.", sentence)
        self.change("14", "Response for 14.2.", f"- {sentence}")
        result, evidence = self.listed(name)
        self.assertEqual("Not run", result)
        self.assertIn("10.5, 14.2", evidence)
        self.assertIn("exception desk answers every unfinished case", evidence)

    def test_validate_sameFiguresInThreeSubsections_listsTheFact(self):
        self.change("6", "Response for 6.1.", "Qualification lasts 2 weeks or 20 cases.")
        self.change("10", "Response for 10.2.", "A service runs silently for 2 weeks or 20 cases first.")
        self.assertEqual("Passed", self.listed("Repeated content for manual review")[0])
        self.change("13", "Response for 13.4.", "We check 2 weeks or 20 cases before release.")
        self.assertIn("6.1, 10.2, 13.4", self.listed("Repeated content for manual review")[1])

    def test_validate_supportLevelNamesInManySubsections_areNotListedAsFigures(self):
        for section, target, text in (("6", "6.1", "Agents handle L1, L2 and L3 support."),
                                      ("10", "10.2", "Discovery maps L1, L2 and L3 support."),
                                      ("13", "13.4", "Users accept L1, L2 and L3 support.")):
            self.change(section, f"Response for {target}.", text)
        self.assertEqual("Passed", self.listed("Repeated content for manual review")[0])

    def test_validate_repetitionInComplianceMatrix_isExpected(self):
        sentence = "The exception desk answers every unfinished case within one working hour and records the cause for the weekly review."
        self.change("10", "Response for 10.5.", sentence)
        self.change("18", "Response for 18.2.", sentence)
        self.assertEqual("Passed", self.listed("Repeated content for manual review")[0])

    def test_release_manualReviewLists_doNotBlock(self):
        self.change("17", "Response for 17.2.", "The sources do not rate the likelihood.")
        self.check("Author notes for manual review", "Not run")

    def obligation(self, text, kind="Mandatory", tail=" Delivery lead | Bid |", home="technical:6.6"):
        (self.internal / "requirement-register.md").write_text(
            f"| REQ-001 | SRC-001 Clause 1 | {text} | {kind} | {home} | DEL-001 AT-001 | Included | Timing logs | None | "
            f"PRB-001 OBJ-001 |{tail}\n", encoding="utf-8")

    def test_validate_requirementItemMissingFromResponse_listsOnlyThatItem(self):
        name = "Requirement items for manual review"
        self.obligation("Status view, loyalty points and saved history")
        result, evidence = self.listed(name)
        self.assertEqual("Not run", result)
        self.assertIn("REQ-001: loyalty points", evidence)
        self.assertNotIn("Status view", evidence)
        self.assertNotIn("saved history", evidence)
        self.change("6", "Response for 6.1.", "Applicants collect loyalty points for each request.")
        self.assertEqual("Passed", self.listed(name)[0])

    def test_validate_requirementItemOnlyInComplianceMatrix_isStillListed(self):
        self.obligation("Status view and loyalty points")
        self.change("18", "Response for 18.2.", "Loyalty points are included.")
        self.assertIn("loyalty points", self.listed("Requirement items for manual review")[1])

    def test_validate_optionalOrPendingRequirement_isNotListedAsMissing(self):
        name = "Requirement items for manual review"
        self.obligation("Loyalty points", kind="Optional")
        self.assertEqual("Passed", self.listed(name)[0])
        self.obligation("Loyalty points")
        next(e for e in self.manifest["technical"] if e["section"] == "6")["status"] = "Pending"
        self.assertEqual("Passed", self.listed(name)[0])

    def test_validate_requirementInAnotherLanguage_asksForManualComparison(self):
        self.obligation("عرض حالة الطلب ونقاط الولاء")
        result, evidence = self.listed("Requirement items for manual review")
        self.assertEqual("Not run", result)
        self.assertIn("REQ-001: compare by hand", evidence)

    def test_validate_requirementOwnerOrProofDueMissing_listsTheRow(self):
        name = "Requirement owners for manual review"
        self.obligation("Status view")
        self.assertEqual("Passed", self.listed(name)[0])
        for tail, expected in ((" | Bid |", "REQ-001: owner"), (" Delivery lead |  |", "REQ-001: proof due"),
                               ("", "REQ-001: owner, proof due")):
            with self.subTest(tail=tail):
                self.obligation("Status view", tail=tail)
                result, evidence = self.listed(name)
                self.assertEqual("Not run", result)
                self.assertIn(expected, evidence)

    def test_validate_deliverableDueOnItsApprovalDate_listsMissingReviewTime(self):
        name = "Review time for manual review"
        self.assertEqual("Passed", self.listed(name)[0])
        self.change("5", SPECIAL["5.3"], (
            "| Deliverable | Timing | Check |\n| --- | --- | --- |\n"
            "| DEL-001 Status view | One, T0 + 6 weeks | AT-001 |\n| DEL-002 Design | T0 plus 4 weeks | AT-001 |\n"
            "| DEL-003 Manual | T0 + 6 weeks | AT-001 |\n"))
        self.change("11", "Response for 11.3.", (
            "| Milestone | Timing | Deliverable | Approval |\n| --- | --- | --- | --- |\n"
            "| M1 Approved | T0 + 42 days | DEL-001 to DEL-003 | Sponsor |\n"))
        result, evidence = self.listed(name)
        self.assertEqual("Not run", result)
        self.assertIn("DEL-001", evidence)
        self.assertIn("DEL-003", evidence)
        self.assertNotIn("DEL-002", evidence)

    def test_release_requirementManualLists_doNotBlock(self):
        self.obligation("Status view and loyalty points", tail="", home="technical:6.6, financial:19.3")
        self.check("Requirement items for manual review", "Not run")
        self.check("Requirement owners for manual review", "Not run")

    def test_release_internalSourceOrRequirementIdInClientText_partialInDraftAndBlocksRelease(self):
        name = "Internal source and requirement IDs in client text"
        old = "Request tracking addresses PRB-001 and OBJ-001."
        self.check()
        for ref in ("SRC-001", "REQ-001"):
            with self.subTest(ref=ref):
                new = f"Request tracking addresses PRB-001 and OBJ-001 under {ref}."
                self.change("6", old, new)
                self.check(name, "Partial", release=False)
                self.check(name, "Failed")
                self.assertIn(ref, str(self.clarification_check(name, release=True)["evidence"]))
                self.change("6", new, old)
        self.assertIsNone(self.clarification_check(name, release=True))

    def test_validate_questionWithClientLocator_countsAsCitedEvidence(self):
        self.change("4", "2025 service report, p. 3", "Service report p. 3, volumes in Q-001")
        (self.internal / "open-items.md").write_text("| Q-001 | Evidence needed | Open |\n", encoding="utf-8")
        self.assertIsNone(self.clarification_check("Problem evidence awaiting confirmation"))

    def test_validate_internalQuestionIdWithoutBuyerRegister_isReported(self):
        name = "Internal question IDs in client text"
        old = "Request tracking addresses PRB-001 and OBJ-001."
        self.change("6", old, old + " Locations follow Q-004.")
        self.assertFalse((self.root / "open-items.md").exists())
        self.assertIsNone(self.clarification_check(name))
        (self.internal / "open-items.md").write_text(
            "# Internal open items\n\n| Item ID | Type |\n| --- | --- |\n| Q-004 | Decision |\n", encoding="utf-8")
        self.check(name, "Partial", release=False)
        self.check(name, "Failed")

    def test_validate_notApplicableWithDeferredReason_rejected(self):
        name = "Included chunk headings, content and applicability"
        for reason in ("pending the support decision", "covered by the personas in 6.2 once drafted",
                       "to be confirmed by the client", "see Q-003"):
            with self.subTest(reason=reason):
                self.change("8", "Response for 8.2.", f"Not applicable: {reason}.")
                self.check(name, "Failed", release=False)
                self.assertIn("NEEDS CLARIFICATION", str(self.clarification_check(name)["evidence"]))
                self.change("8", f"Not applicable: {reason}.", "Response for 8.2.")
        self.change("8", "Response for 8.2.", "Not applicable: the tender has no AI scope.")
        self.check(name)

    def test_validate_notApplicableWithOtherDeferrals_rejected(self):
        name = "Included chunk headings, content and applicability"
        for reason in ("will be confirmed with the client", "N/A", "to follow", "the client will decide later",
                       "not yet decided", "TBC", "سيتم التأكيد مع العميل"):
            with self.subTest(reason=reason):
                self.change("8", "Response for 8.2.", f"Not applicable: {reason}.")
                self.check(name, "Failed", release=False)
                self.change("8", f"Not applicable: {reason}.", "Response for 8.2.")
        for reason in ("hosting will be provided by the client, so no sizing is offered",
                       "the portal is not yet built, so there is no data to migrate"):
            with self.subTest(reason=reason):
                self.change("8", "Response for 8.2.", f"Not applicable: {reason}.")
                self.check(name, release=False)
                self.change("8", f"Not applicable: {reason}.", "Response for 8.2.")

    def test_validate_placeholderInClientText_partialThenFailsRelease(self):
        name = "Placeholders in client text"
        for value in ("Hosting region: [TBD].", "Contact: <client name>.", "Go-live in XX weeks.", "Signed by [Name].",
                      "Prepared for {{client}}."):
            with self.subTest(value=value):
                self.change("16", "Response for 16.1.", value)
                self.check(name, "Partial", release=False)
                self.check(name, "Failed")
                self.assertIn("16.1", str(self.clarification_check(name)["evidence"]))
                self.change("16", value, "Response for 16.1.")
        self.assertIsNone(self.clarification_check(name))

    def test_validate_ordinaryBracketsAndTags_areNotPlaceholders(self):
        file = self.paths["technical", "6"].name
        value = (f"See [the design]({file}#66-nonfunctional-requirements), [ref][1] and line<br>two. "
                 "- [x] done. Article XX of the law. Code `[TBD]` and <https://example.org>.\n\n"
                 "```mermaid\nflowchart TD\n  A[Intake] --> B[Review]\n```\n\n[1]: https://example.org")
        self.change("16", "Response for 16.1.", value)
        self.assertIsNone(self.clarification_check("Placeholders in client text"))
        self.change("16", value, "Response for 16.1. [NEEDS CLARIFICATION Q-101: Which [named] sites?]")
        self.assertIsNone(self.clarification_check("Placeholders in client text"))

    def test_validate_lowercaseAndSpacedInternalIds_reported(self):
        name = "Internal source and requirement IDs in client text"
        old = "Request tracking addresses PRB-001 and OBJ-001."
        for ref in ("src-001", "SRC 001", "req-001"):
            with self.subTest(ref=ref):
                new = f"{old} See {ref}."
                self.change("6", old, new)
                self.check(name, "Partial", release=False)
                self.assertIn(ref, str(self.clarification_check(name)["evidence"]))
                self.change("6", new, old)
        new = f"{old} The tender's REQ 001 and its prerequisite source list apply."
        self.change("6", old, new)
        self.assertIsNone(self.clarification_check(name))

    def test_validate_emDashEntities_fail(self):
        for entity in ("&mdash;", "&#8212;", "&#x2014;"):
            with self.subTest(entity=entity):
                self.change("16", "Response for 16.1.", f"Scope {entity} fixed.")
                self.check("No em dash", "Failed", release=False)
                self.change("16", f"Scope {entity} fixed.", "Response for 16.1.")

    def test_validate_amountInWords_warnsInTechnicalText(self):
        self.change("17", "Response for 17.3.", "The previous contract was worth five hundred thousand riyals.")
        self.check("Technical price warnings", "Partial", release=False)
        self.change("17", "five hundred thousand riyals", "one hundred users in ten days")
        self.check("Technical price warnings", release=False)

    def test_validate_buyerQuestionsKeptInsideWithoutRegister_reported(self):
        (self.internal / "open-items.md").write_text(
            "# Internal open items\n\n| Item ID | Type | Source | Question | Options | Recommendation | Owner | Status | Ref |\n"
            "| --- | --- | --- | --- | --- | --- | --- | --- | --- |\n"
            "| Q-003 | Clarification | 4.2 | Which baselines exist? | - | Ask | Client operations manager | Open | - |\n"
            "| Q-004 | Decision | 5.2 | Offer options? | - | Yes | Bid owner | Open | - |\n"
            "| Q-005 | Clarification | 5.5 | Volumes? | - | Ask | Buyer | Resolved | D-1 |\n", encoding="utf-8")
        self.assertFalse((self.root / "open-items.md").exists())
        result = self.clarification_check()
        self.assertEqual("Partial", result["result"])
        self.assertIn("Q-003", str(result["evidence"]))
        self.assertNotIn("Q-004", str(result["evidence"]))
        self.assertNotIn("Q-005", str(result["evidence"]))
        self.check("Buyer clarifications", "Failed")
        self.clarifications()
        self.assertEqual("Passed", self.clarification_check()["result"])

    def test_validate_notApplicableUntilOrConditional_rejected(self):
        name = "Included chunk headings, content and applicability"
        for reason in ("until the client confirms its stakeholders", "once the client confirms the sites",
                       "depends on the final scope", "the client will provide the data later in the project",
                       "details to follow from the client", "subject to the client's approval", "حتى يؤكد العميل"):
            with self.subTest(reason=reason):
                self.change("8", "Response for 8.2.", f"Not applicable: {reason}.")
                self.check(name, "Failed", release=False)
                self.change("8", f"Not applicable: {reason}.", "Response for 8.2.")
        for reason in ("the client keeps its own help desk until 2030", "training is delivered after award under a separate contract",
                       "the system is replaced in a later phase that this tender excludes"):
            with self.subTest(reason=reason):
                self.change("8", "Response for 8.2.", f"Not applicable: {reason}.")
                self.check(name, release=False)
                self.change("8", f"Not applicable: {reason}.", "Response for 8.2.")

    def test_validate_internalRecordNamesAndIds_partialThenFailsRelease(self):
        name = "Internal record names and IDs in client text"
        old = "Request tracking addresses PRB-001 and OBJ-001."
        self.assertIsNone(self.clarification_check(name, release=True))
        for ref in ("internal/decision-log.md", "decision D-003", "check CHK-004", "the manifest.json order",
                    "the source-register entry", "`internal/open-items.md`"):
            with self.subTest(ref=ref):
                new = f"{old} See {ref}."
                self.change("6", old, new)
                self.check(name, "Partial", release=False)
                self.check(name, "Failed")
                self.change("6", new, old)
        new = (f"{old} The risk register is reviewed on D-Day by model D-10 owners, "
               "per AT-001 and DEL-001, with internal/external teams. The Submission Evidence Register lists the forms.")
        self.change("6", old, new)
        self.assertIsNone(self.clarification_check(name, release=True))

    def test_validate_loremIpsum_isPlaceholder(self):
        self.change("16", "Response for 16.1.", "Lorem ipsum dolor sit amet.")
        self.check("Placeholders in client text", "Partial", release=False)
        self.assertIn("Lorem ipsum", str(self.clarification_check("Placeholders in client text")["evidence"]))

    def test_validate_buyerQuestionInInternalRegister_reportedWithBuyerRegister(self):
        self.clarifications()
        header = ("# Internal open items\n\n| Item ID | Type | Source | Specific question or finding | Options "
                  "| Recommendation and reason | Owner | Status | Ref |\n| --- | --- | --- | --- | --- | --- | --- | --- | --- |\n")
        (self.internal / "open-items.md").write_text(header +
            "| Q-102 | Decision | 5.5 | What monthly ticket volume does the client expect? | - | Ask the client | Bid owner | Open | - |\n"
            "| Q-103 | Decision | 5.5 | What hosting does the client use today? | - | Size from the BRD | Bid owner | Open | - |\n"
            "| Q-104 | Decision | 14.1 | Does the service provider offer a warranty? | - | Decide internally | Management | Open | - |\n"
            "| Q-105 | Decision | 2.1 | What is the client's legal name? | - | Keep generic | Business development | Open | - |\n"
            "| Q-106 | Decision | 5.5 | Will the client host the data? | - | Ask the client | Bid owner | Resolved | D-001 |\n",
            encoding="utf-8")
        kept = self.clarification_check("Buyer questions in the internal register")
        self.assertEqual("Partial", kept["result"])
        self.assertEqual(1, len(kept["evidence"]), kept)
        self.assertIn("Q-102", kept["evidence"][0])
        self.assertIn("Move the row to open-items.md", kept["evidence"][0])
        self.check("Buyer questions in the internal register", "Failed")
        listed = self.clarification_check("Internal questions addressed to the buyer for manual review")
        self.assertEqual("Not run", listed["result"])
        self.assertEqual(["Q-103: What hosting does the client use today?"], listed["evidence"]["questions"])

    def test_exportClarifications_roundBelowOne_refused(self):
        from export_clarifications import export
        self.clarifications("Q-101 | Scope & Requirements | Which sites? | Clause 2 | Pending | - | 5.2 | - | Open")
        for number in (0, -1):
            with self.assertRaisesRegex(ValueError, "1 or more"):
                export(self.root, number, "Clarification requests")
        self.assertEqual([], list(self.root.glob("open-items-round-*")))

    def test_validate_draftMessages_nameWhatIsMissing(self):
        (self.internal / "requirement-register.md").unlink()
        self.check("Requirement coverage", "Not run", release=False)
        coverage = self.clarification_check("Requirement coverage")
        self.assertIn("No requirement register rows", coverage["evidence"])
        next(e for e in self.manifest["technical"] if e["section"] == "13")["status"] = "Pending"
        outcome = self.clarification_check("Business outcome verification")
        self.assertEqual("Partial", outcome["result"])
        self.assertIn("section 13", outcome["evidence"])
        self.assertNotIn("section 4", outcome["evidence"])

    def test_conflictingDurations_sameAnchorDifferentLength_listedForReview(self):
        from editorial import conflicting_durations
        texts = {
            ("technical", "3.2"): "We run a 12-week pilot for two services.",
            ("technical", "11.1"): "The pilot runs from T0 to T0 + 14 weeks on the client's calendar.",
            ("technical", "10.8"): "Hypercare lasts four weeks. Go-live is at T0 + 10 weeks.",
            ("technical", "14.1"): "| Service | Duration |\n| --- | --- |\n| Hypercare | 1 month |",
            ("technical", "11.3"): "| Milestone | Timing |\n| --- | --- |\n| M2 Go-live | T0 + 11 weeks |",
            ("technical", "18.1"): "A 20-week pilot.",
            ("financial", "19.2"): "The 12-month warranty is included.",
            ("technical", "14.3"): "Warranty: 12 months from acceptance. Defects are fixed within 10 working days.",
        }
        found = conflicting_durations(texts)
        self.assertEqual(2, len(found), found)
        self.assertIn("pilot: 12 weeks in 3.2; 14 weeks in 11.1.", found[0])
        self.assertIn("go-live: T0 + 10 weeks in 10.8; T0 + 11 weeks in 11.3.", found[1])
        self.assertNotIn("18.1", " ".join(found))

    def test_conflictingDurations_unrelatedOrSameSubsection_notListed(self):
        from editorial import conflicting_durations
        texts = {
            ("technical", "3.2"): "Phase 1 takes 6 weeks. Support answers within 5 days of go-live.",
            ("technical", "10.2"): "Phase 1 (six weeks) builds the service. Phase 2 lasts 8 weeks.",
            ("technical", "10.8"): "The contract is signed. Reports arrive 4 weeks after the first go-live.",
            ("technical", "12.1"): "Each pilot review needs 2 weeks of preparation.",
            ("technical", "14.3"): "A 36-month contract. The contract term is three years in another wording.",
        }
        self.assertEqual([], conflicting_durations(texts))
        texts[("technical", "11.1")] = "Phase 2 runs for 10 weeks."
        self.assertEqual(["phase 2: 8 weeks in 10.2; 10 weeks in 11.1. State one value in its home subsection and refer to it elsewhere."],
                         conflicting_durations(texts))

    def test_validate_conflictingDurations_manualListNeverFails(self):
        self.change("3", "Response for 3.2.", "We run a 12-week pilot.")
        self.change("11", "Response for 11.4.", "The pilot lasts 16 weeks.")
        self.check("Conflicting durations for manual review", "Not run")

    def test_repeatedContent_sharedFigureInFourSubsections_listedForReview(self):
        from editorial import repeated_content
        texts = {
            "3.2": "Hypercare lasts 8 weeks after launch and availability is 99.5%.",
            "5.1": "An 8-week hypercare period follows go-live with 99.5 percent availability.",
            "10.8": "The team fixes defects during the 8 weeks of hypercare, 99.5% of the time.",
            "12.1": "The support lead stays for 8 weeks.",
            "18.1": "Hypercare: 8 weeks at 99.5%.",
            "4.1": "Revision 5.3 of 2026-12-08 applies, see PRB-008.",
        }
        found = repeated_content({("technical", k): v for k, v in texts.items()})
        self.assertEqual(1, len(found), found)
        self.assertIn('technical 3.2, 5.1, 10.8, 12.1: the figure "8 weeks" appears in 4 subsections', found[0])
        del texts["12.1"]
        self.assertEqual([], repeated_content({("technical", k): v for k, v in texts.items()}))

    def test_merge_linkedClarificationMarker_keepsMarkerTextWithoutLink(self):
        self.change("16", "Response for 16.1.", "Assumption for Q-102: all data stays in the Kingdom.")
        marker = "[NEEDS CLARIFICATION Q-104: Which sites?]"
        self.change("5", "| Web channel only |", f"| Sites named by the client, {marker}(../../open-items.md) |")
        self.change("6", "Response for 6.1.", f"Volumes are open. {marker}(<../../open-items.md#q-104>)")
        self.clarifications(
            "Q-102 | Security and Privacy | Is data hosted in-country? | Cyber clause 11 | No reply by the deadline. Assumption in 16.1. | - | 9.4, 16.1 | Round 1, 2026-11-20, inquiry 4 | Closed without answer",
            "Q-104 | Scope & Requirements | Which sites? | Clause 3.2 | Pending | - | 5.2, 6.1 | Round 1, 2026-11-20, inquiry 4 | Sent")
        text = merge(self.root, self.manifest, "technical").read_text(encoding="utf-8")
        self.assertIn(f"| Sites named by the client, {marker} |", text)
        self.assertIn(f"Volumes are open. {marker}\n", text)
        self.assertNotIn("open-items.md", text)
        self.assertEqual("Passed", self.clarification_check("Current merged and submission drafts")["result"])

    def test_merge_otherLinkOutsideRetainedChunks_failsNamingTheLinkText(self):
        self.change("6", "Response for 6.1.", "See [the hosting note](../../notes/hosting.md).")
        with self.assertRaisesRegex(ValueError, r"Link \[the hosting note\] in 06-.*must target a retained chunk.*notes/hosting\.md"):
            merge(self.root, self.manifest, "technical")
        self.change("6", "See [the hosting note](../../notes/hosting.md).",
                    "[NEEDS CLARIFICATION Q-104: Which sites?](../../notes/hosting.md)")
        with self.assertRaisesRegex(ValueError, r"Link \[NEEDS CLARIFICATION Q-104: Which sites\?\] in 06-"):
            merge(self.root, self.manifest, "technical")

    def test_validate_linkedMarkersRepeatingQuestion_notListedAsRepeatedContent(self):
        name = "Repeated content for manual review"
        marker = "[NEEDS CLARIFICATION Q-104: Which services, and how many, should be onboarded in phase 1?](../../open-items.md)"
        self.change("5", "| Web channel only |", f"| Services named by the client, {marker} |")
        self.change("5", "Response for 5.5.", f"Onboarding covers the named services. {marker}")
        self.clarifications("Q-104 | Scope & Requirements | Which services, and how many, should be onboarded in phase 1? | "
                            "Clause 3.2 | Pending | - | 5.2, 5.5 | - | Open")
        self.assertEqual("Passed", self.listed(name)[0])

    def test_validate_internalQuestionNamingClient_listedOrBlockedLikeTheBuyerWord(self):
        self.manifest["client"] = "Design partner (to be named)"
        self.clarifications()
        header = ("# Internal open items\n\n| Item ID | Type | Source | Specific question or finding | Options "
                  "| Recommendation and reason | Owner | Status | Ref |\n| --- | --- | --- | --- | --- | --- | --- | --- | --- |\n")
        (self.internal / "open-items.md").write_text(header +
            "| Q-102 | Decision | 5.5 | How many support engineers does the Design partner employ today? | - | Size from the BRD | Bid owner | Open | - |\n"
            "| Q-103 | Decision | 5.5 | Which tools are in the Design partner's current stack? | - | Ask the Design partner | Bid owner | Open | - |\n"
            "| Q-104 | Decision | 5.5 | Which hours apply? | - | Decide internally | Design partner | Open | - |\n"
            "| Q-105 | Decision | 2.1 | Which design partner logo is used on the cover? | - | Keep generic | Bid owner | Open | - |\n",
            encoding="utf-8")
        kept = self.clarification_check("Buyer questions in the internal register")
        self.assertEqual(["Q-103", "Q-104"], sorted(e.split(":")[0] for e in kept["evidence"]))
        listed = self.clarification_check("Internal questions addressed to the buyer for manual review")
        self.assertEqual(["Q-102: How many support engineers does the Design partner employ today?"],
                         listed["evidence"]["questions"])

    def test_validate_releaseDateOwnerNote_listedAsAuthorNote(self):
        name = "Author notes for manual review"
        for note in ("Submission date: to be set by the bid owner at release.", "The date is set by the bid owner.",
                     "Signed at release."):
            with self.subTest(note=note):
                self.change("1", "Response for 1.1.", note)
                result, evidence = self.listed(name)
                self.assertEqual("Not run", result)
                self.assertIn("1.1", evidence)
                self.change("1", note, "Response for 1.1.")
        self.change("1", "Response for 1.1.", "The release plan sets each date. Testing is set before go-live.")
        self.assertEqual("Passed", self.listed(name)[0])

    def test_validate_enDashInternalIds_reportedLikeHyphens(self):
        old = "Request tracking addresses PRB-001 and OBJ-001."
        (self.internal / "open-items.md").write_text(
            "# Internal open items\n\n| Item ID | Type |\n| --- | --- |\n| Q-004 | Decision |\n", encoding="utf-8")
        for ref, name in (("SRC\u2013001", "Internal source and requirement IDs in client text"),
                          ("req\u2013001", "Internal source and requirement IDs in client text"),
                          ("D\u2013003", "Internal record names and IDs in client text"),
                          ("CHK\u2013004", "Internal record names and IDs in client text"),
                          ("Q\u2013004", "Internal question IDs in client text")):
            with self.subTest(ref=ref):
                new = f"{old} See {ref}."
                self.change("6", old, new)
                self.check(name, "Partial", release=False)
                self.check(name, "Failed")
                self.change("6", new, old)
        self.change("6", old, f"{old} Pages 10\u201312 cover the D\u2013Day plan.")
        self.assertIsNone(self.clarification_check("Internal record names and IDs in client text"))
