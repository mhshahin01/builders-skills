# Study Source Map

The four studies used a private corpus of past tenders and proposals that is not shipped with the skill. Sources are described by study and document type; client names and file names are left out on purpose. The S/W identifiers are study locators only; live skill runs use the SRC/REQ/EV identifiers described in the record schemas.

## Selection and coverage

- Only latest/current proposal outputs were compared. Older proposals, archived Study A content, and earlier costing versions were skipped.
- Study A uses the current unversioned technical/financial DOCX and highest explicitly numbered costing workbook v2.3. This is a selection basis, not proof of approval.
- Study C uses its sole current technical DOCX and financial revision 20260823. The malformed technical filename date was not interpreted.
- Study D uses the business proposal dated 2026-11-02. The two current main RFP PDFs are byte-identical, and their document control states 7 June 2026.
- The English RFPs of studies B and C provide the page locators. Arabic versions were not assumed equivalent or subordinate; only the study B cloud-cost clause received a targeted bilingual check.
- DOCX text was read directly from document XML. Studies cite the document heading and identifying wording; no claim of complete PDF/DOCX parity is made.
- Relevant XLSX sheets were inspected through stored cell values and formulas. Excel recalculation was not run.
- PDF page references are physical PDF pages. Arabic extraction has visible character/table-order defects; uncertain figures are flagged rather than silently corrected.

## Source inventory

| ID | Source | Review use | SHA-256 prefix |
| --- | --- | --- | --- |
| S01 | Study B financial proposal (DOCX) | Relevant sections used in comparison; not a full compliance audit | `81b68396e49cf2c3` |
| S02 | Study B technical proposal (DOCX) | Relevant sections used in comparison; not a full compliance audit | `e6987fa7b5206073` |
| S03 | Study B terms and conditions (PDF) | Image-only text extraction; content unread | `2fc79ed0828a83bd` |
| S04 | Study B compulsory undertaking letter (PDF) | Extracted/inventoried; not used for substantive comparison | `78c1ac338f87d63d` |
| S05 | Study B cybersecurity requirements (PDF) | Extracted/inventoried; not used for substantive comparison | `93ab15ddff0bbd84` |
| S06 | Study B non-disclosure declaration, Arabic (PDF) | Extracted/inventoried; not used for substantive comparison | `26ed0da4adc35862` |
| S07 | Study B bid file declaration, Arabic (PDF) | Extracted/inventoried; not used for substantive comparison | `891b0ef654395d61` |
| S08 | Study B contract terms and duration undertaking, Arabic (PDF) | Extracted/inventoried; not used for substantive comparison | `391824ce45fc67d2` |
| S09 | Study B booklet terms undertaking, Arabic (PDF) | Extracted/inventoried; not used for substantive comparison | `f103ea09231c2f92` |
| S10 | Study B supplier tendering process (PDF) | Extracted/inventoried; not used for substantive comparison | `ca2c3ab38c45903a` |
| S11 | Study B RFP, Arabic v.09 (PDF) | Targeted comparison of GCP cost obligation with English v.10 | `6ca12bada80685dc` |
| S12 | Study B RFP, English v.10 (PDF) | Relevant sections used in comparison; not a full compliance audit | `f568052127603f28` |
| S13 | Study B services contract form, Arabic (PDF) | Extracted/inventoried; not used for substantive comparison | `cf81e127c1f683a0` |
| S14 | Study C financial proposal, revision 2026-08-23 (DOCX) | Relevant sections used in comparison; not a full compliance audit | `8d37a15d4412bfa8` |
| S15 | Study C technical proposal (DOCX) | Relevant sections used in comparison; not a full compliance audit | `888f5a44dbf37de5` |
| S16 | Study C non-disclosure declaration (PDF) | Extracted/inventoried; not used for substantive comparison | `5804b4a6da727e1a` |
| S17 | Study C compulsory undertaking letter (PDF) | Extracted/inventoried; not used for substantive comparison | `e2944e1962dce24d` |
| S18 | Study C cybersecurity requirements (PDF) | Extracted/inventoried; not used for substantive comparison | `eb733b5d9d321d46` |
| S19 | Study C terms and conditions (PDF) | Image-only text extraction; content unread | `1a8e146beccf30c5` |
| S20 | Study C RFP, Arabic v.06 (PDF) | Parallel Arabic source available; bilingual equivalence not certified | `7790014426172cc3` |
| S21 | Study C RFP, English v.06 (PDF) | Relevant sections used in comparison; not a full compliance audit | `2216d3eb13065fc0` |
| S22 | Study C important instructions for bidders, Arabic (PDF) | Extracted/inventoried; not used for substantive comparison | `56535f0a8d785d48` |
| S23 | Study C contract terms and duration undertaking, Arabic (PDF) | Extracted/inventoried; not used for substantive comparison | `5ecb8670637843d4` |
| S24 | Study C services contract form, Arabic (PDF) | Extracted/inventoried; not used for substantive comparison | `98562bf36d60d46d` |
| S25 | Study D business proposal, 2026-11-02 (DOCX) | Relevant sections used in comparison; not a full compliance audit | `63b2492723f4c989` |
| S26 | Study D local content appendix (PDF) | Extracted/inventoried; not used for substantive comparison | `b5e68739e983b0f6` |
| S27 | Study D RFP 2026, earlier folder (PDF) | Verified byte-identical to S31 | `b395884daf8ea42b` |
| S28 | Study D national product declaration form, Arabic (PDF) | Extracted/inventoried; not used for substantive comparison | `083560e1038251af` |
| S29 | Study D Appendix I, local content (PDF) | Extracted/inventoried; not used for substantive comparison | `7558642ababd06b1` |
| S30 | Study D declaration form appendix, Arabic (PDF) | Extracted/inventoried; not used for substantive comparison | `231a67715747b015` |
| S31 | Study D RFP, July 2026 folder (PDF) | Relevant sections used in comparison; not a full compliance audit | `b395884daf8ea42b` |
| S32 | Study A financial proposal (DOCX) | Relevant sections used in comparison; not a full compliance audit | `e3ddc4d6dea05861` |
| S33 | Study A technical proposal (DOCX) | Relevant sections used in comparison; not a full compliance audit | `aeb475b9f431d106` |
| S34 | Study A special terms and team specifications, Arabic (PDF) | Relevant sections used in comparison; not a full compliance audit | `4a3b3e1a14792d9c` |
| S35 | Study A national product price preference terms, Arabic (PDF) | Extracted/inventoried; not used for substantive comparison | `1a0d3231331feea5` |
| S36 | Study A bid submission letter, Arabic (PDF) | Extracted/inventoried; not used for substantive comparison | `89cb44bb83dc8811` |
| S37 | Study A terms and specifications booklet, Arabic (PDF) | Tender identity, submission/price rules, and scope-annex references reviewed | `8bcdd2ad37b84504` |
| S38 | Study A evaluation criteria, Arabic (PDF) | Relevant sections used in comparison; not a full compliance audit | `6fc1d6de9c117d1a` |
| S39 | Study A scope, work programme and service delivery, Arabic (PDF) | Relevant sections used in comparison; not a full compliance audit | `40af8b31315f6db0` |
| S40 | Study A conflict of interest disclosure, Arabic (PDF) | Extracted/inventoried; not used for substantive comparison | `f13fa4be55149b58` |

## Supporting workbook and archive evidence

| ID | Source | Inspected material |
| --- | --- | --- |
| W01 | Study A costing workbook v2.3 | Project information, resource-cost formulas, pricing/summary, and BOQ cells; cached results are not finance approval. |
| W02 | Study A team-sizing workbook | Role/count structure in Team sheet. |
| W03 | Study A BOQ workbook | BOQ rows 5-8, units, quantities, formula structure, and tax-inclusive instructions. |
| W04 | Study D questionnaire and pricing workbook | Questioners sheet, especially entity/facility relationship statements in rows 9-16; accompanying latest PDF is a verified duplicate of the root latest proposal. |

Study D archives were inventoried to distinguish RFP documents from service provider evidence and identify actual member names. CV contents, contracts, and facility authorizations were not exhaustively verified. Presence of an archive is not evidence that all claims it is intended to support are verified.

## Traceability limits

The case studies use section/heading locators and concrete excerpts or numbers that can be found in the linked originals. They summarize an observed transformation, not a requirement-by-requirement acceptance audit. The original source files were not edited.
