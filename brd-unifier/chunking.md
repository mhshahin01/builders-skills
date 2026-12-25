# Chunking Strategy

The CHUNKS mode produces multiple `.md` files, one per logical template-section grouping. This file defines what a chunk is, the canonical chunk map, when to deviate, the heading map between chunks and the combined file, and how merge and re-chunk work.

The chunk skeletons are embedded in this skill folder under `chunks/`: they are the authoritative source for section structure inside each chunk.

---

## Principles

1. **A chunk is a unit of reading, not a unit of storage.** Each chunk groups sections that a reader would read in one sitting, usually to answer one class of question.
2. **Never split by size.** Line count is irrelevant to chunking. A 30-line chunk and a 600-line chunk can both be correct.
3. **Related sections stay together.** Glossary + Assumptions + Facts + Challenges + Dependencies all answer "what should I know before reading the rest?" They belong in one chunk.
4. **Detailed use cases split per persona.** One chunk per persona (`06a`, `06b`, ...), in the same persona order as chunk 05. A persona with very many use cases may split by journey stage. `06a1`-style splits are not used: prefer `06a`, `06b` per persona and note the deviation.
5. **Every chunk is self-describing.** The first lines of every chunk are an HTML comment block identifying it.
6. **The embedded skeletons in `chunks/` define section structure, not content.** Copy the structure when generating; replace placeholders with project content.
7. **Business language only, everywhere.** Every chunk states the WHAT in business terms. No technology names, protocols, or implementation terminology: the HOW is owned by the SDD (`sdd-unifier`). Technical mandates found in source material are parked verbatim in chunk 12 § Technical Inputs for the SDD.

---

## Canonical chunk map

Use this as the default. Numbering is stable (`08-` is always "Integrations" regardless of how many use-case chunks precede it) because stable numbering makes the merge step trivial.

| # | Filename | Embedded skeleton | Content (template sections) | Typical size |
|---|---|---|---|---|
| 00 | `00-cover-and-changelog.md` | `chunks/00-cover-and-changelog.md` | Title block (name, version, author, date, status), Changes Log, Table of Contents placeholder, Figures index, Tables index. | Small |
| 01 | `01-executive-summary-and-context.md` | `chunks/01-executive-summary-and-context.md` | Executive Summary, Background and Context / Problem Statement, Business Objectives. | Small-Medium |
| 02 | `02-glossary-assumptions-facts.md` | `chunks/02-glossary-assumptions-facts.md` | Glossary (business terms only), Assumptions / Constraints, Facts, Challenges (incl. challenge evidence table), Dependencies. | Medium |
| 03 | `03-definitions-and-domain-concepts.md` | `chunks/03-definitions-and-domain-concepts.md` | Definitions & Important Details: the domain deep-dive, in business terms. Often the longest chunk; split into `03a-`, `03b-` only under deviation rule 2 below. | Medium-Large |
| 04 | `04-scope-and-personas.md` | `chunks/04-scope-and-personas.md` | Project Scope (narrative + In Scope / Out of Scope), Personas / Actors. Every persona becomes a matrix column and a use-case chunk. Every In Scope item carries its phase label (SKILL.md § Use-case attributes). | Small |
| 05 | `05-user-journeys-overview.md` | `chunks/05-user-journeys-overview.md` | User Journeys (one narrative per persona), Summarized Workflow (inline Mermaid), Use Case Summary table. **No detailed UC blocks here.** A `Use Case Diagrams` section is added later, at checklist step 5 (gated; see `delivery-chunks.md`). | Medium |
| 06a, 06b, … | `06a-use-cases-[persona-slug].md` | `chunks/06a-use-cases-detailed.md` | Detailed use-case blocks, grouped **per persona**: one chunk per persona, in chunk-05 order. UC IDs sequential across the whole BRD. A `Flowchart` sub-section is added later to branching use cases, at checklist step 5 (gated). | Medium-Large each |
| 07 | `07-users-use-cases-matrix.md` | `chunks/07-users-use-cases-matrix.md` | **Users & Use Cases Matrix**: every persona (column) × every use case (row); Yes / - cells with footnotes for conditional access. Derived from the UC Actor fields; generated AFTER the 06x chunks and cross-checked against them. | Small-Medium |
| 08 | `08-integrations.md` | `chunks/08-integrations.md` | Integrations: business systems/partners, business purpose, information exchanged. No protocols, formats, auth, or SLAs (SDD-owned). | Small-Medium |
| 09 | `09-reporting-and-analytics.md` | `chunks/09-reporting-and-analytics.md` | Reporting / Analytics: what each report shows, audience, frequency, format. | Small |
| 10 | `10-nfrs.md` | `chunks/10-nfrs.md` | Non-Functional Requirements in business language: quality, business expectation (the what), business measure. Technical targets are the Pre-SDD's (pre-sdd-unifier); their realisation is the SDD's. | Small-Medium |
| 11 | `11-summary-and-uiux.md` | `chunks/11-summary-and-uiux.md` | Summary, UI/UX Expectations. No Technical Implementation Expectations: that content lives in the SDD. | Small |
| 12 | `12-appendix-and-wishlist.md` | `chunks/12-appendix-and-wishlist.md` | Appendix (incl. optional **Technical Inputs for the SDD**: source technical mandates parked verbatim), Wishlist. | Small |
| 13 | `13-open-items-and-clarifications.md` | `chunks/13-open-items-and-clarifications.md` | **Open Items & Clarifications**: output of the post-generation cleared-context reviewer pass. Captures gaps, missing scenarios, corner cases. Each item carries Options AND a concrete **Recommended Answer** with the **Why** behind it (evidence + tradeoff), ready to apply. Once applied, an item keeps only a stub (OI heading, Status, Resolution Log link) and its full record lives in `decision-log.md`. Generated *after* the body; never authored by the same context that wrote it. Followed by the user review-and-accept loop (see SKILL.md Step 8). | Small-Medium |
| - | `decision-log.md` | `decision-log.md` (skill reference) | **Decision Log**: companion register, not a numbered chunk. The decision story behind the settled rules: clarification Q&A, choices, dates, rationales, superseded history, walkthrough and delegation notes, per-decision assessments, part-handoff records, settled markers, business review records. Created on first use. **Excluded from merge.** | Grows with decisions |
| 14 | `14-todo.md` | `chunks/14-todo.md` | **Product Manager To-Do** (delivery chunk) - prioritised living checklist: resolve open items, consistency check, grill-me, Figma mockups, use-case diagrams and flowcharts. Tracks the gated diagram step; never the home of a diagram. **Excluded from merge.** | Medium |
| 15 | `15-implementation.md` | `chunks/15-implementation.md` | **Implementation Plan** (delivery chunk) - every `06*` use case, and every stated report, integration or other section capability with no use case, consolidated into dependency-ordered tasks (`TASK-NN`) with waves, dependency problems, completion criteria, and a delivery status per task (`Ready for test`, then `Accepted`). **Locked until chunk 14 is cleared.** Included in merge. | Medium-Large |
| 16 | `16-uat-bat-test-cases.md` | `chunks/16-uat-bat-test-cases.md` | **UAT/BAT Test Cases** (delivery chunk) - business-level acceptance cases traced to use cases (or the owning requirement section when there is none), NFRs, and tasks; each case runs when its own `Needs` are ready, and each task lists its required cases. Provisional scenarios and coverage gaps are explicit. **Locked until chunk 14 is cleared.** Included in merge. | Large |
| 17 | `17-for-ppt.md` | `chunks/17-for-ppt.md` | **Presentation & Video Brief** (delivery chunk) - executive slide sequence plus a series of 30-second use-case videos. **Locked until chunk 14 is cleared.** **Excluded from merge.** | Medium-Large |

Chunks 14-17 are **delivery chunks**, derived from the finished BRD in the order 14 -> 15 -> 16 -> 17. They cite the body by ID and link and never add requirements. **Chunk 14 is written at the end of every generation**, after the Open Items acceptance loop (in `parts` generation, at the end of part 3). **Chunks 15, 16, and 17 are locked**: they cannot be generated or refreshed until every action item in chunk 14 is closed. That means all five to-do steps are `Complete` with evidence, and every item is `Resolved`. `Deferred` does not count. There is no override. Rules: `delivery-chunks.md` § The delivery gate.

Total typical chunk count: **15-19** after a first run (body plus `14-todo.md`), **18-22** once the delivery gate has opened, depending on how many personas / use-case chunks exist.

`[project-slug]-brd-master.md` (skeleton: `chunks/brd-master.md`) is a master index pointing at the chunks. Regenerate it per project so it links to that project's chunks specifically.

**Generation parts.** By default the chunks are written in three parts, with a stop for the user's review after parts 1 and 2:

- part 1 = 00-05 (plus `[project-slug]-brd-master.md`);
- part 2 = every `06*` chunk and 07;
- part 3 = 08-14.

`whole` writes 00-14 in one run. See `parts-mode.md`.

---

## Chunk naming

- Two-digit prefix with optional letter suffix (`06a`, `06b`) for multi-chunk sections.
- Slug in kebab-case, all lowercase, no special characters.
- `.md` extension.

Examples:
- `00-cover-and-changelog.md`
- `06a-use-cases-tenant-admin.md`
- `06b-use-cases-operator.md`
- `07-users-use-cases-matrix.md`

---

## Chunk header (mandatory)

Every chunk begins with this HTML comment block (invisible when rendered, parseable on merge):

```markdown
<!--
CHUNK: 06a
TITLE: Detailed Use Cases - Tenant Admin
PROJECT: Wallet Management Service
VERSION: 1.0
DEPENDS_ON: 04, 05
PART OF: BRD - Wallet Management Service
-->

# Detailed Use Cases - Tenant Admin

...
```

Delivery chunks (14-17) add two keys to this block: `TYPE: Delivery chunk` (chunk 14 writes `TYPE: Delivery chunk - living checklist`) and `MERGE: Included | Excluded`. The merge step reads `MERGE:` to decide whether the chunk is concatenated.

After the comment, the chunk's top-level heading begins at `#`. Sub-sections use `##`, `###`. Each heading keeps the level and text it has in the combined file, except in the detailed use cases (`06*`) and the chunk 16 title: see § Heading map (chunks and combined).

---

## When to deviate from the canonical map

Deviate, and note the deviation in the final handoff summary, when:

1. **A template section is genuinely empty** (e.g., a back-office-only product has no Reporting / Analytics). Keep the chunk, but make it minimal: the heading plus "Not applicable for this release."
2. **Definitions & Important Details spans more than one substantial domain concept** and exceeds ~600 lines. Split into `03a-definitions-[concept-1].md`, `03b-definitions-[concept-2].md`.
3. **Persona count is very high (>6).** Group minor personas that share most use cases into one chunk (e.g., `06c-use-cases-viewers.md` covering Viewer + Auditor) and say so in the chunk title.
4. **Use case count is very low (≤6) with one or two personas.** Collapse `05-user-journeys-overview.md` and `06a-use-cases-*.md` into one chunk, `05-user-journeys-and-use-cases.md`, but only in a new BRD written `whole` from the start. In `parts` (the default), chunks 05 and `06a` stay separate, because part 1 writes 05 and part 2 writes the detailed use cases. A re-chunk never collapses: it always writes one `06*` chunk per persona (§ Re-chunk handling), so links to the `06*` files keep working. The merged chunk is titled `User Journeys & Use Cases`, its header reads `CHUNK: 05`, and the master has one row for it (05) and none for `06a`. Keep chunk 07 (the matrix) separate: it is always its own chunk.

Do NOT deviate because a chunk "looks too short": short chunks are fine when the template section is short. Do NOT deviate to merge semantically distinct chunks for the sake of fewer files. Never merge the matrix (07) into another chunk.

---

## Skip rules (sections that are optional per the template)

- **Figures / Tables index** on the cover chunk: include an empty skeleton; populate as Mermaid figures and tables are added across other chunks.
- **Challenge evidence table** in Challenges: include only if evidence examples were provided.
- **Future Enhancements per UC**: always include; if genuinely nothing, write `- None identified at this time.`
- **UI/UX per UC**: include the heading; if no wireframe yet, reference the global UI/UX Expectations and write `No wireframe required for this use case.` or `Wireframe pending - see global UI/UX standards in chunk 11.`
- **Technical Inputs for the SDD** in chunk 12: include only if the source material contained technical mandates; otherwise omit the sub-section.
- **Matrix footnotes** in chunk 07: only where access is conditional; a bare `Yes` / `-` is the norm.
- **Use Case Diagrams** in chunk 05 and **Flowchart** per UC in chunks `06*`: never emitted at first generation. They are added at checklist step 5 (`14-todo.md`) after steps 1-3 are confirmed complete (in parallel with step 4). A flowchart is required only for use cases with 3 or more Main Flow steps and at least one decision point. Linear or very short use cases skip it, with the reason recorded in `14-todo.md`.
- **`14-todo.md`**: generated at the end of every generation (in `parts`, at the end of part 3). Skipped only when the user explicitly asks for the BRD alone; say so in the handoff.
- **Chunks 15, 16, 17**: never generated while the delivery gate is shut. Their absence after a first run is expected, not a gap.

---

## Heading map (chunks and combined)

Every section keeps its heading level and text in both layouts: `# Glossary` is `# Glossary` in chunk 02 and in the combined file. Merge and re-chunk copy these headings as they are. There are two exceptions.

**1. The detailed use cases sit two levels higher in their chunks.**

| Element | Combined file | Chunk `06a`, `06b`, ... |
|---|---|---|
| Section title and intro | `## Detailed Use Cases`, written once, followed by the structure list ("All detailed use cases follow this structure: ...") | The chunk title `# Detailed Use Cases - [Persona]`, followed by the same structure list, in every chunk |
| Persona group | `### Use Cases - [Persona]` | The chunk itself |
| Use case | `#### UC-NN: [Title]` | `## UC-NN: [Title]` |
| Use-case sub-section (Why, Preconditions, Main Flow, Alternate & Exception Flows, Flowchart, Business Rules & Constraints, Acceptance Criteria, Future Enhancements, UI/UX) | `##### [Sub-section]` | `### [Sub-section]` |

- **Merge.** After chunk 05, write `## Detailed Use Cases` and the structure list once, as `TEMPLATE-COMBINED.md` gives it (also when a `06*` chunk has none). Then, for each `06*` chunk in order, replace its title and structure list with `### Use Cases - [Persona]` and demote every other heading by two levels.
- **Re-chunk.** Split the combined `## Detailed Use Cases` section at each `### Use Cases - [Persona]` heading: one `06*` chunk per persona, in order. In each chunk, restore the title `# Detailed Use Cases - [Persona]` and the structure list of `chunks/06a-use-cases-detailed.md`, and promote every other heading by two levels.
- **Collapsed layout** (deviation rule 4). `05-user-journeys-and-use-cases.md` holds the detailed use cases at their combined levels, so nothing moves on merge.

**2. The chunk 16 title carries the project name.** It is `# [Project Name] - UAT/BAT Test Cases` in the chunk and in a merged file, and `# UAT/BAT Test Cases` in a combined file. Merge keeps the chunk title; re-chunk puts the project name back.

**Links and anchors.** An anchor comes from the heading text, not its level, so each use case keeps its anchor in both layouts (for example `#uc-04-approve-a-refund`). Links between chunk files change with the layout:

- On merge, a link from one merged chunk to another becomes a same-file anchor: `./06a-use-cases-branch-manager.md#uc-04-approve-a-refund` becomes `#uc-04-approve-a-refund`. A link to a whole chunk points at the anchor of its first heading.
- On re-chunk, these anchors become file links again. The anchor of a chunk's first heading becomes a link to the whole file (`./08-integrations.md`): the `06*` group anchors do not exist in the chunks.
- Links to files that are never merged (`14-todo.md`, `17-for-ppt.md`, `decision-log.md`) stay file links in both directions.
- Link text and plain-text chunk references ("chunk 11") are copied as they are, in both directions.

---

## Merge handling (chunks → combined)

On merge, chunks are concatenated in numeric order (00, 01, 02, 03, 03a, 03b, 04, 05, 06a, 06b, …, 07, 08, 09, 10, 11, 12, 13, then 15 and 16 when they exist). **Chunks 14 (`14-todo.md`) and 17 (`17-for-ppt.md`) are never merged**: skip every chunk whose header says `MERGE: Excluded`. They stay as separate files next to the merged BRD, and links to them keep working because the merged file lives in the same folder. The companion register `decision-log.md` is never merged either. It is decision history, not requirement text, and stays as a separate linked file. The merge step:

1. Strips the `<!-- CHUNK: ... -->` comment from each chunk, and its `<!-- MASTER: ... | PREV: ... | NEXT: ... -->` footer comment.
2. Applies § Heading map (chunks and combined): the `06*` chunks become `### Use Cases - [Persona]` groups under one `## Detailed Use Cases` section, with every other heading demoted by two levels. Links between merged chunks become same-file anchors. All other headings are copied as they are.
3. Concatenates with a single blank line between chunks, and a `---` line before each chunk that starts with a `# ` heading, as the template has before every `# ` heading. No other `---` is added.
4. Regenerates the Table of Contents in chunk 00 against the merged heading outline. It has one link per `#` and `##` heading, in order, then the files that are never merged (`14-todo.md`, `17-for-ppt.md` once written, `decision-log.md` once it exists). A cover without a Table of Contents gets one.
5. Regenerates the Figures and Tables indices (chunk 00 always has them: § Skip rules).
6. Writes to `BRD-[ProjectName]-v[X.X]-MERGED.md` alongside the chunks. Chunks 15 and 16 keep their content and status line; only their links change, as step 2 says. A merge is not a refresh, so no gate is checked.

Original chunks are kept: the merged file is a consolidated view.

---

## Re-chunk handling (combined → chunks)

When asked to split a combined BRD into chunks:

1. Read the combined file fully.
2. Identify section boundaries by the `# ` headings, in the canonical template order. Split the `## Detailed Use Cases` section at each `### Use Cases - [Persona]` heading: one `06*` chunk per persona, in order.
3. Group sections per the chunk map above.
4. For each output chunk:
   a. Prepend the chunk header from its skeleton, with every key the skeleton has (`<!-- CHUNK: NN ... -->`), filled with this BRD's values:
      - TITLE comes from the chunk's title.
      - VERSION comes from the combined file's cover for chunk 00, and from their `Basis:` and `Baseline:` lines for chunks 15 and 16.
      - For any other chunk, VERSION comes from the newest Changes Log row whose `Chunks:` list names it or one of its sections, else from the earliest Changes Log row. When no row has a `Chunks:` list (a BRD older than that rule), it comes from the cover, noted in the handoff (`delivery-chunks.md` § Refresh triggers, Version).
      - For chunk 16, the baseline comes from its `Baseline:` line.
      - A merge strips headers, so earlier header values are not restored.
   b. Apply § Heading map (chunks and combined). Headings keep their level and text. There are two exceptions: each `06*` chunk gets back its title and structure list and promotes every other heading by two levels, and chunk 16 gets back its project-name title. Same-file anchors that point at another chunk become file links again. The `---` line just before a chunk's first `# ` heading only separates chunks in the combined file: leave it out.
   c. Append the `<!-- MASTER: ... | PREV: ... | NEXT: ... -->` footer.
5. Write each chunk to `./brd-[slug]/NN-*.md`. The combined file's `# Implementation Plan` and `# UAT/BAT Test Cases` sections become chunks 15 and 16, with their content and status line unchanged. Like a merge, this checks no gate. Their links change as step 4b says, and `./brd-[slug]/14-todo.md` becomes `./14-todo.md`.
6. Write `[project-slug]-brd-master.md` from `chunks/brd-master.md`, linking the new chunk files (`**Generation:** whole`; the **Source** line names the combined file). Rebuild chunk 00's Table of Contents as the chunk list that `chunks/00-cover-and-changelog.md` shows.
7. `14-todo.md` and `17-for-ppt.md` already exist as files in `./brd-[slug]/` (combined mode writes them there). Keep them, and repoint their BRD links from the combined file to the new chunk files. When the source is a `-MERGED.md` file in the chunk folder, their links already point at the chunk files, so keep those links. In that case, the exception is links into a collapsed `05-user-journeys-and-use-cases.md` (§ When to deviate, rule 4): these point at the new 05 and `06*` files instead. Name the old collapsed file in the handoff, for the user to remove.
8. Keep the original combined file.
