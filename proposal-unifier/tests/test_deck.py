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

SCRIPTS = Path(__file__).resolve().parents[1] / "scripts"
sys.path.insert(0, str(SCRIPTS))

from deck import DEFAULT_TEMPLATE, PATTERNS, check, deck_text, outline, summary
from merge_proposal import merge

LABELS = {"PREPARED BY", "VERSION", "DATE"}


class DeckTest(unittest.TestCase):
    def setUp(self):
        sandbox = tempfile.TemporaryDirectory()
        self.addCleanup(sandbox.cleanup)
        self.base = Path(sandbox.name).resolve()
        (self.base / "sow.md").write_text("# Statement of work\n", encoding="utf-8")
        self.root = self.base / "proposal"
        cmd = [sys.executable, "-B", "-X", "utf8", str(SCRIPTS / "init_proposal.py"), str(self.root), "--type", "technical",
               "--input", "from-sow", "--project", "Service Desk", "--client", "Client", "--source", str(self.base / "sow.md")]
        self.assertEqual(0, subprocess.run(cmd, capture_output=True, encoding="utf-8").returncode)
        chunk = self.root / "technical" / "chunks" / "04-understanding-of-the-project-and-requirements.md"
        text = chunk.read_text(encoding="utf-8")
        start = text.index("## 4.2")
        end = text.index("## 4.3")
        text = text[:start] + ("## 4.2 Problem Statement and Business Impact\n\nStaff re-enter **every** request by hand, "
                               "which delays answers.\n\n| Problem | Impact |\n| --- | --- |\n| PRB-001 Manual entry | "
                               "Two days per request |\n\n") + text[end:]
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
                rest = re.sub(r"\[[^\]]*\]|[•/\s\d]", "", text)
                self.assertTrue(not rest or text in LABELS, (where, text))
        findings = check(self.root, DEFAULT_TEMPLATE, "technical")
        self.assertTrue(any("placeholder [Bidder]" in f for f in findings))
        self.assertTrue(any("template guidance" in f for f in findings))

    def test_check_builtDeck_reportsEachProblem(self):
        deck = self.write_deck("Fee SAR 1,000 per month, see internal/open-items.md and Q-005 for Acme Ltd [Client] "
                               "[NEEDS CLARIFICATION Q-006: Which sites?]")
        findings = "\n".join(check(self.root, deck, "technical", ["Acme"]))
        for expected in ("amount with a currency", "names an internal file", "Q-005 was never sent", "names 'Acme'",
                         "placeholder [Client]", "clarification marker"):
            self.assertIn(expected, findings)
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
        self.assertIn("internal ID SRC-002", "\n".join(check(self.root, deck, "financial")))

    def test_cli_checkExitCodes(self):
        deck = self.write_deck("Staff answer requests the same day")
        cmd = [sys.executable, "-B", "-X", "utf8", str(SCRIPTS / "deck.py"), "check", str(self.root), str(deck), "--audience", "technical"]
        self.assertEqual(0, subprocess.run(cmd, capture_output=True, encoding="utf-8").returncode)
        cmd[4] = str(DEFAULT_TEMPLATE)
        self.assertEqual(1, subprocess.run(cmd, capture_output=True, encoding="utf-8").returncode)
        cmd[4] = str(self.base / "missing.pptx")
        self.assertEqual(2, subprocess.run(cmd, capture_output=True, encoding="utf-8").returncode)


if __name__ == "__main__":
    unittest.main()
