import io
import json
import re
import shutil
import subprocess
import sys
import tempfile
import unittest
import zipfile
from pathlib import Path
from xml.etree import ElementTree

SCRIPTS = Path(__file__).resolve().parents[1] / "scripts"
sys.path.insert(0, str(SCRIPTS))

from deck import DEFAULT_TEMPLATE, PATTERNS, PLAN, check, deck_text, outline, review, summary
from deck_build import build
from merge_proposal import merge

LABELS = {"PREPARED BY", "VERSION", "DATE"}


class DeckFixture(unittest.TestCase):
    def setUp(self):
        sandbox = tempfile.TemporaryDirectory()
        self.addCleanup(sandbox.cleanup)
        self.base = Path(sandbox.name).resolve()
        (self.base / "sow.md").write_text("# Statement of work\n", encoding="utf-8")
        self.root = self.base / "proposal"
        cmd = [sys.executable, "-B", "-X", "utf8", str(SCRIPTS / "init_proposal.py"), str(self.root), "--type", "technical",
               "--input", "from-sow", "--project", "Service Desk", "--client", "Client",
               "--service-provider", "Example Co", "--source", str(self.base / "sow.md")]
        self.assertEqual(0, subprocess.run(cmd, capture_output=True, encoding="utf-8").returncode)
        chunk = self.root / "technical" / "chunks" / "04-understanding-of-the-project-and-requirements.md"
        text = chunk.read_text(encoding="utf-8")
        start = text.index("## 4.2")
        end = text.index("## 4.3")
        text = text[:start] + ("## 4.2 Problem Statement and Business Impact\n\nRequests that arrive by email wait in a shared inbox. "
                               "Staff re-enter **every** request by hand, which delays answers.\n\n| Problem | Impact |\n| --- | --- |\n"
                               "| PRB-001 Manual entry | Two days per request |\n| PRB-003 Shared inbox | Requests wait until someone "
                               "reads the inbox |\n\n") + text[end:]
        chunk.write_text(text, encoding="utf-8")
        manifest = self.manifest()
        for entry in manifest["technical"]:
            entry["status"] = "Draft"
        (self.root / "internal" / "manifest.json").write_text(json.dumps(manifest, indent=2), encoding="utf-8")
        self.set_status("4", "Needs decision")

    def manifest(self):
        return json.loads((self.root / "internal" / "manifest.json").read_text(encoding="utf-8"))

    def set_status(self, section, status):
        manifest = self.manifest()
        next(e for e in manifest["technical"] if e["section"] == section)["status"] = status
        (self.root / "internal" / "manifest.json").write_text(json.dumps(manifest, indent=2), encoding="utf-8")

    def plan_financial(self):
        manifest = self.manifest()
        manifest["financial"] = [dict(order=1, section="19", file="financial/chunks/19-financial-proposal-and-commercial-terms.md",
                                      status="Pending", include=True)]
        (self.root / "internal" / "manifest.json").write_text(json.dumps(manifest, indent=2), encoding="utf-8")

    def write_deck(self, texts):
        deck = self.base / "deck.pptx"
        with zipfile.ZipFile(DEFAULT_TEMPLATE) as src, zipfile.ZipFile(deck, "w") as out:
            for name in src.namelist():
                data = src.read(name)
                if re.fullmatch(r"ppt/(slides/slide|notesSlides/notesSlide)\d+\.xml", name):
                    xml = data.decode("utf-8")
                    xml = re.sub(r"<a:t>[^<]*</a:t>", "<a:t>Clear headline</a:t>", xml)
                    if name == "ppt/slides/slide1.xml":
                        xml = xml.replace("<a:t>Clear headline</a:t>", "<a:t>" + texts + "</a:t>", 1)
                    data = xml.encode("utf-8")
                out.writestr(name, data)
        return deck


class DeckTest(DeckFixture):
    def test_outline_missingOrStaleMerge_refuses(self):
        with self.assertRaisesRegex(ValueError, "Run merge_proposal.py"):
            outline(self.root, "technical")
        merge(self.root, self.manifest(), "technical")
        chunk = self.root / "technical" / "chunks" / "05-scope-of-work-and-deliverables.md"
        chunk.write_text(chunk.read_text(encoding="utf-8") + "\nChanged.\n", encoding="utf-8")
        with self.assertRaisesRegex(ValueError, "older than its chunks"):
            outline(self.root, "technical")
        with self.assertRaisesRegex(ValueError, "plans no financial"):
            outline(self.root, "financial")

    def test_outline_currentMerge_plansSlidesWithStatusAndContent(self):
        merge(self.root, self.manifest(), "technical")
        out = outline(self.root, "technical")
        text = out.read_text(encoding="utf-8")
        self.assertEqual(self.root / "internal" / "technical-deck-outline.md", out)
        self.assertIn("| 3 | The business problem | six-cards | 4 | 4.2 | Check: section 4 needs a decision |", text)
        self.assertIn("| 1 | Cover | cover | 1 | 1.1, 1.2 | Skip: no drafted content in these sections |", text)
        self.assertIn("Staff re-enter every request by hand", text)
        self.assertIn("Row: PRB-001 Manual entry | Two days per request", text)
        self.assertIn("default anonymized template", text)
        self.assertIn("| 4 | Objectives and success measures | table | 5 | 4.3 | Skip: no drafted content in these sections |", text)
        self.assertIn("| 5 | Scope | two-columns | 7 | 5.2 | Skip: no drafted content in these sections |", text)
        self.assertNotIn("Row: PRB-001 Manual entry | Two days per request\n  - Row:  |", text)
        sample = self.base / "sample.pptx"
        shutil.copyfile(DEFAULT_TEMPLATE, sample)
        text = outline(self.root, "technical", sample).read_text(encoding="utf-8")
        self.assertIn("sample supplied for this bid `sample.pptx`", text)
        self.assertIn("| Map to the sample |", text)
        with self.assertRaisesRegex(ValueError, "not a .pptx"):
            outline(self.root, "technical", self.base / "sow.md")

    def test_defaultTemplate_holdsOnlyPlaceholdersAndFlagsUnfilledUse(self):
        with zipfile.ZipFile(DEFAULT_TEMPLATE) as archive:
            slides = [n for n in archive.namelist() if re.fullmatch(r"ppt/slides/slide\d+\.xml", n)]
            self.assertEqual(len(PATTERNS), len(slides))
            core = archive.read("docProps/core.xml").decode("utf-8")
            self.assertNotRegex(core, r"<dc:creator>[^<]+|<cp:lastModifiedBy>[^<]+")
        for where, text in deck_text(DEFAULT_TEMPLATE):
            if not where.endswith("notes"):
                rest = re.sub(r"\[[^\]]*\]|\{service-provider\}|[•/\s\d]", "", text)
                self.assertTrue(not rest or text in LABELS, (where, text))
        findings = check(self.root, DEFAULT_TEMPLATE, "technical")
        self.assertTrue(any("placeholder {service-provider}" in f for f in findings))
        self.assertTrue(any("template guidance" in f for f in findings))

    def test_check_builtDeck_reportsEachProblem(self):
        deck = self.write_deck("Fee SAR 1,000 per month, see internal/open-items.md and Q-005 for Acme Ltd [Client] "
                               "[NEEDS CLARIFICATION Q-006: Which sites?]")
        findings = "\n".join(check(self.root, deck, "technical", ["Acme"]))
        for expected in ("amount with a currency", "names an internal file", "Q-005 was never sent", "names 'Acme'",
                         "placeholder [Client]", "clarification marker"):
            self.assertIn(expected, findings)
        with self.assertRaisesRegex(ValueError, "plans no financial"):
            check(self.root, deck, "financial")
        self.plan_financial()
        self.assertNotIn("amount with a currency", "\n".join(check(self.root, deck, "financial")))
        clean = self.write_deck("Staff answer requests the same day")
        self.assertEqual([], check(self.root, clean, "technical", ["Acme"]))

    def test_check_packageParts_reportsNamesCommentsAndPreservedRuns(self):
        deck = self.write_deck("See reference [1] for the plan, [00] days to go live")
        hidden = self.base / "hidden.pptx"
        with zipfile.ZipFile(deck) as src, zipfile.ZipFile(hidden, "w") as out:
            for name in src.namelist():
                data = src.read(name)
                if name == "docProps/core.xml":
                    data = data.decode("utf-8").replace("<dc:creator></dc:creator>", "<dc:creator>Acme Ltd</dc:creator>").replace("<dc:creator/>", "<dc:creator>Acme Ltd</dc:creator>").encode("utf-8")
                if name == "ppt/slides/slide2.xml":
                    xml = data.decode("utf-8")
                    xml = xml.replace("<a:t>Clear headline</a:t>", '<a:t xml:space="preserve">Fee USD 2,500 monthly</a:t>', 1)
                    data = re.sub(r"<p:cNvPr ", '<p:cNvPr descr="Acme logo" ', xml, count=1).encode("utf-8")
                out.writestr(name, data)
            book = io.BytesIO()
            with zipfile.ZipFile(book, "w") as workbook:
                workbook.writestr("xl/sharedStrings.xml", "<sst><si><t>Acme revenue</t></si></sst>")
            out.writestr("ppt/embeddings/Microsoft_Excel_Worksheet1.xlsx", book.getvalue())
            out.writestr("ppt/comments/comment1.xml", "<p:cmLst xmlns:p=\"x\"><p:cm><p:text>Check with Acme</p:text></p:cm></p:cmLst>")
        findings = check(self.root, hidden, "technical", ["Acme"])
        joined = "\n".join(findings)
        self.assertIn("docProps/core.xml: names 'Acme'", joined)
        self.assertIn("ppt/comments/comment1.xml: review comments left", joined)
        self.assertIn("slide 2: amount with a currency (USD 2,500)", joined)
        self.assertNotIn("[1]", joined)
        self.assertIn("slide 1: placeholder [00] left from the template.", joined)
        self.assertIn("ppt/slides/slide2.xml object names and alt text: names 'Acme'", joined)
        self.assertIn("ppt/embeddings/Microsoft_Excel_Worksheet1.xlsx: names 'Acme'", joined)

    def test_summary_draftedText_keepsSentencesRowsAndOrder(self):
        points = summary(["**In scope**", "", "**Portal for a utility, 2024.**", "", "Built in five months",
                          "| Area | Note |", "| --- | --- |", "| Only one cell filled | |", "| | |", "and it handles most requests."])
        self.assertEqual(["Portal for a utility, 2024.", "Built in five months", "and it handles most requests.",
                          "Table: Area | Note", "Row: Only one cell filled | "], points)

    def test_check_damagedOrNamedWorkbook_reported(self):
        deck = self.write_deck("Staff answer requests the same day")
        bad = self.base / "bad.pptx"
        with zipfile.ZipFile(deck) as src, zipfile.ZipFile(bad, "w") as out:
            for name in src.namelist():
                out.writestr(name, src.read(name))
            book = io.BytesIO()
            with zipfile.ZipFile(book, "w") as workbook:
                workbook.writestr("xl/workbook.xml", '<workbook><sheets><sheet name="Acme figures"/></sheets></workbook>')
            out.writestr("ppt/embeddings/a.xlsx", book.getvalue())
            out.writestr("ppt/embeddings/b.xlsx", b"not a workbook")
        joined = "\n".join(check(self.root, bad, "technical", ["Acme"]))
        self.assertIn("ppt/embeddings/a.xlsx: names 'Acme'", joined)
        self.assertIn("ppt/embeddings/b.xlsx: embedded workbook cannot be read", joined)

    def test_check_sentQuestion_allowedInDeck(self):
        register = self.root / "open-items.md"
        register.write_text(register.read_text(encoding="utf-8") +
                            "| Q-005 | Scope & Requirements | Which sites? | SoW clause 2 | Pending | - | 5.2 | "
                            "Round 1, 2026-12-18, email to the product owner | Sent |\n", encoding="utf-8")
        deck = self.write_deck("Site list follows Q-005")
        self.assertEqual([], check(self.root, deck, "technical"))

    def test_check_reorderedSlides_reportsDeckPosition(self):
        deck = self.write_deck("[Client]")
        moved = self.base / "moved.pptx"
        with zipfile.ZipFile(deck) as src, zipfile.ZipFile(moved, "w") as out:
            for name in src.namelist():
                data = src.read(name)
                if name == "ppt/presentation.xml":
                    xml = data.decode("utf-8")
                    ids = re.findall(r"<p:sldId\b[^>]*/>", xml)
                    block = "".join(ids)
                    xml = xml.replace(block, "".join(reversed(ids)))
                    data = xml.encode("utf-8")
                out.writestr(name, data)
        findings = check(self.root, moved, "technical")
        self.assertEqual([f"slide {len(PATTERNS)}: placeholder [Client] left from the template."], findings)

    def test_outline_citedSectionWithMarker_marksSlideCheck(self):
        chunk = self.root / "technical" / "chunks" / "05-scope-of-work-and-deliverables.md"
        text = chunk.read_text(encoding="utf-8")
        start, end = text.index("## 5.2"), text.index("## 5.3")
        chunk.write_text(text[:start] + "## 5.2 In Scope and Out of Scope\n\nThe service desk portal is in scope. "
                         "[NEEDS CLARIFICATION Q-002: Which sites are in scope?]\n\n" + text[end:],
                         encoding="utf-8")
        merge(self.root, self.manifest(), "technical")
        text = outline(self.root, "technical").read_text(encoding="utf-8")
        self.assertIn("| 5 | Scope | two-columns | 7 | 5.2 | Check: unresolved marker in 5.2 |", text)

    def test_check_eachAmountAndInternalIds_reportedSeparately(self):
        deck = self.write_deck("Fee SAR 1,000 per month and USD 5k setup under SRC-002 for REQ-004 and REQ-P-004-001")
        findings = "\n".join(check(self.root, deck, "technical"))
        for expected in ("(SAR 1,000)", "(USD 5k)", "internal ID SRC-002", "internal ID REQ-004", "internal ID REQ-P-004-001"):
            self.assertIn(expected, findings)
        self.plan_financial()
        self.assertIn("internal ID SRC-002", "\n".join(check(self.root, deck, "financial")))

    def test_check_lowercaseAndSpacedIds_reportedWithoutOrdinaryWords(self):
        deck = self.write_deck("Sources src-002 and SRC 003 and req-p-004-001 but not the tender REQ 001 or a prerequisite")
        findings = "\n".join(check(self.root, deck, "technical"))
        for expected in ("internal ID src-002", "internal ID SRC 003", "internal ID req-p-004-001"):
            self.assertIn(expected, findings)
        self.assertNotIn("REQ 001", findings)
        self.assertNotIn("prerequisite", findings)

    def test_check_enDashIds_reportedLikeHyphens(self):
        deck = self.write_deck("See Q\u2013005, SRC\u2013002, req\u2013004 and d\u2013004 on D\u2013Day, pages 10\u201312")
        findings = "\n".join(check(self.root, deck, "technical"))
        for expected in ("Q-005 was never sent", "internal ID SRC\u2013002", "internal ID req\u2013004",
                         "internal decision or check ID d\u2013004"):
            self.assertIn(expected, findings)
        self.assertNotIn("D\u2013Day", findings)
        self.assertNotIn("10\u201312", findings)

    def test_check_lowercaseDecisionId_reported(self):
        deck = self.write_deck("Agreed in d-004 and chk-012 before the D-Day review")
        findings = "\n".join(check(self.root, deck, "technical"))
        self.assertIn("internal decision or check ID chk-012", findings)
        self.assertIn("internal decision or check ID d-004", findings)
        self.assertNotIn("D-Day", findings)

    def test_review_commitmentNotInMerge_listedWithoutFailing(self):
        merge(self.root, self.manifest(), "technical")
        deck = self.write_deck("Zero downtime guaranteed for every service")
        notes = review(self.root, deck, "technical")
        self.assertTrue(any('"Zero downtime" is a commitment not made in' in n for n in notes), notes)
        self.assertTrue(any('"guaranteed" is a commitment' in n for n in notes), notes)
        self.assertEqual([], check(self.root, deck, "technical"))
        clean = self.write_deck("Staff answer requests the same day")
        self.assertFalse(any("commitment" in n for n in review(self.root, clean, "technical")))

    def test_check_nameTwiceOnOneSlide_reportedOnce(self):
        deck = self.base / "twice.pptx"
        with zipfile.ZipFile(self.write_deck("Acme portal")) as src, zipfile.ZipFile(deck, "w") as out:
            for name in src.namelist():
                data = src.read(name)
                if name == "ppt/slides/slide1.xml":
                    data = data.decode("utf-8").replace("<a:t>Clear headline</a:t>", "<a:t>Acme team</a:t>", 1).encode("utf-8")
                out.writestr(name, data)
        findings = check(self.root, deck, "technical", ["Acme"])
        self.assertEqual(1, findings.count("slide 1: names 'Acme'. Remove names carried over from a sample or another bid."))

    def test_check_unreadableDeck_namesTheFile(self):
        bad = self.base / "broken.pptx"
        bad.write_bytes(b"not a zip")
        with self.assertRaisesRegex(ValueError, "broken.pptx"):
            check(self.root, bad, "technical")
        (self.root / "internal" / "manifest.json").write_text("", encoding="utf-8")
        with self.assertRaisesRegex(ValueError, r"manifest\.json is not valid JSON"):
            check(self.root, self.write_deck("Clear"), "technical")

    def test_outline_sample_listsItsSlidesAndRecordsFullHashes(self):
        merge(self.root, self.manifest(), "technical")
        sample = self.base / "sample.pptx"
        shutil.copyfile(DEFAULT_TEMPLATE, sample)
        text = outline(self.root, "technical", sample).read_text(encoding="utf-8")
        self.assertIn("| Sample slide | Layout | First text |", text)
        self.assertEqual(len(PATTERNS), len(re.findall(r"(?m)^\| \d+ \| [^|]+ \| [^|]+ \|$", text)))
        self.assertNotIn("Pattern slides in the default template", text)
        self.assertRegex(text, r"SHA-256 `[0-9a-f]{64}`, baseline")
        self.assertRegex(text, r"sample\.pptx`, SHA-256 `[0-9a-f]{64}`")
        fake = self.base / "fake.pptx"
        fake.write_bytes(b"plain text, not a deck")
        with self.assertRaisesRegex(ValueError, "Cannot read fake.pptx"):
            outline(self.root, "technical", fake)
        cmd = [sys.executable, "-B", "-X", "utf8", str(SCRIPTS / "deck.py"), "outline", str(self.root), "--audience",
               "technical", "--template", str(fake)]
        result = subprocess.run(cmd, capture_output=True, encoding="utf-8")
        self.assertEqual(2, result.returncode)
        self.assertIn("fake.pptx", result.stderr)

    def test_cli_checkExitCodes(self):
        deck = self.write_deck("Staff answer requests the same day")
        cmd = [sys.executable, "-B", "-X", "utf8", str(SCRIPTS / "deck.py"), "check", str(self.root), str(deck), "--audience", "technical"]
        self.assertEqual(0, subprocess.run(cmd, capture_output=True, encoding="utf-8").returncode)
        cmd[4] = str(DEFAULT_TEMPLATE)
        self.assertEqual(1, subprocess.run(cmd, capture_output=True, encoding="utf-8").returncode)
        cmd[4] = str(self.base / "missing.pptx")
        self.assertEqual(2, subprocess.run(cmd, capture_output=True, encoding="utf-8").returncode)


    def test_check_staleMergeOrOutline_reported(self):
        merge(self.root, self.manifest(), "technical")
        outline(self.root, "technical")
        deck = self.write_deck("Staff answer requests the same day")
        self.assertEqual([], check(self.root, deck, "technical"))
        chunk = self.root / "technical" / "chunks" / "05-scope-of-work-and-deliverables.md"
        chunk.write_text(chunk.read_text(encoding="utf-8") + "\nChanged.\n", encoding="utf-8")
        findings = check(self.root, deck, "technical")
        self.assertEqual(1, len(findings), findings)
        self.assertIn("is older than its chunks", findings[0])
        merge(self.root, self.manifest(), "technical")
        findings = check(self.root, deck, "technical")
        self.assertEqual(1, len(findings), findings)
        self.assertIn("planned from another version of the proposal", findings[0])
        outline(self.root, "technical")
        self.assertEqual([], check(self.root, deck, "technical"))
        sample = self.base / "sample.pptx"
        shutil.copyfile(DEFAULT_TEMPLATE, sample)
        outline(self.root, "technical", sample)
        with zipfile.ZipFile(sample, "a") as archive:
            archive.writestr("customXml/changed.xml", "<changed/>")
        self.assertEqual([], check(self.root, deck, "technical"))
        self.assertIn("another version of the template", "\n".join(check(self.root, deck, "technical", template=sample)))

    def test_check_decisionIdsAndFiller_reported(self):
        deck = self.write_deck("Quality follows D-003 and CHK-004, Lorem ipsum, on D-Day with internal/external teams")
        findings = "\n".join(check(self.root, deck, "technical"))
        for expected in ("internal decision or check ID D-003", "internal decision or check ID CHK-004", "placeholder Lorem ipsum"):
            self.assertIn(expected, findings)
        self.assertNotIn("D-Day", findings)
        self.assertNotIn("internal file", findings)

    def test_review_figuresMissingFromMergeOrRepeated_listedWithoutFailing(self):
        merge(self.root, self.manifest(), "technical")
        deck = self.base / "figures.pptx"
        with zipfile.ZipFile(self.write_deck("99.9% uptime and two days per request")) as src, zipfile.ZipFile(deck, "w") as out:
            for name in src.namelist():
                data = src.read(name)
                if re.fullmatch(r"ppt/slides/slide[1-3]\.xml", name):
                    data = data.decode("utf-8").replace("<a:t>Clear headline</a:t>", "<a:t>Go live in 12 weeks</a:t>", 1).encode("utf-8")
                out.writestr(name, data)
        notes = "\n".join(review(self.root, deck, "technical"))
        self.assertIn('slide 1: "99.9%" is not in', notes)
        self.assertIn('"12 weeks" appears on 3 slides', notes)
        self.assertEqual([], check(self.root, deck, "technical"))

    def test_plan_putsDeliveryAndCutoverBeforeWhyUs(self):
        names = [name for name, _, _ in PLAN["technical"]]
        self.assertLess(names.index("Cutover and service transition"), names.index("Timeline and milestones"))
        self.assertEqual("Why us", names[-1])

    def test_cli_missingDeckAndArabicNames_readableErrors(self):
        cmd = [sys.executable, "-B", str(SCRIPTS / "deck.py"), "check", str(self.root), str(self.base / "عرض فني.pptx"),
               "--audience", "technical"]
        result = subprocess.run(cmd, capture_output=True)
        stderr = result.stderr.decode("utf-8")
        self.assertEqual(2, result.returncode)
        self.assertIn("Deck not found", stderr)
        self.assertIn("عرض فني.pptx", stderr)
        self.assertNotIn("\\u", stderr)


class DeckBuildTest(DeckFixture):
    def ready(self, extra=""):
        if extra:
            chunk = self.root / "technical" / "chunks" / "04-understanding-of-the-project-and-requirements.md"
            text = chunk.read_text(encoding="utf-8")
            chunk.write_text(text.replace("which delays answers.\n", "which delays answers. " + extra + "\n", 1), encoding="utf-8")
        self.set_status("4", "Draft")
        merge(self.root, self.manifest(), "technical")
        return outline(self.root, "technical")

    def test_build_cleanProposal_writesDeckThatPassesCheck(self):
        self.ready()
        target, count, skipped, notices = build(self.root, "technical")
        self.assertEqual("TECHNICAL-service-desk-v0.1-DECK.pptx", target.name)
        self.assertEqual(self.root, target.parent)
        self.assertGreaterEqual(count, 1)
        self.assertTrue(any("Skip:" in s for s in skipped))
        self.assertEqual([], check(self.root, target, "technical"))
        with zipfile.ZipFile(target) as deck:
            names = deck.namelist()
            self.assertEqual("[Content_Types].xml", names[0])
            slides = [n for n in names if re.fullmatch(r"ppt/slides/slide\d+\.xml", n)]
            self.assertEqual(count, len(slides))
            for name in names:
                if name.endswith((".xml", ".rels")):
                    ElementTree.fromstring(deck.read(name))
            text = deck_text(target)
        self.assertIn("Staff re-enter every request by hand", " ".join(t for _, t in text))
        self.assertNotRegex(" ".join(t for _, t in text), r"\[(?:Card heading|One sentence)")

    def test_build_notes_citeSectionsWithoutOpenQuestions(self):
        self.ready()
        target, *_ = build(self.root, "technical")
        with zipfile.ZipFile(target) as deck:
            notes = [deck.read(n).decode("utf-8") for n in deck.namelist() if n.startswith("ppt/notesSlides/notesSlide")]
        self.assertTrue(notes)
        joined = " ".join(notes)
        self.assertIn("Proposal sections: 4.2", joined)
        self.assertNotRegex(joined, r"NEEDS CLARIFICATION|Q-\d|internal/|Check:")

    def test_build_missingOrStaleOutline_refuses(self):
        self.set_status("4", "Draft")
        merge(self.root, self.manifest(), "technical")
        with self.assertRaisesRegex(ValueError, "Run deck.py outline"):
            build(self.root, "technical")
        outline(self.root, "technical")
        chunk = self.root / "technical" / "chunks" / "05-scope-of-work-and-deliverables.md"
        chunk.write_text(chunk.read_text(encoding="utf-8") + "\nChanged.\n", encoding="utf-8")
        with self.assertRaisesRegex(ValueError, "older than its chunks"):
            build(self.root, "technical")
        merge(self.root, self.manifest(), "technical")
        with self.assertRaisesRegex(ValueError, "planned from another version of the proposal"):
            build(self.root, "technical")
        with self.assertRaisesRegex(ValueError, "plans no financial"):
            build(self.root, "financial")

    def test_build_existingOutput_refusesWithoutForce(self):
        self.ready()
        target, *_ = build(self.root, "technical")
        with self.assertRaisesRegex(ValueError, "Use --force"):
            build(self.root, "technical")
        self.assertEqual(target, build(self.root, "technical", force=True)[0])
        with self.assertRaisesRegex(ValueError, "pptx name"):
            build(self.root, "technical", out=self.base / "deck.pdf")
        custom = build(self.root, "technical", out=self.base / "out" / "custom.pptx")[0]
        self.assertTrue(custom.is_file())

    def test_build_noReadySlide_refuses(self):
        merge(self.root, self.manifest(), "technical")
        outline(self.root, "technical")
        with self.assertRaisesRegex(ValueError, "No slide in internal/technical-deck-outline.md is Ready"):
            build(self.root, "technical")

    def test_build_technicalPointWithAmount_leftOutWithNotice(self):
        self.ready("The current service costs SAR 40,000 a year.")
        target, _, _, notices = build(self.root, "technical")
        self.assertTrue(any("currency amount" in n for n in notices), notices)
        self.assertNotIn("SAR", " ".join(t for _, t in deck_text(target)))
        self.assertEqual([], [f for f in check(self.root, target, "technical") if "currency" in f])

    def test_build_openQuestionInReadySlide_leftOutWithNotice(self):
        plan = self.ready("[NEEDS CLARIFICATION Q-007: Which sites are in scope?]")
        text = plan.read_text(encoding="utf-8")
        plan.write_text(re.sub(r"\| Check: [^|]*\|$", "| Ready |", text, flags=re.M), encoding="utf-8")
        target, _, _, notices = build(self.root, "technical")
        self.assertTrue(any("left out open questions from 4.2" in n for n in notices), notices)
        self.assertNotRegex(" ".join(t for _, t in deck_text(target)), r"NEEDS CLARIFICATION|Q-007")

    def test_build_sampleTemplate_needsMappingThenUsesItsLayouts(self):
        self.set_status("4", "Draft")
        merge(self.root, self.manifest(), "technical")
        sample = self.base / "sample.pptx"
        shutil.copyfile(DEFAULT_TEMPLATE, sample)
        plan = outline(self.root, "technical", sample)
        with self.assertRaisesRegex(ValueError, "Pass it with --template"):
            build(self.root, "technical")
        with self.assertRaisesRegex(ValueError, "Record in the Template slide column"):
            build(self.root, "technical", sample)
        other = self.base / "other.pptx"
        shutil.copyfile(DEFAULT_TEMPLATE, other)
        with self.assertRaisesRegex(ValueError, "not other.pptx"):
            build(self.root, "technical", other)
        text = plan.read_text(encoding="utf-8")
        plan.write_text(re.sub(r"\| Map to the sample \|", "| 2 |", text), encoding="utf-8")
        target, count, _, _ = build(self.root, "technical", sample)
        self.assertEqual([], check(self.root, target, "technical", template=sample))
        with zipfile.ZipFile(target) as deck:
            first = deck.read("ppt/slides/slide1.xml").decode("utf-8")
            rels = deck.read("ppt/slides/_rels/slide1.xml.rels").decode("utf-8")
        self.assertIn("<p:bg>", first)
        self.assertIn('<p:ph type="title"/>', first)
        self.assertIn("slideLayout", rels)

    def put(self, number, body):
        chunk = next((self.root / "technical" / "chunks").glob(f"{int(number.split('.')[0]):02d}-*.md"))
        text = chunk.read_text(encoding="utf-8")
        start = text.index(f"## {number} ")
        heading = text[start:text.index("\n", start)]
        following = text.find("\n## ", start + 3)
        rest = "" if following < 0 else text[following + 1:]
        chunk.write_text(text[:start] + heading + "\n\n" + body + "\n\n" + rest, encoding="utf-8")

    def slide_texts(self, target):
        found = {}
        for where, text in deck_text(target):
            found.setdefault(where, []).append(text)
        return {k: " ".join(v) for k, v in found.items()}

    def test_fit_longText_showsWholeUnitsOrNothing(self):
        from deck_build import fit
        text = "Affected accounts and revenue at risk shown for 100% of Sev1 and Sev2 incidents on mapped services (proposed)"
        self.assertEqual("", fit(text, 12700 * 300, 1500, 2))
        self.assertEqual(text, fit(text, 12700 * 900, 1500, 2))
        two = "Agents read every incident note. They answer within 5 minutes (proposed) on every shift."
        self.assertEqual("Agents read every incident note.", fit(two, 12700 * 260, 1500, 1))
        self.assertEqual("Status: Open", fit("Status: Open; the client replies by 2027-01-10", 12700 * 130, 1500, 1))
        for width in range(40, 900, 20):
            value = fit(text + " " + two, 12700 * width, 1500, 2)
            self.assertNotRegex(value, r"\.\.\.|\u2026")
            self.assertTrue(value == "" or value.endswith((".", ")")), value)

    def test_sentences_labelOrIdRange_staysWithItsSentence(self):
        from deck import sentences, units
        text = ("The pilot runs 12 weeks (proposed). It covers SCOPE-10 to SCOPE-12 (see 5.2. and 5.3). "
                "The desk shrinks by 40%. (proposed: the owner confirms) Staff use e.g. the portal.")
        self.assertEqual(["The pilot runs 12 weeks (proposed).", "It covers SCOPE-10 to SCOPE-12 (see 5.2. and 5.3).",
                          "The desk shrinks by 40%. (proposed: the owner confirms) Staff use e.g. the portal."], sentences(text))
        self.assertEqual([("Target 30%; (proposed) for every shift", " ")], units("Target 30%; (proposed) for every shift"))
        self.assertEqual([("Target 30% (proposed)", "; "), ("reviewed weekly", " ")], units("Target 30% (proposed); reviewed weekly"))

    def test_summary_longCellWithFigureOrLabel_keepsCellsWhole(self):
        cell = "Agent findings match or improve on people's in the agreed share of cases (proposed: 80%), and timing is measured"
        points = summary(["| Check | Pass condition |", "| --- | --- |", f"| AT-002 | {cell} |",
                          "| AT-003 | " + "word " * 14 + "within 30 minutes |", "| AT-004 | Status | x | y | Open (14.1) |"])
        self.assertIn(f"Row: AT-002 | {cell}", points)
        self.assertIn("Row: AT-003 | " + "word " * 14 + "within 30 minutes", points)
        self.assertIn("Row: AT-004 | Status | x | y | Open (14.1)", points)
        self.assertFalse(any("..." in p for p in points), points)

    def test_build_cellsWithProposedFiguresOrOpenStatus_keptWholeOrLeftOutWithNotice(self):
        target = ("Affected accounts and revenue at risk shown for 100% of Sev1 and Sev2 incidents on services with a "
                  "CRM account mapping and a named owner (proposed)")
        self.put("4.3", "| Objective ID and objective | Problems addressed | Baseline | Target | Status |\n"
                        "| --- | --- | --- | --- | --- |\n"
                        f"| OBJ-001 Show customer impact | PRB-001 | Not measured today | {target} | Agreed |\n"
                        "| OBJ-002 Restore service sooner | PRB-001 | Measured in Phase 0 | 30% faster (proposed) | Open (14.1) |\n"
                        "| OBJ-003 Keep the desk small | PRB-001 | Two people per shift | " + "and every shift stays small " * 15 +
                        "by 40% | Agreed |\n")
        self.ready()
        target_deck, _, _, notices = build(self.root, "technical")
        texts = self.slide_texts(target_deck)
        objectives = next(v for v in texts.values() if "OBJECTIVE ID AND OBJECTIVE" in v)
        self.assertRegex(objectives, r"100% of Sev1[^|]*\(proposed\)")
        self.assertIn("Restore service sooner Measured in Phase 0 30% faster (proposed) Open (14.1)", objectives)
        self.assertNotIn("Keep the desk small", objectives)
        joined = "\n".join(notices)
        self.assertRegex(joined, r"Objectives and success measures \(slide \d\): left out 1 point\(s\) or part\(s\) that do not fit whole")
        self.assertIn('"OBJ-003 Keep the desk small; PRB-001; Two people..."', joined)
        self.assertIn("The full text is in section 4.3.", joined)
        self.assertNotIn("40%", " ".join(texts.values()))
        self.assertFalse(any(re.search(r"\.\.\.|\u2026", t) for w, t in deck_text(target_deck) if not w.endswith("notes")))
        self.assertEqual([], check(self.root, target_deck, "technical"))
        notes = review(self.root, target_deck, "technical")
        self.assertFalse(any("is Open in" in n for n in notes), notes)

    def test_check_slideDropsProposedLabel_failsAndOpenRowListed(self):
        self.put("4.3", "| Objective ID and objective | Problems addressed | Baseline | Target |\n| --- | --- | --- | --- |\n"
                        "| OBJ-001 Show impact | PRB-001 | None | Shown for 100% of Sev1 incidents (proposed) |\n"
                        "| OBJ-002 Work cases | PRB-001 | None | Agents work 100% of L1 cases; the desk shrinks |\n"
                        "| Platform availability | PRB-001 | Open (14.1) | At most 45 minutes a month |\n")
        self.ready()
        deck = self.base / "labels.pptx"
        with zipfile.ZipFile(self.write_deck("Shown for 100% of Sev1 incidents")) as src, zipfile.ZipFile(deck, "w") as out:
            for name in src.namelist():
                data = src.read(name)
                if name == "ppt/slides/slide7.xml":
                    xml = data.decode("utf-8")
                    rows = re.findall(r"<a:tr\b.*?</a:tr>", xml, re.S)
                    cells = re.findall(r"<a:tc\b.*?</a:tc>", rows[1], re.S)
                    fill = lambda cell, text: re.sub(r"<a:t>[^<]*</a:t>", f"<a:t>{text}</a:t>", cell, count=1)
                    row = rows[1].replace(cells[0], fill(cells[0], "Platform availability")).replace(cells[1], fill(cells[1], "At most 45 minutes a month"))
                    data = xml.replace(rows[1], row).encode("utf-8")
                if name == "ppt/slides/slide17.xml":
                    data = data.decode("utf-8").replace("<a:t>Clear headline</a:t>", "<a:t>Agents work 100% of L1 cases</a:t>", 1).encode("utf-8")
                if name == "ppt/slides/slide33.xml":
                    data = data.decode("utf-8").replace("<a:t>Clear headline</a:t>", "<a:t>Sev1 shown for 100% of incidents (proposed)</a:t>", 1).encode("utf-8")
                if name == "ppt/slides/slide4.xml":
                    data = data.decode("utf-8").replace("<a:t>Clear headline</a:t>", "<a:t>\u2022 Platform availability: At most 45 minutes a month</a:t>", 1).encode("utf-8")
                out.writestr(name, data)
        findings = check(self.root, deck, "technical")
        self.assertTrue(any(f.startswith('slide 1: "100%" is marked proposed') for f in findings), findings)
        self.assertFalse(any(f.startswith(("slide 6:", "slide 7:")) for f in findings), findings)
        notes = review(self.root, deck, "technical")
        self.assertTrue(any(n.startswith('slide 5: the row "Platform availability" is Open in') for n in notes), notes)
        self.assertTrue(any(n.startswith('slide 4: the row "Platform availability: At most') for n in notes), notes)

    def test_check_internalIdInFileProperties_fails(self):
        self.ready()
        deck = self.base / "props.pptx"
        with zipfile.ZipFile(self.write_deck("Staff answer requests the same day")) as src, zipfile.ZipFile(deck, "w") as out:
            for name in src.namelist():
                data = src.read(name)
                if name == "docProps/core.xml":
                    data = data.decode("utf-8").replace("</cp:coreProperties>", "<dc:subject>see d\u2013004</dc:subject></cp:coreProperties>").encode("utf-8")
                out.writestr(name, data)
        findings = check(self.root, deck, "technical")
        self.assertTrue(any(f.startswith("docProps/core.xml: internal ID d\u2013004") for f in findings), findings)

    def test_check_slideTextCutOrDangling_fails(self):
        self.ready()
        for text, message in (("Agents read every incident note and...", "ends with an ellipsis"),
                              ("Agents read every incident note \u2026", "ends with an ellipsis"),
                              ("Agents read every incident note and", "stops mid-sentence"),
                              ("Staff answer requests for the", "stops mid-sentence")):
            with self.subTest(text=text):
                findings = check(self.root, self.write_deck(text), "technical")
                self.assertTrue(any(f.startswith("slide 1:") and message in f for f in findings), findings)
        self.assertFalse(any("mid-sentence" in f or "ellipsis" in f
                             for f in check(self.root, self.write_deck("Staff answer requests the same day"), "technical")))

    def test_build_checkSlideWithMarker_buildsOtherPointsWithNotice(self):
        chunk = self.root / "technical" / "chunks" / "04-understanding-of-the-project-and-requirements.md"
        chunk.write_text(chunk.read_text(encoding="utf-8").replace(
            "| PRB-001 Manual entry | Two days per request |\n",
            "| PRB-001 Manual entry | Two days per request |\n| PRB-002 Lost requests | Volume not stated, "
            "[NEEDS CLARIFICATION Q-007: How many requests are lost each month?] |\n"), encoding="utf-8")
        plan = self.ready()
        self.assertIn("| 3 | The business problem | six-cards | 4 | 4.2 | Check: unresolved marker in 4.2 |", plan.read_text(encoding="utf-8"))
        target, _, skipped, notices = build(self.root, "technical")
        joined = " ".join(t for _, t in deck_text(target))
        self.assertIn("Manual entry", joined)
        self.assertNotRegex(joined, r"Lost requests|NEEDS|Q-007")
        self.assertTrue(any("The business problem: left out open questions from 4.2" in n for n in notices), notices)
        self.assertFalse(any("The business problem" in s for s in skipped), skipped)

    def test_build_checkSlideAwaitingDecisionOrOnlyOpenPoints_leftOut(self):
        self.put("5.2", "[NEEDS CLARIFICATION Q-008: Which sites are in scope?]")
        self.set_status("4", "Draft")
        self.set_status("13", "Needs decision")
        self.put("13.2", "| Check | Pass condition |\n| --- | --- |\n| AT-001 | Every request shows its status |")
        merge(self.root, self.manifest(), "technical")
        outline(self.root, "technical")
        _, _, skipped, _ = build(self.root, "technical")
        self.assertIn("5. Scope (no content left)", skipped)
        self.assertTrue(any(s.startswith("13. Acceptance (Check: section 13 needs a decision") for s in skipped), skipped)

    def test_build_summarySlideShows31_coverUsesIdentityInstead(self):
        outcome = "Staff stop re-keying requests, so answers reach applicants the same day."
        self.put("3.1", outcome + " Applicants see the status of each request online at any hour. Team leads see the queue "
                 "for each team every morning and move work between teams. Requests that need a manager reach one within the "
                 "same shift. Staff keep one record of each request from the first contact to the answer. Every change to a "
                 "request is kept in its history, so a supervisor can see who changed it and why.")
        self.put("1.1", "| Field | Value |\n| --- | --- |\n| Title | Service Desk: request tracking for applicants |\n"
                        "| Client | Client |")
        self.ready()
        target, *_ = build(self.root, "technical")
        texts = self.slide_texts(target)
        self.assertNotIn("Staff stop re-keying requests", texts["slide 1"])
        self.assertIn("Request tracking for applicants", texts["slide 1"])
        self.assertEqual(1, sum("Staff stop re-keying requests" in v for k, v in texts.items() if not k.endswith("notes")))
        self.put("1.1", "| Field | Value |\n| --- | --- |\n| Project | Service Desk |")
        merge(self.root, self.manifest(), "technical")
        outline(self.root, "technical")
        texts = self.slide_texts(build(self.root, "technical", force=True)[0])
        self.assertNotIn("Staff stop re-keying requests", texts["slide 1"])
        self.assertNotIn("[One sentence", texts["slide 1"])

    def test_build_keyFigure_keepsLabelWithOneSpace(self):
        self.put("3.1", "The pilot runs for 12 weeks (proposed) and ends with a closure report. Applicants see the status of "
                        "each request online at any hour. Team leads see the queue for each team every morning and move work "
                        "between teams. Requests that need a manager reach one within the same shift. Staff keep one record of "
                        "each request from the first contact to the answer.")
        self.ready()
        target, *_ = build(self.root, "technical")
        shown = [t for w, t in deck_text(target) if not w.endswith("notes")]
        self.assertIn("12 weeks (proposed)", shown)
        self.assertFalse(any("  " in t for t in shown if "12" in t), shown)
        self.assertFalse(any(re.fullmatch(r"\(proposed[^)]*\)", t.strip()) for t in shown), shown)
        self.assertEqual([], check(self.root, target, "technical"))

    def test_build_scopeTables_columnsTitledInScopeAndOutOfScope(self):
        rows = lambda items: "".join(f"| {a} | {b} |\n" for a, b in items)
        self.put("5.2", "**In scope**\n\n| Area | Detail |\n| --- | --- |\n" + rows([
            ("Request intake", "Web form and email intake for every request type in the service catalogue"),
            ("Status tracking", "Applicants see each step of their request and the team that holds it"),
            ("Team queues", "Team leads move requests between queues and see waiting time per team"),
            ("Reports", "Weekly report of volumes, waiting time and answers per team for the service owner")]) +
            "\n**Out of scope**\n\n| Area | Reason |\n| --- | --- |\n" + rows([
            ("Payments", "Fees are collected by the existing finance system and stay there"),
            ("Telephony", "Calls stay on the current contact centre platform during the pilot"),
            ("Data migration", "Closed requests from earlier years stay in the archive and are not moved"),
            ("Field visits", "Inspections are booked by the field team in their own planning tool")]))
        self.ready()
        target, *_ = build(self.root, "technical")
        texts = self.slide_texts(target)
        scope = next(v for v in texts.values() if "Request intake" in v)
        self.assertIn("In scope", scope)
        self.assertIn("Out of scope", scope)
        self.assertIn("Payments: Fees are collected by the existing finance system and stay there", scope)

    def test_build_longTable_continuesOnSecondSlide(self):
        rows = "".join(f"| AT-{n:03d} Check {n} | Replay case {n} | Case {n} passes on the first replay | Test lead |\n" for n in range(1, 10))
        self.put("13.2", "| Acceptance check | Verification | Pass condition | Owner |\n| --- | --- | --- | --- |\n" + rows)
        self.ready()
        target, count, skipped, notices = build(self.root, "technical")
        texts = self.slide_texts(target)
        pages = [v for v in texts.values() if "ACCEPTANCE CHECK" in v]
        self.assertEqual(2, len(pages))
        self.assertIn("Acceptance (continued)", pages[1])
        self.assertTrue(all(f"AT-{n:03d} Check {n}" in " ".join(pages) for n in range(1, 10)))
        self.assertEqual([], check(self.root, target, "technical"))

    def test_build_tableMostlyOpen_leftOutWithNotice(self):
        self.put("13.2", "| Check | Pass condition |\n| --- | --- |\n| AT-001 | Every request shows its status |\n"
                         "| AT-002 | [NEEDS CLARIFICATION Q-011: Which share of cases?] |\n"
                         "| AT-003 | [NEEDS CLARIFICATION Q-012: Which response time?] |\n")
        self.ready()
        _, _, skipped, notices = build(self.root, "technical")
        self.assertIn("13. Acceptance (shows 1 of 3 rows of the 13.2 table; the full text is in section 13.2)", skipped)
        self.assertTrue(any("Acceptance: left out open questions from 13.2" in n for n in notices), notices)

    def test_build_thinSlide_leftOutWithNotice(self):
        self.put("5.2", "Request intake is in scope.")
        self.ready()
        target, _, skipped, _ = build(self.root, "technical")
        self.assertTrue(any(s.startswith("5. Scope (fills ") and "the full text is in section 5.2" in s for s in skipped), skipped)
        self.assertNotIn("Request intake is in scope.", " ".join(t for _, t in deck_text(target)))

    def test_outline_longParagraph_keepsWholeSentences(self):
        long = " ".join(f"Sentence {n} keeps 12 weeks (proposed) for team {n}." for n in range(1, 30))
        self.put("5.2", long)
        self.set_status("4", "Draft")
        merge(self.root, self.manifest(), "technical")
        text = outline(self.root, "technical").read_text(encoding="utf-8")
        self.assertIn(long, text)
        self.assertNotIn("...", text)

    def test_build_serviceProvider_showsTheNameOrKeepsThePlaceholder(self):
        self.ready()
        target, *_ = build(self.root, "technical")
        shown = " ".join(self.shown_texts(target).values())
        self.assertIn("Example Co", shown)
        self.assertNotIn("{service-provider}", shown)
        manifest = self.manifest()
        manifest["service_provider"] = ""
        (self.root / "internal" / "manifest.json").write_text(json.dumps(manifest), encoding="utf-8")
        target, *_ = build(self.root, "technical", force=True)
        self.assertIn("{service-provider}", " ".join(self.shown_texts(target).values()))
        self.assertTrue(any("placeholder {service-provider}" in f for f in check(self.root, target, "technical")))

    def test_cli_buildExitCodes(self):
        cmd = [sys.executable, "-B", "-X", "utf8", str(SCRIPTS / "deck.py"), "build", str(self.root), "--audience", "technical"]
        result = subprocess.run(cmd, capture_output=True, encoding="utf-8")
        self.assertEqual(2, result.returncode)
        self.assertIn("deck.py outline", result.stderr)
        self.ready()
        result = subprocess.run(cmd, capture_output=True, encoding="utf-8")
        self.assertEqual(0, result.returncode, result.stderr)
        self.assertIn("It is a draft", result.stdout)
        self.assertNotIn("\u2014", result.stdout)
        result = subprocess.run(cmd, capture_output=True, encoding="utf-8")
        self.assertEqual(2, result.returncode)
        self.assertIn("--force", result.stderr)
        self.assertEqual(0, subprocess.run(cmd + ["--force"], capture_output=True, encoding="utf-8").returncode)

    def shown_texts(self, target):
        return {k: v for k, v in self.slide_texts(target).items() if not k.endswith("notes")}

    def put_dependencies(self):
        self.put("11.3", "| Milestone | Timing | Prerequisite | Deliverable |\n| --- | --- | --- | --- |\n"
                         "| Qualification complete | T0 + 11 weeks (proposed) | Test copies of each connected tool | DEL-002 |\n"
                         "| Go-live | T0 + 12 weeks (proposed) | Approver roster with backups | DEL-003 |")
        self.put("16.2", "| Dependency | Owner | Needed by | Effect if late |\n| --- | --- | --- | --- |\n"
                         "| Service catalog or owner list | Client operations manager | Before T0 | T0 moves day for day |\n"
                         "| Test copies of each connected tool | Client platform team | T0 + 2 weeks (proposed) | The milestone moves day for day |\n"
                         "| Approver roster with backups | Client operations manager | T0 + 10 weeks (proposed) | Go-live moves day for day |")

    def test_build_cardSlideUnderFillAfterDrops_leftOutWithNotice(self):
        self.put("6.1", "The service is a coordinator agent with specialist agents, each with a clear role and limits.")
        self.put("6.2", "| Capability | User and outcome | Approach |\n| --- | --- | --- |\n"
                        "| Evidence-based investigation | Engineers receive the likely cause with its evidence | Configured per service |\n"
                        "| Known-issue record | Tech leads see how often a confirmed issue returns | Product capability |\n"
                        "| Change review | [NEEDS CLARIFICATION Q-009: Which changes need a review?] | Configured per service |")
        self.ready()
        target, _, skipped, notices = build(self.root, "technical")
        self.assertTrue(any(re.fullmatch(r"7\. Proposed solution \(fills \d+% of its body with 2 card\(s\); the full text is in "
                                         r"sections 6\.1 and 6\.2\)", s) for s in skipped), skipped)
        self.assertTrue(any("Proposed solution: left out open questions from 6.2" in n for n in notices), notices)
        self.assertNotIn("Evidence-based investigation", " ".join(self.shown_texts(target).values()))

    def test_build_dependencyAlsoMilestonePrerequisite_shownOnOneSlideWithNotice(self):
        self.put_dependencies()
        self.ready()
        target, _, _, notices = build(self.root, "technical")
        texts = self.shown_texts(target)
        for fact in ("Test copies of each connected tool", "Approver roster with backups"):
            places = [k for k, v in texts.items() if fact in v]
            self.assertEqual(1, len(places), (fact, places))
            self.assertIn("Service catalog or owner list", texts[places[0]])
        timeline = next(k for k, v in texts.items() if "Qualification complete" in v and "MILESTONE" in v)
        self.assertIn("T0 + 11 weeks (proposed)", texts[timeline])
        home = next(k for k, v in texts.items() if "Service catalog or owner list" in v).split()[1]
        self.assertTrue(any(re.fullmatch(rf"Timeline and milestones \({timeline}\): left out 2 row\(s\) or cell\(s\) shown on slide "
                                         rf"{home}, to show each fact on one slide: .*", n) for n in notices), notices)
        self.assertEqual([], check(self.root, target, "technical"))
        self.assertFalse(any("appears on 2 slides" in n for n in review(self.root, target, "technical")))

    def test_build_rowHeadQuotedOnLaterSlide_leftOutAsAlreadyShown(self):
        self.put("5.3", "| Deliverable | Timing | Owner |\n| --- | --- | --- |\n"
                        "| DEL-001 Service onboarding pack for each service | Before qualification starts | Onboarding lead |\n"
                        "| DEL-002 Qualification report for each service | At the end of qualification | Onboarding lead |")
        self.put("13.2", "| Acceptance check | Deliverable | Pass condition |\n| --- | --- | --- |\n"
                         "| AT-001 Pack review | DEL-001 Service onboarding pack for each service | Every component has an owner |\n"
                         "| AT-002 Qualification comparison | DEL-002 Qualification report for each service | The manager accepts it |")
        self.ready()
        target, _, _, notices = build(self.root, "technical")
        texts = self.shown_texts(target)
        self.assertEqual(1, sum("Service onboarding pack for each service" in v for v in texts.values()), texts)
        acceptance = next(k for k, v in texts.items() if "AT-001 Pack review" in v)
        deliverables = next(k for k, v in texts.items() if "DEL-001 Service onboarding pack" in v)
        self.assertLess(int(deliverables.split()[1]), int(acceptance.split()[1]))
        self.assertTrue(any(n.startswith(f"Acceptance ({acceptance}): left out 2 row(s) or cell(s) already shown on {deliverables}")
                            for n in notices), notices)

    def test_build_backReferenceWithoutItsSentence_leftOut(self):
        self.put("4.2", "Requests that arrive by email wait in a shared inbox. The same section states that staff re-enter "
                        "every request.\n\n| Problem | Impact |\n| --- | --- |\n| PRB-001 Manual entry | Two days per request |\n"
                        "| PRB-003 Shared inbox | Requests wait until someone reads the inbox |")
        self.ready()
        target, *_ = build(self.root, "technical")
        texts = self.shown_texts(target)
        problem = next(v for v in texts.values() if "Manual entry" in v)
        self.assertIn("Requests that arrive by email wait in a shared inbox.", problem)
        self.assertNotIn("The same section", " ".join(texts.values()))

    def test_build_sectionTag_listsOnlySectionsShown(self):
        self.put("14.1", "| Service | Status | Coverage |\n| --- | --- | --- |\n| L1 support | In scope | From go-live |\n"
                         "| L2 support | In scope | From go-live |")
        self.put("14.3", "| Service and priority | Response |\n| --- | --- |\n| Exception desk, Sev1 | 15 minutes (proposed) |")
        self.ready()
        target, *_ = build(self.root, "technical")
        support = [t for w, t in deck_text(target) if w in {k for k, v in self.shown_texts(target).items() if "L1 support" in v}]
        self.assertIn("SECTION 14.1", support)
        self.assertFalse(any(t.startswith("SECTIONS") for t in support), support)
        self.assertIn("Full detail in sections 14.1 and 14.3 of the proposal", " ".join(support))

    def test_build_cardCells_joinedAsSentencesOrLabelled(self):
        self.put_dependencies()
        self.ready()
        target, *_ = build(self.root, "technical")
        cards = next(v for v in self.shown_texts(target).values() if "Service catalog or owner list" in v)
        self.assertNotRegex(cards, r"; [A-Z]")
        self.assertIn("Owner: Client operations manager. Needed by: Before T0. Effect if late: T0 moves day for day.", cards)

    def test_review_cardDropsOpenStatus_listed(self):
        self.put("16.4", "| Risk or issue | Likelihood or status | Impact | Owner |\n| --- | --- | --- | --- |\n"
                         "| Approver training dates are not yet agreed | Open | Approvals wait for training | Delivery lead |\n"
                         "| Agents meet gaps after go-live | Medium | Stalled cases | Delivery lead |")
        self.ready()
        target, *_ = build(self.root, "technical")
        self.assertFalse(any("is Open in" in n for n in review(self.root, target, "technical")))
        edited = self.base / "edited.pptx"
        with zipfile.ZipFile(target) as src, zipfile.ZipFile(edited, "w") as out:
            for name in src.namelist():
                data = src.read(name)
                if re.fullmatch(r"ppt/slides/slide\d+\.xml", name):
                    data = re.sub(r"Likelihood or status: Open[.;]? ?", "", data.decode("utf-8")).encode("utf-8")
                out.writestr(name, data)
        notes = review(self.root, edited, "technical")
        self.assertTrue(any(re.match(r'slide \d+: the card "Approver training dates are not yet agreed" is Open in', n) for n in notes), notes)

    def test_review_sentenceOrCellOnTwoSlides_listedWithoutFailing(self):
        self.ready()
        deck = self.base / "repeated.pptx"
        with zipfile.ZipFile(self.write_deck("Staff answer requests")) as src, zipfile.ZipFile(deck, "w") as out:
            for name in src.namelist():
                data = src.read(name)
                if name in ("ppt/slides/slide2.xml", "ppt/slides/slide4.xml"):
                    data = data.decode("utf-8").replace("<a:t>Clear headline</a:t>",
                                                        "<a:t>Agents answer every request within the same shift.</a:t>", 1).encode("utf-8")
                out.writestr(name, data)
        self.assertEqual([], check(self.root, deck, "technical"))
        notes = review(self.root, deck, "technical")
        self.assertIn('slide 2, slide 4: "Agents answer every request within the same shift." appears on 2 slides. '
                      "Show each fact on one slide.", notes)
        self.assertFalse(any("Clear headline" in n for n in notes), notes)

    def test_check_tableRowOnTwoSlides_fails(self):
        self.ready()
        base = self.write_deck("Staff answer requests")
        with zipfile.ZipFile(base) as src:
            xml = src.read("ppt/slides/slide7.xml").decode("utf-8")
        rows = re.findall(r"<a:tr\b.*?</a:tr>", xml, re.S)
        cells = re.findall(r"<a:tc\b.*?</a:tc>", rows[1], re.S)
        fill = lambda cell, text: re.sub(r"<a:t>[^<]*</a:t>", f"<a:t>{text}</a:t>", cell, count=1)
        row = rows[1].replace(cells[0], fill(cells[0], "Platform availability")).replace(cells[1], fill(cells[1], "At most 45 minutes a month"))
        frame = re.search(r"<p:graphicFrame>.*?</p:graphicFrame>", xml.replace(rows[1], row), re.S)[0]
        deck = self.base / "rows.pptx"
        with zipfile.ZipFile(base) as src, zipfile.ZipFile(deck, "w") as out:
            for name in src.namelist():
                data = src.read(name)
                if name == "ppt/slides/slide7.xml":
                    data = xml.replace(rows[1], row).encode("utf-8")
                if name == "ppt/slides/slide33.xml":
                    data = data.decode("utf-8").replace("</p:spTree>", frame.replace('id="9"', 'id="99"') + "</p:spTree>", 1).encode("utf-8")
                out.writestr(name, data)
        findings = check(self.root, deck, "technical")
        self.assertTrue(any(f.startswith('slide 5, slide 7: the table row "Platform availability | At most 45 minutes a month')
                            for f in findings), findings)

    def test_cli_unreadableDeckOrMissingTemplate_namesTheFix(self):
        from unittest import mock
        import deck
        bad = self.base / "broken.pptx"
        bad.write_bytes(b"not a zip")
        with self.assertRaisesRegex(ValueError, "broken.pptx as a PowerPoint file: .* Open it in PowerPoint and save it again as .pptx"):
            check(self.root, bad, "technical")
        self.ready()
        with self.assertRaisesRegex(ValueError, "missing.pptx. Pass a sample deck saved as .pptx or .potx, or leave out --template"):
            outline(self.root, "technical", self.base / "missing.pptx")
        with self.assertRaisesRegex(ValueError, "broken.pptx as a PowerPoint file: .* Open it in PowerPoint"):
            outline(self.root, "technical", bad)
        with mock.patch.object(deck, "DEFAULT_TEMPLATE", self.base / "gone.pptx"):
            with self.assertRaisesRegex(ValueError, "default deck template is missing: .*gone.pptx. Restore .* from the skill package"):
                outline(self.root, "technical")
        sample = self.base / "sample.pptx"
        shutil.copyfile(DEFAULT_TEMPLATE, sample)
        plan = outline(self.root, "technical", sample)
        plan.write_text(re.sub(r"\| Map to the sample \|", "| 2 |", plan.read_text(encoding="utf-8")), encoding="utf-8")
        sample.unlink()
        with self.assertRaisesRegex(ValueError, "Deck template not found: .*sample.pptx. Pass the sample named in the outline, "
                                                "sample.pptx, with --template"):
            build(self.root, "technical", sample)
        with self.assertRaisesRegex(ValueError, "plans no financial proposal. Use --audience technical, which it plans."):
            check(self.root, self.write_deck("Clear"), "financial")


if __name__ == "__main__":
    unittest.main()
