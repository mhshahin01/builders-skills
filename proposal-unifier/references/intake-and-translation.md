# Tender Intake, Translation, and Business Overview

This step prepares a tender package before any proposal work. It was derived from two government tender preparation runs in November 2026.

## 1. Language check: translate only what is not English

| Source situation | Action |
| --- | --- |
| Document is in English | Use it as is. No translation and no `<RFP>-EN/` copy. |
| Document is in another language (usually Arabic) | Translate it in full into `<RFP>-EN/`. |
| Client supplies the same document in English and another language | Use the English version. Keep the other version for cross-checks of values and clauses; do not translate it. Record both in the source register and note that parity is unverified unless checked. |
| Bilingual document (both languages in one file) | Use the English text. Translate only the parts that exist in one language only, and mark them. |
| Spreadsheet, form, or template with non-English labels | Translate labels in the register or the overview; do not recreate the file unless asked. |

Decide by content, not filename. A file named in Arabic can be English and the reverse. For an English-only tender skip translation in sections 2 and 4. Always perform the PDF checks in section 3, including for English scans, before preparing the overview in section 5.

## 2. Translation folder convention

- Create `<RFP>/<RFP>-EN/` (for example `ABC/ABC-EN/`). Mirror the source subfolders (for example `ABC - Product Annexes/`).
- One English Markdown file per non-English source file, named with the English title of the document, keeping the client prefix (for example `ABC - Terms and Specifications.md`).
- Start each file with a short table: source file name, page count, letterhead or version fields, and a translation note (text layer or visual transcription, clipping, truncation).
- Insert page markers `<!-- p.N -->` at every source page break so later work can cite pages. Page markers are source annotations; they are not template comments and stay in translations.
- Translate faithfully and in full: keep tables as tables, keep numbering, keep defined terms consistent, keep original identifiers. Never summarize inside a translation.
- Mark every gap explicitly: `[clipped in source]`, `[illegible]`, `[page missing in source]`, `[source ends here; listed pages N to M not supplied]`. Never reconstruct missing text.
- Keep proper names and system names in their official English form; give the original term in brackets the first time when it helps search.

## 3. Reading PDFs

1. **Check for a text layer** on every PDF. A PDF with no extractable text, or with only a scanned image per page, needs visual reading.
2. **Text PDFs.** Use a Unicode-aware extractor in reading-order mode. On the original workstation, MiKTeX poppler `pdftotext -enc UTF-8` handled Arabic right-to-left text correctly; the mingw64 xpdf 4.00 build dropped Arabic glyphs. Copy files to short ASCII names first because some tools cannot open Arabic file names. Watch for the broken lam-alef ligature (`الأعمال` extracted as `األعمال`) and for table cells reordered by extraction.
3. **Scanned or image-only PDFs.** Render pages to PNG (for example `pdftoppm -r 130`, legible for typical scans) and read the images. State in the file header that the text was transcribed visually.
4. **Browser prints and clipped pages.** Browser prints from an e-procurement portal can be clipped at a page edge. Compare against any other copy in the package (for example the Tender Data sheet) and record clipped clauses as source defects. Ask the user to re-download the original when a clipped clause matters.
5. **Truncation check.** Compare the document's own table of contents and printed page numbers with the pages actually present. In one run, two annexes ended at printed page 24 of 30 and 41 of 54; that kind of gap must be recorded, not smoothed over.

## 4. Large packages: parallel translation

When a package has several long documents and delegation is authorized:

- Write one shared translation brief first: folder convention, header table, page markers, gap markers, terminology list (client name, product names, role titles), and the no-em-dash rule.
- Give each worker one source file and the brief. Ask for the full translation, not a summary.
- Verify every output before using it: page marker count against source pages, tables preserved, gaps marked, terminology consistent, no untranslated passages. Record verification per file; an unverified translation is not a working source.

## 5. Business overview (always)

Write `<RFP>/business-overview.md` for every tender, in English, whatever the source language. It is the bid team's entry point and is not procurement authority.

Contents, in short sentences and simple tables, each fact with a page reference to the source (and the same page marker in the translation, if any):

1. Identity table: buyer, owning unit, tender name, reference, publication date, contract form and duration, place of work, document fee.
2. Executive summary: what the client wants, contract form, delivery model, pricing basis, headline numbers.
3. Overview: background, current state, phases.
4. Expectations: scope of work, deliverables, team, service levels, security and data obligations.
5. Success criteria and evaluation: gates, weights, pass marks, if stated.
6. Commercial and submission points: guarantees, pricing schedule, submission language and format, site visits, key dates.
7. Open points and source defects: clipped or truncated pages, missing attachments, missing dates, conflicts, items to clarify with the client.

Keep it plain: no proposal content, no service provider claims, no prices from samples.

## 6. Hand-off to proposal work

Register every translation and original in the source register with its SHA-256, language, authority status (original prevails unless the tender states otherwise), and limitations. Proposal chunks cite the original document's title plus page; the source register maps it to its `SRC-NNN`. When a value drives scope, price, or compliance and was read from a translation, verify it against the original before marking the requirement supported.
