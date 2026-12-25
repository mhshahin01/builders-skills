<!-- SHARED: traceability-map-template.md | HOME: brd-unifier | COPIES: sdd-unifier, lld-unifier, impl-unifier | Each skill reads only its own copy. Edit the HOME copy, then copy it byte for byte to every COPIES skill in the same change. _fixtures/checkers/check_shared.py compares the copies. -->
<!-- The layout and value formats of <project root>/traceability-map.md, the file beside the hop folders. The brd-unifier creates the file once, when it does not exist yet: copy everything below these two comments, with the line endings of the project's other docs, fill the bracketed values of the title and the header lines (the format tables keep their placeholders), then fill its rows. Every unifier then rewrites only the cells its skill owns, in the value formats of the tables below. -->

# [Project Name]: Traceability Map

- **Snapshot:** [YYYY-MM-DD] (UTC)
- **Sources:** BRD [KEY] v[X.X], SDD TBD, LLD TBD, code TBD
- **Design file:** [[Design file name] (Figma)]([Figma /design/ file URL]) [or: TBD]

This map links each use case to its screens, design, contracts, code and tests. Every cell comes from a named source by a fixed rule, so two runs over the same sources give the same file.

## Conventions

- One row per use case, sorted by number. Cross-cutting requirements (NFRs, UI/UX standards) are in their own table below.
- Several values in a cell are separated by `<br>` and sorted as text, case and backticks ignored, unless the column's format gives another order.
- **NA** means the column does not apply. **TBD** means it should exist and is not written yet. **GAP** means the sources disagree or a link is missing; the row is a finding to fix upstream.
- Links are relative to this file and start with `./`; anchors are GitHub heading slugs. Use case and NFR IDs carry the project key (`[KEY]/UC-01`, `[KEY]/NFR-01`); every other ID is written as its source writes it.
- No free text: every cell comes from its source by its rule. A cell copied "as written" keeps its source's words, with its links rebased to this file.
- Header lines: each owner writes the Snapshot date of its run and its own Sources entry: `BRD [KEY] v[X.X]`, `SDD [slug] v[X.X]`, `LLD [slug] v[X.X]`, or ``code commit `[short HEAD]` ``, followed by ``(plus uncommitted work in `[code folder]/`)`` when that folder has uncommitted changes. The slug is the one in the document's folder name (`sdd-[slug]`, `lld-[slug]`). The brd-unifier writes the Design file line: the Figma file its mockup rows use, by the name and `/design/` URL the BRD records.
- Each column has one owner. An owner rewrites only its own columns and header lines, as part of its chain work and before its handoff. A row is added or removed only by the brd-unifier, and a new row gets TBD in every other column. Any other unifier that finds a missing or wrong cell raises a handoff request to the owner on the status board (`unifier-status.md`) and does not edit the cell.

| Column | Owner | Source and rule | Value format |
|---|---|---|---|
| UC | brd-unifier | The use case's heading in the BRD use case chunks (06a, 06b, ...) | `[[KEY]/UC-NN](./[brd folder]/[chunk].md#[heading anchor]) [Title]` |
| Persona | brd-unifier | The matrix columns marked Yes in BRD chunk 07 (a footnoted Yes counts) | The persona names as the matrix header writes them, in its column order; NA when none |
| Screens | brd-unifier | Every screen whose Serves cell in the BRD chunk 11 Screen Inventory names the use case (with no Screen Inventory: every chunk 14 Mockup coverage row whose Use cases cell names it) | `[Screen ID] [Name] ([Figma]([design file URL]?node-id=[node]), [PNG](./mockups/[screen id].png), [HTML](./mockups/[screen id].html))`: the node of the frame named by the screen ID (`9:129` written `9-129`), the screen ID in lower case in the file names, each link only when it exists; in a light run `[Screen ID] [Name] ([Prototype](./[BRD folder]/prototype/[project-slug]-prototype.html#mk-NN))`; NA when none |
| SDD | sdd-unifier | The Owner (§17.X) and Flows (§8.4, §8.5) cells of the use case's row in SDD chunk 03, §7.3 Use Case Traceability | The Owner cell, then the Flows cell, each as written |
| APIs | sdd-unifier | The Entry points and APIs (§15) cells of the same row | Each backticked entry of the Entry points cell, in the cell's order, then the APIs cell as written when it is not `-`; NA when both are empty |
| Events | sdd-unifier | The Events cell of the same row | Each backticked event, in the cell's order; NA when the cell is `-` |
| LLD | lld-unifier | Every `### [KEY]/UC-XX: [Title]` and `### Participates in [KEY]/UC-XX: [Title]` heading in the LLD's `04-implementation/[module].md` (§ 7.8) | `[[module] § 7.8](./[lld folder]/04-implementation/[module].md#[heading anchor])`, or `[[module] § 7.8 (participates)](...)` for a Participates heading; the owner blocks first, then the others; GAP for an active use case (Status Active in SDD §7.3) with no block, NA for one that is not Active |
| Code (backend) | impl-unifier | Every class or method in the main sources whose `@UseCase` value names the use case (one value may name several, comma-separated) | ``` `[module]/[Class]` `[METHOD] [path]` ```: the module is the first package below the application's root package (the package of its main class), the path joins the class and method mappings with constants resolved; ``` `[module]/[Class]` ``` alone when there is no HTTP mapping; each value once; GAP for an active use case with none, NA for one that is not Active |
| Code (frontend) | impl-unifier | Every route with a component whose `data.useCases` names the use case | ``` `/[path]` `[Component]` ```, the full path, joined with its parent routes' paths; NA when the row's Screens cell is NA; GAP when it has a screen and no route names the use case |
| TC (UAT/BAT) | brd-unifier | Every test case in BRD chunk 16 whose Related UC cell names the use case | `[[TC ID]](./[brd folder]/16-uat-bat-test-cases.md#[anchor of its section heading])`; TBD when none |
| Tests (automated) | impl-unifier | Java test classes with `@Tag("[KEY]/UC-XX")` on the class or a method, Jest specs (under the unit test roots) that name `[KEY]/UC-XX`, and the Playwright spec (in the e2e test folder) named `[key]-uc-XX-*.spec.ts` (`[key]` in lower case) | ``` `[TestClass]` ```, ``` `[file].spec.ts` (Jest) ```, ``` `[file].spec.ts` (Playwright) ```; TBD when none |

## Use cases

| UC | Persona | Screens | SDD | APIs | Events | LLD | Code (backend) | Code (frontend) | TC (UAT/BAT) | Tests (automated) |
|---|---|---|---|---|---|---|---|---|---|---|

## Cross-cutting requirements

One row per NFR of BRD chunk 10, sorted by number, then one UI/UX standards row for BRD chunk 11. The APIs, Events, LLD and Code (backend) columns are left out, because their sources map them per use case only.

| Column | Owner | Source and rule | Value format |
|---|---|---|---|
| Requirement | brd-unifier | The NFR's row in BRD chunk 10, with its Business Measure; the UI/UX standards row for BRD chunk 11 | `[[KEY]/NFR-NN](./[brd folder]/10-nfrs.md#[anchor of the heading above the NFR table]) [Business Measure]`; the last row reads `[UI/UX standards (BRD chunk 11)](./[brd folder]/11-summary-and-uiux.md)` |
| Screens | brd-unifier | Every screen whose Serves cell names the NFR | As in the Use cases table; All for the UI/UX standards row; NA when none |
| SDD | sdd-unifier | The Realised in cell of the NFR's row in SDD chunk 14, §18.5 NFR Targets | As written; NA for the UI/UX standards row |
| Code (frontend) | impl-unifier | The routes with a component whose `data.screen` is one of the row's screens | As in the Use cases table; NA when none, and for the UI/UX standards row |
| TC (UAT/BAT) | brd-unifier | Every test case in BRD chunk 16 whose Related UC cell names the NFR; for the UI/UX standards row, whose Related UC cell cites `11 / [section]` | As in the Use cases table; NA when none |
| Tests (automated) | impl-unifier | Java test classes with `@Tag("[KEY]/NFR-NN")` on the class or a method, Jest specs that name `[KEY]/NFR-NN`, and the Playwright specs not named after a use case that the LLD testing chunk (13) maps to the NFR, or to the UI/UX standards | ``` `[TestClass]` ```, ``` `[file].spec.ts` (Jest) ```, ``` `[file].spec.ts` (Playwright) ```; NA when none |

| Requirement | Screens | SDD | Code (frontend) | TC (UAT/BAT) | Tests (automated) |
|---|---|---|---|---|---|

## Findings (GAP)

Endpoints where the APIs column (SDD) and the Code (backend) column disagree for a use case. Path variable names are ignored. The impl-unifier recomputes this table. Each finding goes to its owner as a handoff request; this file does not decide which side is right.

<!-- One row per endpoint (HTTP method and path) on one side only. Use case: `[KEY]/UC-NN`. Endpoint: `` `[METHOD] [path]` ``. Finding: "In SDD chunk 03, no `@UseCase` method for this UC in code", or "`@UseCase` method in code, not in SDD chunk 03 for this UC". With no finding the table keeps the None row. -->

| Use case | Endpoint | Finding |
|---|---|---|
| - | - | None |
