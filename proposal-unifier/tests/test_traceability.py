import sys
import tempfile
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "scripts"))

from traceability import OBJ_RE, PRB_RE, check_problem_framing, check_requirements
from validate_proposal import MARKETING_RE, Report

SUMMARY = "Customers wait on the phone because they cannot track their requests. They need reliable progress updates."
BACKGROUND = (
    "Applicants rely on the contact centre for the latest status. Case officers enter each change in the internal "
    "case file, but these changes are hidden from the applicants. The service report records repeated callers "
    "asking whether missing documents have been received. Each repeat call delays the next caller in the queue. "
    "If no progress information is shared, waiting times will continue to rise as demand grows."
)
PROBLEM_HEADER = "| Problem ID | Problem | Affected stakeholders | Business impact | Evidence | Related objective |"
OBJECTIVE_HEADER = "| Objective ID and objective | Problems addressed | Baseline | Target | Measure and source | Owner |"
SOLUTION = "A status timeline addresses PRB-001 and OBJ-001 by showing signed-in applicants the last recorded event."
RESPONSE = "The public page displays updates within five minutes of each saved change."


class TraceabilityTest(unittest.TestCase):
    def setUp(self):
        sandbox = tempfile.TemporaryDirectory()
        self.addCleanup(sandbox.cleanup)
        self.root = Path(sandbox.name)
        (self.root / "internal").mkdir()
        self.register = self.root / "internal" / "requirement-register.md"
        self.mapping = {"omit": {}}
        data = {
            "3": f"## 3.1 Summary\n{SUMMARY}",
            "4": (
                f"## 4.2 Problem\n{BACKGROUND}\n\n{PROBLEM_HEADER}\n|---|---|---|---|---|---|\n"
                "| PRB-001 | Applicants cannot see progress on requests | Applicants | More calls and longer queues "
                "| SRC-001 p. 4 | OBJ-001 |\n"
                f"## 4.3 Objectives\n{OBJECTIVE_HEADER}\n|---|---|---|---|---|---|\n"
                "| OBJ-001 Reduce status calls | PRB-001 | Discovery sample | Agree after discovery | Monthly call logs | Service owner |\n"
            ),
            "5": "## 5.3 Deliverables\nDEL-001 includes the signed-in status timeline and history.",
            "6": f"## 6.2 Capabilities\n{SOLUTION}\n## 6.6 Performance\n{RESPONSE}",
            "13": (
                "## 13.2 Tests\nAT-001 compares the displayed log with the source for DEL-001.\n"
                "## 13.5 Outcomes\nThe owner checks OBJ-001 against call logs every month."
            ),
            "18": "## 18.1 Compliance\nSee the corresponding row in section 18.1.",
            "20A": "# 20A. Tests\n## Test plan\nRecord each status change and display time.",
        }
        self.texts = {("technical", k): v for k, v in data.items()}
        self.manifest = dict(project="Portal", client="Agency", sources=[dict(id="SRC-001")],
                             technical=[dict(section=k, status="Reviewed", include=True) for k in data],
                             submission_order=dict(technical=self.mapping))
        self.home()

    def home(self, value="technical:6.6", delivery="DEL-001 AT-001", outcome="PRB-001 OBJ-001"):
        self.register.write_text(
            f"| REQ-001 | SRC-001 Clause 1 | Status deadline | Mandatory | {value} | {delivery} | None | Test | None | {outcome} |\n",
            encoding="utf-8")

    def framing(self, valid=True, release=True):
        report = Report(release)
        check_problem_framing(self.manifest, self.texts, report, MARKETING_RE)
        self.assertEqual(valid, not report.failed, report.checks)
        return report.checks

    def requirements(self, valid=True, attachments=()):
        report = Report(True)
        check_requirements(self.root, self.manifest, self.texts, set(attachments), report)
        self.assertEqual(valid, not report.failed, report.checks)
        return report.checks

    def test_framing_buyerRegroupsHeadings_keepsAllLinks(self):
        self.mapping.update(headings={"6.2": "المزايا"}, sections=[{"section": ["4", "6"], "heading": "Approach"}])
        self.framing()
        self.requirements()

    def test_framing_buyerOmitsEitherEnd_rejectsMissingContent(self):
        for key in ("3.1", "4.2", "4.3", "6.2", "6"):
            with self.subTest(key=key):
                self.mapping["omit"] = {key: "No room in form"}
                self.framing(False)

    def test_framing_arabicProblemAndObjectiveHeaders_resolvesColumns(self):
        value = self.texts["technical", "4"]
        value = value.replace(PROBLEM_HEADER,
                              "| معرّف المشكلة | وصف المشكلة | أصحاب المصلحة المتأثرون | الأثر على الأعمال | الدليل والمصدر | الهدف المرتبط |")
        self.texts["technical", "4"] = value.replace(OBJECTIVE_HEADER,
                                                     "| معرف الهدف والهدف | المشاكل المعالجة | خط الأساس | المستهدف | القياس والمصدر | المالك |")
        self.framing()
        self.requirements()

    def test_framing_arabicBodyAndHeaders_keepsBuyerLanguage(self):
        self.texts["technical", "3"] = (
            "## 3.1 Summary\nلا يعرف المتقدمون حالة طلباتهم إلا بالاتصال بالمركز ويؤدي ذلك إلى زيادة الانتظار. "
            "يريد المتقدمون متابعة الطلب دون اتصال."
        )
        self.texts["technical", "4"] = (
            "## 4.2 Problem\n"
            "يسجل الموظف كل تغيير في حالة الطلب داخل النظام ولا يستطيع المتقدم الاطلاع على هذه التغييرات. "
            "يوضح تقرير فريق الخدمة أن المتقدمين يتصلون بالمركز عدة مرات لمعرفة ما إذا كانت المستندات قد وصلت. "
            "يضطر موظف المركز في كل مرة إلى الرجوع إلى ملف الطلب وقراءة التفاصيل للمتصل. "
            "يؤخر هذا العمل الرد على الاستفسارات المعقدة ويزيد وقت الانتظار. "
            "إذا استمر الوضع الحالي فمن المتوقع أن يزداد عدد المكالمات مع ارتفاع عدد الطلبات.\n\n"
            "| رقم المشكلة | المشكلة | المتأثرون | الأثر التجاري | الأدلة | الأهداف |\n|---|---|---|---|---|---|\n"
            "| PRB-001 | لا يعرف المتقدم حالة طلبه دون اتصال | المتقدمون | زيادة عدد المكالمات ووقت الانتظار "
            "| SRC-001 ص ٤ | OBJ-001 |\n"
            "## 4.3 Objectives\n| الهدف | المشكلات | خط الأساس | المستهدف | طريقة القياس | المسؤول |\n"
            "|---|---|---|---|---|---|\n"
            "| OBJ-001 خفض عدد الاستفسارات | PRB-001 | أول شهر | يعتمد بعد القياس | سجل المكالمات | مالك الخدمة |\n"
        )
        self.texts["technical", "6"] = (
            "## 6.2 Capabilities\nتعرض صفحة الطلب للمتقدم آخر مستجدات الطلب لمعالجة PRB-001 وتحقيق OBJ-001.\n"
            "## 6.6 Performance\nتظهر التغييرات للمستفيد خلال خمس دقائق من تسجيلها."
        )
        self.framing()
        self.requirements()

    def test_framing_problemEvidence_requiresKnownSourceOrQualification(self):
        original = self.texts["technical", "4"]
        for value, valid in (("SRC-999 p. 4", False), ("customer said so", False), ("Assumption from discovery", True),
                             ("Q-003", True), ("افتراض قيد التحقق", True), ("SRC-001 and SRC-099", False)):
            with self.subTest(evidence=value):
                self.texts["technical", "4"] = original.replace("SRC-001 p. 4", value)
                self.framing(valid)

    def test_framing_weakSummaryAndQuotedProgramName_distinguishesPromotionFromAName(self):
        original = self.texts["technical", "3"]
        for value, valid in (("Yes.", False), (SUMMARY + ' The program is called “Seamless Services”.', True),
                             (SUMMARY + " A seamless journey is guaranteed.", False)):
            with self.subTest(summary=value):
                self.texts["technical", "3"] = original.replace(SUMMARY, value)
                self.framing(valid)

    def test_framing_badBacklinkOrDuplicateObjective_rejectsInconsistentRelationships(self):
        original = self.texts["technical", "4"]
        for replacement in ("PRB-888", "PRB-0010", "PRB-001 PRB-888", "None"):
            with self.subTest(problem=replacement):
                self.texts["technical", "4"] = original.replace("PRB-001 | Discovery", replacement + " | Discovery")
                self.framing(False)
        self.texts["technical", "4"] = original + original.splitlines()[-1] + "\n"
        self.framing(False)

    def test_framing_misleadingSolutionCitations_rejectsNonAnswers(self):
        original = self.texts["technical", "6"]
        for replacement in ("Not applicable: the buyer excluded PRB-001 and OBJ-001.", "PRB-001 OBJ-001",
                            SOLUTION.replace("PRB-001", "PRB-0010"), SOLUTION.replace("PRB-001", "PRB-001-A"),
                            SOLUTION.replace("OBJ-001", "OBJ-099"), "~~~\n" + SOLUTION + "\n~~~",
                            "See the appendix for PRB-001 and OBJ-001.", "### " + SOLUTION):
            with self.subTest(solution=replacement):
                self.texts["technical", "6"] = original.replace(SOLUTION, replacement)
                self.framing(False)

    def test_framing_relocatedSolution_checksRetainedText(self):
        self.mapping["omit"] = {"6.2": "Moved into the service schedule"}
        self.texts["technical", "5"] += f"\n## 5.4 Service\n{SOLUTION}"
        self.framing()

    def test_framing_arabicConjunction_recognizesOnlyStandalonePrefixes(self):
        self.assertEqual(["OBJ-001", "OBJ-002"], OBJ_RE.findall("OBJ-001 وOBJ-002 معوOBJ-003 XوOBJ-004"))
        self.assertEqual(["PRB-001"], PRB_RE.findall("وPRB-001 prefixPRB-002 foo-وPRB-003 وPRB-004-A"))
        self.texts["technical", "6"] = self.texts["technical", "6"].replace(
            SOLUTION, "تعرض الصفحة الحالة الحالية للطلب لمعالجة PRB-001 وOBJ-001.")
        self.framing()

    def test_framing_riskOrProfileMentionOnly_doesNotCountAsSolution(self):
        self.mapping["omit"] = {"6.2": "Not in buyer format"}
        for section in ("16", "17"):
            self.manifest["technical"].append(dict(section=section, status="Reviewed", include=True))
            self.texts["technical", section] = (
                f"## {section}.3 Profile\nOur company profile excludes references to PRB-001 and OBJ-001.")
        self.framing(False)
        self.texts["technical", "17"] = "## 17.3 Profile\n" + SOLUTION
        self.framing(False)

    def test_coverage_unknownRegisterLinks_rejectsEachIdentifier(self):
        for delivery, outcome in (("AT-999 DEL-001", "PRB-001 OBJ-001"), ("AT-001 DEL-999", "PRB-001 OBJ-001"),
                                  ("DEL-001 AT-001", "PRB-999 OBJ-001"), ("DEL-001 AT-001", "PRB-001 OBJ-999"),
                                  ("", ""), ("Not applicable", "Not applicable")):
            with self.subTest(delivery=delivery, outcome=outcome):
                self.home(delivery=delivery, outcome=outcome)
                self.requirements(False)

    def test_coverage_excludedAcceptanceAndDelivery_rejectsOrphanedReferences(self):
        for target in ("5", "5.3", "13.2"):
            with self.subTest(target=target):
                self.mapping["omit"] = {target: "Buyer omitted this detail"}
                self.requirements(False)

    def test_coverage_registerSwapsValidChecks_rejectsUnrelatedPair(self):
        self.texts["technical", "5"] += "\n\nDEL-002 supplies the final training materials."
        original = self.texts["technical", "13"]
        self.texts["technical", "13"] = original.replace(
            "## 13.5", "\nAT-002 checks the training files supplied with DEL-002.\n## 13.5")
        self.home(delivery="DEL-001 AT-002")
        self.requirements(False)
        self.home(delivery="DEL-002 AT-002")
        self.requirements()

    def test_coverage_unpairedDefinitions_requiresExplicitConnection(self):
        self.texts["technical", "13"] = self.texts["technical", "13"].replace(" for DEL-001", "")
        self.requirements(False)
        self.texts["technical", "5"] += " AT-001 checks its history."
        self.requirements()

    def test_coverage_mandatorySourceAndEvidence_checksAudienceAndPresence(self):
        row = self.register.read_text(encoding="utf-8")
        self.register.write_text(row.replace("Clause 1", ""), encoding="utf-8")
        self.requirements(False)
        self.register.write_text(row.replace("| Test |", "| EV-999 |"), encoding="utf-8")
        self.requirements(False)
        self.requirements(False, [("financial", "EV-999")])
        self.requirements(True, [("technical", "EV-999")])
        self.register.write_text(row.replace("| Test |", "| financial:EV-999 |"), encoding="utf-8")
        self.requirements(False, [("technical", "EV-999"), ("financial", "EV-999")])

    def test_coverage_administrativeException_acceptsReasonedWaiver(self):
        reason = "Not applicable: certificate due at bid submission only"
        self.home(delivery=reason, outcome=reason)
        self.requirements()

    def test_coverage_scheduleApplicability_checksResponseAtAnchorOnly(self):
        self.home("technical:20A#test-plan")
        self.requirements()
        self.texts["technical", "20A"] = (
            "# 20A. Test schedule\n## Test plan\nNot applicable: no tests in this lot.\n"
            "## Another obligation\nThe team compares each record with the source."
        )
        self.requirements(False)
        self.home("technical:20A")
        self.requirements()
        self.manifest["technical"][-1]["status"] = "Not applicable"
        self.requirements(False)
        self.manifest["technical"][-1]["status"] = "Reviewed"
        self.texts["technical", "20A"] = "# 20A. Tests\nNot applicable: no tests requested in this lot."
        self.requirements(False)

    def test_coverage_scheduleWithHeadersAndNoAnswers_rejects(self):
        self.home("technical:20A")
        table = "# 20A. Tests\n| Clause | Test plan | Method | Owner |\n|---|---|---|---|\n"
        for entry in ("", "| Clause 1 | Not applicable: the lot excludes testing | None | None |"):
            with self.subTest(entry=entry):
                self.texts["technical", "20A"] = table + entry
                self.requirements(False)

    def test_coverage_circularMatrix_demandsActualResponse(self):
        self.home("technical:18.1")
        for answer in ("See the corresponding row in section 18.1.", "Response for 18.1.", "REQ-001 appears in the matrix.",
                       "We fully comply."):
            with self.subTest(answer=answer):
                self.texts["technical", "18"] = "## 18.1 Compliance\n" + answer
                self.requirements(False)
        matrix = (
            "## 18.1 Compliance\n| Clause | Response | Status | Section | Evidence |\n|---|---|---|---|---|\n"
            "| SRC-001 Clause 1 | See the compliance matrix | Comply | 18.1 | None |\n"
            f"| Clause 2 | {RESPONSE} | Comply | 6.6 | Time report |\n"
        )
        self.texts["technical", "18"] = matrix
        self.requirements(False)
        self.texts["technical", "18"] = matrix.replace("See the compliance matrix", "We fully comply.")
        self.requirements(False)
        self.texts["technical", "18"] = matrix.replace("| 18.1 |", "| 6.6 |")
        self.requirements()
        self.mapping["omit"] = {"6.6": "Missing performance details"}
        self.requirements(False)
        self.texts["technical", "18"] = matrix.replace("See the compliance matrix", RESPONSE)
        self.requirements()

    def test_coverage_deliveryMappedOnlyToCover_rejectedUnlessAdministrative(self):
        self.manifest["technical"].append(dict(section="1", include=True, status="Reviewed"))
        self.texts["technical", "1"] = "## 1.1 Identification\nApplication portal for the service authority."
        self.home("technical:1.1")
        self.requirements(False)
        self.home("technical:1.1", "Not applicable: cover letter only", "Not applicable: submission rules")
        self.requirements()

    def test_framing_implicitPurchaseInsteadOfProblem_rejectedInArabicAndEnglish(self):
        before = self.texts["technical", "4"]
        for phrase in ("تحتاج البلدية إلى بناء بوابة إلكترونية جديدة للمواعيد",
                       "The agency needs to build a new portal for booking"):
            self.texts["technical", "4"] = before.replace("Applicants cannot see progress on requests", phrase)
            self.framing(False)

    def test_coverage_emptyObligationOrBareCompliance_rejected(self):
        register = self.register.read_text(encoding="utf-8")
        self.register.write_text(register.replace("Status deadline", ""), encoding="utf-8")
        self.requirements(False)
        self.home()
        self.texts["technical", "6"] = self.texts["technical", "6"].replace(RESPONSE, "We fully comply.")
        self.requirements(False)


    def test_coverage_sourceWithoutLocatorOrLocatorWithoutSource_rejected(self):
        row = self.register.read_text(encoding="utf-8")
        for value in ("SRC-001", "Clause 1", "SRC-002 Clause 1"):
            self.register.write_text(row.replace("SRC-001 Clause 1", value), encoding="utf-8")
            self.requirements(False)

    def test_framing_negativeCapabilityStatement_cannotProveCoverage(self):
        self.texts["technical", "6"] = self.texts["technical", "6"].replace(
            SOLUTION, "The proposed offer omits the feature for PRB-001 and OBJ-001.")
        self.framing(False)

    def test_coverage_duplicateDeliverableDefinition_rejected(self):
        self.texts["technical", "5"] += "\n\nDEL-001 provides only the annual reports."
        self.requirements(False)

    def response_tables(self, obligation, actual, clause="١", check="AT-001"):
        self.register.write_text(self.register.read_text(encoding="utf-8").replace("Status deadline", obligation),
                                 encoding="utf-8")
        self.texts["technical", "18"] = (
            "## 18.1 Compliance\n| البند في SRC-001، ص ١ | الرد | الدليل |\n| --- | --- | --- |\n"
            f"| {clause} | {obligation} | {check} |\n")
        self.texts["technical", "13"] = (
            "## 13.2 Tests\n| Requirement | Verification | Pass condition |\n| --- | --- | --- |\n"
            f"| AT-001 DEL-001 | Check the published status | {actual} |\n"
            "| AT-002 DEL-001 | Verify the archived change log | All events match |\n"
            "## 13.5 Outcomes\nThe owner checks OBJ-001 against call logs every month.")

    def test_crossCheck_unregisteredClause_partialInDraftAndBlockedAtRelease(self):
        self.response_tables("within 15 minutes", "within 15 minutes", clause="٣")
        report = Report(False)
        check_requirements(self.root, self.manifest, self.texts, set(), report)
        for checks, result in ((report.checks, "Partial"), (self.requirements(False), "Failed")):
            check = next(c for c in checks if c["check"] == "Clause and acceptance cross-check")
            self.assertEqual(result, check["result"])
            self.assertIn("clause 3 has no registered requirement", str(check["evidence"]))

    def test_crossCheck_wrongTestOnSameDeliverable_rejected(self):
        self.response_tables("within 15 minutes", "within 15 minutes", check="AT-002")
        self.assertIn("outside its registered acceptance checks", str(self.requirements(False)))

    def check_row(self, requirement, check, actual):
        self.response_tables("within 15 minutes", "within 15 minutes")
        self.texts["technical", "13"] = (
            "## 13.2 Tests\n| Acceptance check | Requirement and deliverable | Verification | Pass condition | Owner | Record |\n"
            "| --- | --- | --- | --- | --- | --- |\n"
            f"| {check} Status | {requirement}, DEL-001 | Check the published status | {actual} | Test lead | Test log |\n"
            "| AT-001 Status and AT-002 History | DEL-001 | Verify the archived change log | All events match | Test lead | Log |\n"
            "## 13.5 Outcomes\nThe owner checks OBJ-001 against call logs every month.")
        return str(self.requirements(False))

    def test_crossCheck_requirementInSecondColumn_readsTheRequirement(self):
        self.assertIn("13.2: REQ-001 cites ['AT-002']", self.check_row("REQ-001", "AT-002", "within 15 minutes"))
        self.home()
        self.assertIn("13.2: unregistered requirement ['REQ-009']",
                      self.check_row("REQ-009", "AT-001", "within 15 minutes"))
        self.home()
        self.assertIn("13.2: REQ-001 states", self.check_row("REQ-001", "AT-001", "within 45 minutes"))

    def test_crossCheck_weakerLimitInArabicOrEnglish_rejected(self):
        for obligation, actual in (("within 15 minutes", "خلال ٤٥ دقيقة"), ("at least 99.5%", "٩٩٫٤٪"),
                                   ("at most 12 s", "13 seconds"), ("within 5 minutes", "at least 5 minutes")):
            with self.subTest(actual=actual):
                self.home()
                self.response_tables(obligation, actual)
                self.assertIn("Reconcile the limit", str(self.requirements(False)))

    def test_crossCheck_outcomeTargetContradictsRequirement_rejected(self):
        self.response_tables("within 15 minutes", "900 seconds")
        self.texts["technical", "13"] += (
            "\n| Objective | Target |\n| --- | --- |\n| OBJ-001 AT-001 | ٤٥ دقيقة |\n")
        self.assertIn("13.5: REQ-001", str(self.requirements(False)))

    def test_crossCheck_objectiveTargetContradictsRequirement_rejected(self):
        plan = ("\n| Objective | Problems | Baseline | Target | Measure | Frequency | Owner |\n"
                "| --- | --- | --- | --- | --- | --- | --- |\n"
                "| OBJ-001 | PRB-001 | None | {} | Change log (AT-001) | Weekly | Service owner |\n")
        self.response_tables("within 15 minutes", "900 seconds")
        original = self.texts["technical", "4"]
        self.texts["technical", "4"] = original + plan.format("٤٥ دقيقة")
        self.assertIn("4.3: REQ-001", str(self.requirements(False)))
        self.texts["technical", "4"] = original + plan.format("10 minutes")
        self.requirements()

    def test_crossCheck_equivalentOrStricterLimit_accepted(self):
        for obligation, actual in (("within 15 minutes", "٩٠٠ ثانية"), ("within 15 minutes", "12 minutes"),
                                   ("at least 99.5%", "٩٩٫٩٪"), ("12 s", "12,000 ms"), ("1 hour", "٦٠ دقيقة")):
            with self.subTest(actual=actual):
                self.home()
                self.response_tables(obligation, actual)
                check = next(c for c in self.requirements() if c["check"] == "Clause and acceptance cross-check")
                self.assertEqual(2, check["evidence"]["limits_compared"])

    def test_crossCheck_groupedClauseAndCompoundLimit_identifiesManualRows(self):
        self.response_tables("within 12 seconds", "within 13 seconds in 99% of trials", clause="١ و٢")
        check = next(c for c in self.requirements() if c["check"] == "Rows for manual comparison")
        self.assertEqual("Not run", check["result"])
        self.assertEqual(2, check["evidence"]["count"])
        self.assertIn("13.2 row 1", str(check["evidence"]))
        self.assertIn("18.1 row 1", str(check["evidence"]))

    def test_crossCheck_annotatedLocator_routesToManualReview(self):
        self.response_tables("within 15 minutes", "900 seconds")
        text = self.register.read_text(encoding="utf-8").replace("Clause 1", "Clause 1 (status update)")
        self.register.write_text(text, encoding="utf-8")
        check = next(c for c in self.requirements() if c["check"] == "Rows for manual comparison")
        self.assertIn("18.1 row 1", str(check["evidence"]))

    def test_framing_problemEvidence_acceptsClientDocumentLocator(self):
        original = self.texts["technical", "4"]
        for value, valid in (("Service report, p. 4", True), ("Terms of reference §2.1", True),
                             ("تقرير الخدمة، ص ٤", True), ("Service report", False)):
            with self.subTest(value=value):
                self.texts["technical", "4"] = original.replace("SRC-001 p. 4", value)
                self.framing(valid)

    def test_framing_problemEvidence_acceptsBrdChunkOrSectionNumberButNotBareHeading(self):
        original = self.texts["technical", "4"]
        for value, valid in (("BRD section 01, Background and Context (fact)", True),
                             ("BRD chunk 01, Background and Context (fact)", True), ("BRD chunks 01 and 04", True),
                             ("SOW sections 3 and 4", True), ("BRD, Background and Context (fact)", False),
                             ("BRD chunk, Background and Context", False)):
            with self.subTest(value=value):
                self.texts["technical", "4"] = original.replace("SRC-001 p. 4", value)
                self.framing(valid)

    def test_crossCheck_clientDocumentTitleInMatrix_matchesRegisteredClause(self):
        self.home("technical:18.1")
        self.texts["technical", "18"] = (
            "## 18.1 Compliance\n| Clause and source | Response | Status | Section | Evidence |\n|---|---|---|---|---|\n"
            f"| Terms of reference, Clause 1 | {RESPONSE} | Comply | 6.6 | Time report |\n")
        checks = {c["check"]: c for c in self.requirements()}
        self.assertEqual("Passed", checks["Requirement coverage"]["result"])
        self.assertEqual(1, checks["Clause and acceptance cross-check"]["evidence"]["matched_rows"])
        self.texts["technical", "18"] = self.texts["technical", "18"].replace("Clause 1", "Clause 7")
        self.requirements(False)

    def test_coverage_noRegisterRows_reportsNotRun(self):
        for content in (None, "| Requirement ID | Original ID and source locator |\n| --- | --- |\n"):
            with self.subTest(content=content):
                if content is None:
                    self.register.unlink()
                else:
                    self.register.write_text(content, encoding="utf-8")
                report = Report(False)
                check_requirements(self.root, self.manifest, self.texts, set(), report)
                coverage = next(c for c in report.checks if c["check"] == "Requirement coverage")
                self.assertEqual("Not run", coverage["result"])
                self.assertIn("No requirement register rows", coverage["evidence"])
