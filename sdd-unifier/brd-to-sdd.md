# BRD → SDD Derivation

This file defines how to derive a Solution Design Document from a Business Requirements Document. It is the bit specific to `sdd-unifier`: it does not exist in `brd-unifier`.

The workflow shape is **SoW → BRD(s) → Pre-SDD → SDD → LLD(s)**. An SDD derives from one or more BRDs (its parents), and one or more LLDs may derive from it (its children). Between them sits the G3-signed Pre-SDD of the same BRDs (`pre-sdd-unifier`). It settles the numbers and the shape the SDD builds on (§ Source BRDs and lineage, Source Pre-SDD, and § Pre-SDD inputs (locked)). This file covers the BRD → SDD step specifically.

---

## One fact, one home (no duplication)

Every fact has exactly one owning document and section. The SDD **references** BRD content. It never restates it:

1. **Reference + delta, never copy.** Business content (glossary terms, scope items, assumptions, wishlist, UC flows) stays in the BRD. The SDD section links to the owning BRD chunk (`../brd-[brd-slug]/NN-....md` § heading, with the BRD key in the link text, e.g. `[REFUNDS 02 § Glossary](...)`) and adds ONLY its own delta: new technical terms, solution-level scope refinements, technical assumptions, architectural wishlist items.
2. **Reference UCs by ID.** Per-service Business Logic cites `KEY/UC-NN` (with the link) for the behavioural contract and writes only the technical realisation, never a restated Main Flow. BRD keys: § Source BRDs and lineage. The link format and where each use case is traced: § Use-case traceability.
3. **Derived views declare their source.** Sections that consolidate (Actors from personas, §16 roles from the matrix, §18 targets from NFRs) are views, not copies: they transform to a different altitude and name the source row/UC they derive from.
4. **Scalar facts live once.** Counts, versions, dates, and targets are stated in their owning section and referenced elsewhere: a restated number is a drift bug waiting to happen.
5. **Restated upstream content is a review defect.** The reviewer flags it as Type `Duplication` with the reference-based rewrite as the Recommended Answer.
6. **Standalone export is the only exception.** When the user explicitly asks for a self-contained SDD for an external party (vendor, formal review), the merge step MAY inline the referenced BRD sections. They are marked `> Inlined from BRD §X for standalone distribution` so the owning home stays clear.

---

## Source BRDs and lineage

An SDD has one or more parent BRDs and zero or more child LLDs, and, when derived from BRDs, one source Pre-SDD. All are listed in chunk 00 § Document Lineage (in COMBINED mode, in the cover section). The master points there instead of repeating them.

### Source BRDs (parents)

| Key | BRD | Version | Link | Covers |
|---|---|---|---|---|
| REFUNDS | Refunds Portal | 1.0 | [refunds-portal-brd-master.md](../brd-refunds-portal/refunds-portal-brd-master.md) | Refund requests, decisions, and payouts |

1. **One row per source BRD**, in the order the user gave them. Every BRD must be finished: a BRD whose master shows a part `Pending` or `In progress` stops the derivation (§ Detecting BRD input form); name the BRD and the missing part. A finished BRD whose cover Status is not `Approved` does not stop it, but the user decides. Say so in one line. Then ask once whether to derive from it, once step 2a has passed (SKILL.md step 2a), so a Pre-SDD stop never leaves the answer unrecorded (recommended: yes, proceed; an answer policy can take it: SKILL.md step 8, Answer policy). When the user proceeds, name it in the part 1 summary and in the step 9 Lineage line (SKILL.md step 9).
2. **Key.** A short name for the BRD, in capitals, taken from its project name: one or two words joined by a hyphen, for example `REFUNDS`, `WALLET`, `RESELLER-PORTAL`. Unique within the SDD. Propose the keys in one line before part 1; once the user has seen them they never change and are never reused.
3. **Every BRD reference carries its key, even when there is only one BRD:** `[REFUNDS/UC-04](...)`, `REFUNDS/NFR-02`, and chunk references such as `[REFUNDS 10 § NFRs](...)` or `[REFUNDS 12 § Technical Inputs for the SDD](...)`. SDD-owned IDs (`API-NN`, `ADR-NN`, `AP-NN`, `INT-NN`, `OI-NN`, risk IDs) carry no key. A BRD ID that follows or sits inside a keyed chunk reference still carries its own key: `[REFUNDS 16](...) REFUNDS/TC-DEC-09`, not `TC-DEC-09`. A label the BRD quotes from its own source (a SoW location such as `TI-01` in REFUNDS 12) is not a BRD ID. Cite it with its chunk reference (`REFUNDS 12 TI-01`), with no key of its own. The label directly follows that plain reference, also inside link text (`[REFUNDS 12 TI-01](...)`). A bare `TI-01` after a link with other text (`[REFUNDS 12 § Technical Inputs for the SDD](...) TI-01`) does not follow that plain reference. BRD IDs are listed one by one, never as a range: `REFUNDS/NFR-01 to NFR-04` leaves `NFR-04` without its key and hides `NFR-02` and `NFR-03` from a search. Steps of one use case may be a range (`steps 3-5`).
4. **Version.** The BRD version the SDD was derived from, or last reconciled against. A newer BRD version is a targeted update (§ Changes after the SDD exists).
5. **Link.** The BRD's master file (chunked BRD) or its combined file. Every link into that BRD starts from the same location.

### Source Pre-SDD

| Key | Pre-SDD | Version | Gate | Link |
|---|---|---|---|---|
| PSDD | Refunds Portal | 1.0 | G3 Approved | [refunds-portal-pre-sdd-master.md](../pre-sdd-refunds-portal/refunds-portal-pre-sdd-master.md) |

1. **One row.** An SDD builds on at most one Pre-SDD: the one whose chunk 00 Source BRDs names the same BRDs as this SDD's (SKILL.md step 2a). Its key is always `PSDD`, and every citation of it is `PSDD/<ID>` with a link (§ Pre-SDD inputs (locked)).
2. **Version and Gate.** The Pre-SDD version this SDD loaded, and the gate its master's **Gate:** line showed then: `G3 Approved` or `G3 Approved with conditions`. Only a signed Pre-SDD is registered as loaded. A light run also registers a Pre-SDD whose gate reads `Light - unsigned`, with that gate (SKILL.md § Light run). A full run treats that row as SKILL.md § Light run, A later full run, says: a targeted update or a documents-chain hop goes ahead, with the unsigned Pre-SDD as one open §4 risk until G3 is signed, and only a full rebuild or a new derivation of the SDD and the SDD sign-off wait for the Pre-SDD's G3 sign-off.
3. **Link.** The Pre-SDD's master (chunked) or its combined file; every `PSDD/<ID>` link starts from the same location. A combined Pre-SDD's file name carries its version, so a new version repoints the Link and every link into that file.
4. **None.** With no loaded Pre-SDD, the one row reads `None - <reason>` in its Pre-SDD cell and `-` in the others. The Pre-SDD cell reads one of these:
   - `None - not derived from a BRD` (TRANSFORM, which does not run step 2a, or an SDD generated without a BRD before every new SDD needed one: SKILL.md step 2).
   - `None - declined` with a link to the `decision-log.md` record (an SDD built before step 2a whose user declined the one-time offer: SKILL.md step 10).
   - `None - not yet run (HR-NNN)` (the request to create or sign the Pre-SDD is still open on the board; the E2E Architect's `Hand-off: Pre-SDD [slug] v<X.Y> is G3-signed` request then loads it: § Changes after the SDD exists).
5. **Checked on every run** on an existing SDD (SKILL.md step 1): the Link resolves, and the Pre-SDD's master (or combined file) gives its current version and gate line. A newer signed version gets one offer ("Pre-SDD has a new version": § Changes after the SDD exists). A row that reads `None - not yet run (HR-NNN)` is checked too: a Pre-SDD of these BRDs that is now signed is loaded through the `Hand-off: Pre-SDD [slug] v<X.Y> is G3-signed` row of § Changes after the SDD exists. A newer version whose G3 is not signed is named in the handoff, and the loaded version stays locked until the new one is signed. The row is lineage: writing or updating it bumps nothing on its own; the content a new version changes does.

### Child LLDs (children)

| LLD | Scope (§13 services) | Direction | Version | SDD version | Link |
|---|---|---|---|---|---|
| Refunds Core | refund-service, payout-service | from-sdd | 1.0 | 1.0 | [refunds-core-lld-master.md](../lld-refunds-core/refunds-core-lld-master.md) |

1. **Written by lld-unifier.** When lld-unifier builds an LLD that reads this SDD (from-sdd, hybrid, partial, or from-code with this SDD given), with or without a source BRD, it adds its own row. The row has that direction in the Direction column. As SDD version it has the SDD version its content reflects, as its references record it (its step 6c). On a later run it updates the row, matched by the Link. That row is the only thing lld-unifier writes into the SDD. A business review (`business-reviewer-unifier`) may also change SDD content. SKILL.md step 10 takes its hand-off.
2. **Checked by sdd-unifier** on every run on an existing SDD (resume, targeted update, e2e refresh), and again before the handoff when the run bumped the version: each Link resolves and each scope service is a row in §13. A sibling LLD whose **Related SDD** line links to this SDD's master, or to its combined file, gets a row if it has none, with the SDD version that LLD's references record (`-` when they record none). A chunked LLD is a `lld-*` folder, read through its master file (the `*lld-master.md` in that folder); a combined LLD is a sibling `LLD-*.md` file. Skip `LLD-*-MERGED.md` files: each is a merged copy of a chunked LLD already registered through its master. The row's Link points at that master or combined file. A row whose LLD is gone, or whose scope names a merged or removed service or anything that is not a §13 row, stays and gets a `[NEEDS CLARIFICATION: ...]`. It is never deleted silently. A row whose SDD version is older than this SDD's current version is out of date. In that case sdd-unifier appends ` (out of date: SDD is now v[X.X]; refresh through lld-unifier)` to its SDD version cell, replacing an earlier such note. It also names the LLD in the handoff. It never writes into the LLD. The LLD's next run rewrites its own row, and clears the note only when the row then names this SDD's current version.
3. **Before any LLD exists**, the table has one row: `None yet`.
4. **A use case reaches its LLD through its owner:** the §7.3 Owner, then the Child LLDs row whose scope names that service.

### Cross-BRD reconciliation (two or more BRDs)

Read every source BRD in full before writing anything, then check them against each other before the architecture questionnaire. Nothing is resolved silently:

| Overlap | Rule |
|---|---|
| The same persona in two BRDs | One actor only if it is the same role; its §7.1 Description names the personas it unifies (`REFUNDS Customer, WALLET Wallet Holder`). Same name but a different role: two actors. |
| The same term with two meanings | A §5 Glossary row per meaning, each linking its BRD's definition and adding only what tells the meanings apart (§ One fact, one home), plus a `[NEEDS CLARIFICATION: ...]`. |
| The same partner | One §12 row whose Notes cite each BRD's integration row. |
| Different measures for the same quality | A §18 target per scope (per BRD or per service), or a `[NEEDS CLARIFICATION: ...]`. |
| Conflicting technical mandates | Not locked. It is asked right after this reconciliation, before the architecture questionnaire: one question per conflict, both sources shown. That way the questionnaire and the ecosystem selection build on the answer. Recommend, in this order: an option that meets both BRDs (for example, scoping each mandate to the services that realise its BRD, when the architecture gives each service its own store); otherwise the option that matches the CLAUDE.md defaults, with the other mandate as the alternative and its tradeoff; otherwise no recommendation, saying why. The choice becomes an ADR and a `decision-log.md` entry, and the ecosystem selection shows the row as decided. |
| A dependency between BRDs (one BRD's rule needs another BRD's data or event, such as points taken back when a purchase is refunded) | The realisation is designed like any cross-service flow (§8.4, events, API contracts) and cites both BRDs. Check it from both sides: every item of data or event the needing BRD expects must be one the providing BRD holds or sends. A gap, in the data itself or in how it reaches the other side, is a `[NEEDS CLARIFICATION: ...]` and a §4 risk. Data the providing BRD does not hold is also a BRD follow-up for both owners (§ Workflow when deriving from BRD, step 11). |
| The same behaviour in two use cases | Each keeps its own §7.3 row (the same owner and entry point are allowed). The overlap becomes an open item for the BRD owners. The author appends it to chunk 18 after the review pass (SKILL.md step 7). The SDD never merges BRD use cases. |
| Conflicting drivers (one BRD an MVP, another at scale) | The architecture questionnaire recommends the walkthrough and names the conflict (SKILL.md step 3b). |
| Phase numbers that disagree for the same delivery (phase-based BRDs) | Asked as a conflict: § Phase-based BRDs. |

### Changes after the SDD exists

| Request | What the skill does |
|---|---|
| "Add BRD <path>" | Register it (a new key, shown to the user) and read it in full. Run the cross-BRD reconciliation, then derive the delta. Its use cases get owner services (existing or new) and §7.3 rows. Its integrations, qualities, and mandates go through the rules above. With a loaded Pre-SDD whose chunk 00 Source BRDs does not name the added BRD, its NFR targets stay `[NEEDS CLARIFICATION: ...]` markers that name the E2E Architect. In that case the update raises the request of SKILL.md step 2a item 5 for the new BRD set, without stopping (one request per blocker). That Pre-SDD's next signed version reaches this SDD as "Pre-SDD has a new version". Back-fill every other chunk the delta makes wrong (`parts-mode.md` § What every part does, step 3). Rerun step 6a. Mark chunk 19 `Stale` if it exists (and chunk 20 by its own rule: SKILL.md step 8c item 5). Bump the version with a Changes Log row whose `Chunks:` list names every chunk changed, or every changed section in COMBINED mode. Then run the delta review (SKILL.md step 7, On an update). |
| "BRD <KEY> has a new version" | A new version whose cover Status is not `Approved` gets the question of rule 1 above first. Update the register's Version (for a combined BRD, whose file name carries its version, also repoint the register Link and every link into that file). Bring every other place in the body that states the version taken in line: the BRD's group row in §7.3 and its rows in §21 (records keep theirs). With two or more BRDs, run the cross-BRD reconciliation on what changed. Then apply what changed in the BRD. New use cases get owners and rows. Rows now `Merged into` or `Removed` change status. A re-titled use case gets its new title and anchor. Every cited `BR-n` and `AC-n` is re-checked against its label: one that moved gets its new position, and a label the reworded rule no longer fits gets new words (the decision log and closed open items are records and keep theirs). Changed rules, integrations, and qualities flow to their sections. Same back-fill, step 6a rerun, `Stale` marking, version bump, and delta review. A version that only carries back a change this SDD already holds is taken as SKILL.md step 9a says. After a business review, the request names the review's tracker. In that case, also read the tracker and run the steps of the business review row (SKILL.md step 10) in the same update and with one version, closing or superseding the items its decisions answer. |
| "Pre-SDD has a new version" | Taken only when the new version is signed (SKILL.md step 2a item 3); found by the Source Pre-SDD check, it is offered once (SKILL.md step 10). Read its chunk 12 first, then the gate line and chunk 11 (SKILL.md step 2a item 2). Update the Source Pre-SDD row (Version, Gate, and, for a combined Pre-SDD, the Link and every link into that file). Bring every other place in the body that states the loaded version in line, §21 included (records keep theirs). Compare its lock list with the values this SDD cites for the loaded version (the Pre-SDD keeps only its current files). Apply each locked item that changed, was added, or was removed where it lands (§ Pre-SDD inputs (locked)). A cited value takes the new value. A design that no longer meets a changed constraint is fixed when one wording is clearly right. Otherwise it becomes an open item for this SDD's owner. The open items owned by the E2E Architect that the request names, whose locked item changed, close as `Adjusted - applied`, each with a Resolution Log row `Settled by PSDD v[X.X]`. The §4 risks of the conditions follow § 12.5 of the new chunk 12. A new condition gets a new risk row. A condition § 12.5 no longer lists keeps its row (risk IDs are never reused), whose Mitigation then says the condition is met in `PSDD v[X.X]`. Same back-fill, step 6a rerun, `Stale` marking, version bump, and delta review, and a `decision-log.md` § Pre-SDD record entry. An E2E Architect answer that keeps an item comes under the same request text with no new version. In that case, nothing in the Source Pre-SDD row or the locks changes, and each item the request names closes as `Rejected` with a Resolution Log row and a `decision-log.md` § Pre-SDD record entry (Answered) of the decision and its reason. When the item names SDD text or a §6 row that breaks the kept locked item, that text is brought in line with the lock in the same update, as SKILL.md step 8 item 3 applies an accepted answer (text that needs a choice becomes a new open item for this SDD's owner). That content change takes the same back-fill, step 6a rerun, `Stale` marking, version bump, and delta review. Otherwise, no back-fill, step 6a rerun, or delta review runs for the keep answer, and nothing bumps (SKILL.md step 10). |
| `Hand-off: Pre-SDD [slug] v<X.Y> is G3-signed` | The E2E Architect's request once G3 is signed. With no SDD yet, or a derivation waiting at the SKILL.md step 2a stop, it starts or resumes DERIVE-FROM-BRD through step 2a, which loads the Pre-SDD. With an SDD whose Source Pre-SDD row reads `None - not yet run (HR-NNN)`, or another `None` reason that no longer holds, it is one update that loads and locks the Pre-SDD (§ Pre-SDD inputs (locked)). The update writes the Source Pre-SDD row and applies each locked item where it lands. It records each conflict as an open item owned by the E2E Architect and each open condition as a §4 risk. It makes one version bump with a Changes Log row naming `PSDD v[X.X]`. Then it runs the same back-fill, step 6a rerun, `Stale` marking, and delta review, and writes a `decision-log.md` § Pre-SDD record entry. The request is `Accepted` when taken and `Done` when finished (SKILL.md § Status board, and step 10). |

**Items the change settles.** Before the delta review, check chunk 18 and the inline markers against the change. An `Open` or `Deferred` item the change answers closes as `Adjusted - applied`, or `Rejected` when the change makes it moot; its Resolution Log row reads `Settled by [KEY] v[X.X]` and links the BRD section. A closed item whose applied design the change overturns is handled in one of two ways. If the change decides the new design, the item keeps its status and its Resolution Log row reads `Superseded by [KEY] v[X.X]`. If the change leaves a design choice open, the item goes back to `Open`, with its Concern updated and a Resolution Log row `Reopened by [KEY] v[X.X]`, and it goes through SKILL.md step 8. A closed item that the change confirms, by answering a marker its Resolution Log row names, keeps its status, with a Resolution Log row `Settled by [KEY] v[X.X]` that names the removed marker and links the BRD section. A marker the change answers is removed, and the design text states the answer. Each gets a `decision-log.md` record that names the BRD version as its source: items under § Clarification register, markers under § Marker register. When a business review settles them (SKILL.md step 10), the source is the review point, linked to the review's tracker.

---

## Use-case traceability (UC-NN links)

These rules apply when the SDD's source BRDs are brd-unifier output. Legacy BRDs with `FR-NN` blocks follow the same rules, with `FR-NN` in place of `UC-NN`. For an SDD with no source BRD, §7.3 keeps its heading and reads `Not applicable - no source BRD.`, and the rest of this section does not apply.

### The link

Every use case the SDD cites is a Markdown link, keyed by its BRD, to that use case's heading in the BRD. The same hygiene binds every BRD reference any run adds or touches, in every file of the SDD (the chunks, the master, and `decision-log.md`). Every `UC-NN`, `NFR-NN`, `TI-NN`, or other ID a source BRD defines carries its BRD key. It also carries its link, wherever § Checks item 6 requires it. Both are added in the same edit that writes or touches the text. This holds wherever the text lives: body chunks, chunk 18 (items, Resolution Log, Reviewer Notes, coverage rows), the master's lines and tables, and the decision-log records:

`[REFUNDS/UC-04](../brd-refunds-portal/06b-use-cases-branch-manager.md#uc-04-approve--reject-refund)`

1. **File.** The BRD file that holds the use case's heading (`## UC-04: ...` in a chunked BRD, `#### UC-04: ...` in a combined one). Find it by reading the BRD, never from a file-name pattern: a small BRD may hold its use cases in `05-user-journeys-and-use-cases.md`.
2. **Path.** Relative from the SDD file to that BRD's location in the Source BRDs register. SDD chunks and a merged SDD sit in `./sdd-[project-slug]/`, so a sibling chunked BRD is `../brd-[brd-slug]/...` and a sibling combined BRD is `../BRD-[BrdName]-v[X.X].md`. A combined SDD sits next to those folders, so the same targets are `./brd-[brd-slug]/...` and `./BRD-[BrdName]-v[X.X].md`.
3. **Anchor.** Built from the heading text with GitHub's rules. Lowercase it. Drop every character that is not a letter, digit, space, hyphen, or underscore. Turn each space into a hyphen. Hyphens are never merged: `UC-04: Approve / Reject Refund` gives `#uc-04-approve--reject-refund`. Build it from the heading in the BRD file, never from a title in a table.
4. **Parts of a use case.** After the link, name the part with brd-unifier's citation grammar: `step 5` (Main Flow step), `A1` or `E2` (alternate or exception flow), `BR-2` (2nd business rule), `AC-3` (3rd acceptance criterion). `BR-n` and `AC-n` are positions, so they always carry a short label: `[REFUNDS/UC-04](...) AC-3: customer is notified`. Example: `[REFUNDS/UC-04](...) E1`.
5. **Merged or removed use cases.** A use case the BRD Use Case Summary marks `Merged into UC-NN` or `Removed: [reason]` has no detailed block. Link it to the `## Use Case Summary` heading (`#use-case-summary`) in the BRD file that holds it: `05-user-journeys-overview.md` in a chunked BRD, `05-user-journeys-and-use-cases.md` in a small one, or the combined file.
6. **Diagrams and the §7.3 Status cell.** Inside Mermaid blocks a use case is the plain keyed ID in a quoted label (`UC04(("REFUNDS/UC-04"))`), with no link. The links live in the text around the diagram (its Summary, or the `**Use cases:**` line under a §8.4, §8.5, or §24.8 heading) and in §7.3. The §7.3 Status `Merged into KEY/UC-NN` is plain too: that use case's own row carries its link.
7. **The IDs belong to the BRD.** The SDD cites them exactly as the BRD writes them, behind the BRD's key. It never renumbers a use case, never reuses an ID, and never creates one. Behaviour the design needs that no BRD use case covers is a `Missing scenario` open item (chunk 18, appended by the author after the review pass: SKILL.md step 7), not a new `UC-NN`. Behaviour the design does not need (new scope that no source states) is not an open item. It is an optional scope proposal in chunk 18 Reviewer Notes (SKILL.md step 7). A phasing-boundary item of an older BRD is neither (§ Phase-based BRDs, rule 2). Platform behaviour with no business use case (for example, key rotation) carries no UC reference.
8. **Links inside the SDD.** In §7.3, the owner service links to its `13x` chunk and a flow links to its §8.4 or §8.5 heading in chunk 05. In COMBINED mode these are anchors to the headings in the same file.

### Where the use cases are cited

| Chunk and place | What it cites | Role |
|---|---|---|
| 09 §13, column `Use cases (BRD)` | The BRD use cases the service owns | Home of ownership. Every active use case has exactly one owner service. |
| 05 §8.4 and §8.5, a `**Use cases:**` line under each diagram heading | The use cases the diagram shows, or `None - platform flow` | Home of flow coverage |
| `13x` List of APIs, and the Input table for a trigger | Nothing new: its method and path, or its `Schedule:` or `Event:` trigger, are the entry points §7.3 names | Home of entry points |
| `13x` Business Logic and Error Handling | Each owned use case with the part it realises (`step 5`, `A1`, `E1`, and `BR-n` or `AC-n` always with its short label, e.g. `AC-3: customer is notified`) | The technical realisation. Never a restated Main Flow. |
| 10 §14.5, the "when" in "what · when · why", and the §14.10 When column | The use case step that fires the event (integration or in-process) | Home of use case to event |
| 11 §15.2 `Use case ref` and each contract's Purpose | The use case the call serves | Home of use case to API contract |
| 12 §16.10 Source | The use case or BRD matrix row a capability traces to | Home of use case to capability |
| 19 §24.8, a `**Use cases:**` line under each saga | The use cases the saga realises | A view. Traces to §7.3. |
| 03 §7.3 | All of the above, one row per BRD use case | The consolidated view (below) |

### §7.3 Use Case Traceability

One row per BRD use case, including the rows a BRD marks `Merged into` or `Removed` and the use cases of every phase (a phasing-boundary item of an older BRD has no use case yet, so no row: § Phase-based BRDs, rule 2). Rows are grouped by source BRD, in the order of the Source BRDs register. Each group sits under a group row that names the BRD (data source) with its version and a link to its master or combined file (its Source BRDs Link), for example `| **[Refunds Portal v1.0](../brd-refunds-portal/refunds-portal-brd-master.md) (REFUNDS)** | | | | | | | |`. Inside a group, rows follow that BRD's Use Case Summary. It is a consolidated view: every column is read from its home. It never states a mapping that its home does not state.

| Column | Read from | Content |
|---|---|---|
| Use case (BRD) | BRD Use Case Summary | `[KEY/UC-NN](link)` |
| Title | BRD Use Case Summary | The short title, exactly as the BRD writes it |
| Owner (§17.X) | 09 `Use cases (BRD)` | The owner service, linked to its `13x` chunk once that chunk exists (plain text before) |
| Entry points | `13x` List of APIs (a trigger: the Input table of the `13x` that handles it, whose row cites the use case: § The trigger tie) | Method and path exactly as that list writes them, or the trigger (`Schedule: [name]`, `Event: [EVENT_NAME]`), with the service named when it is not the owner |
| Flows (§8.4 / §8.5) | 05 `**Use cases:**` lines | Links to the workflow and sequence headings, or `-` |
| APIs (§15) | 11 §15.2 `Use case ref` | The `API-NN` IDs, or `-` |
| Events (§14) | 10 §14.5 "when" and the §14.10 When column | The events its steps fire, or `-`. An event the use case only handles (a listener that realises one of its parts, such as a business rule) is an `Event:` trigger in Entry points instead (§ The trigger tie) |
| Status | BRD Use Case Summary, the marker that opens the use case's Description cell | `Active` when there is no marker; otherwise `Merged into KEY/UC-NN` (keyed) or `Removed` (the reason stays in the BRD) |

- **Parts.** Part 1 writes every row with Use case, Title, Owner, Flows, and Status. Entry points, APIs, and Events read `Pending (part 2)` until part 2 fills them, right after chunk 11 and before step 6a. A `whole` run and COMBINED mode fill every column in one pass.
- **Gaps are markers, never blanks.** An active use case with no owner or no entry point gets `[NEEDS CLARIFICATION: ...]` in that cell, for example `[NEEDS CLARIFICATION: owner service for REFUNDS/UC-07]`. Such a marker is always an E3 dependency (service ownership and entry points), so it blocks the e2e gate (SKILL.md step 8b, E3). Flows, APIs, and Events may be `-`.
- **Merged or removed rows** show `-` in every mapping column.
- **The trigger tie.** A trigger realises a part of a use case when the `Event` or `Schedule` row of a `13x` Input table says so. The row names one trigger and cites the part it realises as a keyed link (a step, `BR-n`, `E1`, or `AC-n`), for example `| Schedule | payout-retry | ... ([REFUNDS/UC-04](...) E1) |`. One trigger gets one row, which cites every use case part it realises (several use cases when it realises parts of several). A row that lists several events cites none. That row is the tie's only home. A trigger is an Entry points value of every use case its row cites, in the owner's service or another (with that service named), and of no other. An event the cited use case itself fires (its Events value) is not one of its entry points.

### Checks

SKILL.md step 6a runs these checks; the parts exit checklists and the handoff report them.

1. Every use case of every source BRD has exactly one §7.3 row, under its BRD's group, with its title as the BRD states it and its status derived from the BRD's Description marker (`Active`, `Merged into KEY/UC-NN`, or `Removed`). No row cites an ID its BRD does not have.
2. Every active use case has exactly one owner in 09 (or a marker in its Owner cell), and every use case in a 09 `Use cases (BRD)` cell has its §7.3 row naming that service.
3. The owner service's `13x` Business Logic cites every use case it owns.
4. Each entry point exists, exactly as written, in the List of APIs of the service it names (a `Schedule:` or `Event:` trigger, in that service's Input table, on a row that cites the use case). In the other direction, every `Event` or `Schedule` Input row of every `13x` that cites a use case appears in that use case's Entry points, with its service named when it is not the owner, unless the event is one the use case fires (§ The trigger tie). Check the whole set in one pass, not one trigger at a time. Flows match the 05 `**Use cases:**` lines, APIs match §15.2, and Events match the §14.5 citations and the §14.10 When column, in both directions.
5. Every UC link resolves: the file exists at that relative path, and the anchor equals the one built from the real heading in that file.
6. Every BRD reference in the SDD carries a key from the Source BRDs register, and its link points into that BRD's location. The check reads every file of the SDD: chunks 00 to 19, the master (its E3 marker inventory included), and `decision-log.md` (in COMBINED mode, the file, its cover's E3 marker inventory included, and `decision-log.md`), the text inside `[NEEDS CLARIFICATION: ...]` and `[TBD - EXTERNAL: ...]` markers included. It covers every `UC-NN`, every `NFR-NN` (`REFUNDS/NFR-02`), and every source label such as `TI-NN` (`REFUNDS 12 TI-01`: § Source BRDs and lineage, rule 3). Outside Mermaid blocks and HTML comments, every use case citation is a link (check 5 resolves it). Inside a Mermaid block it is the plain keyed ID, and a §7.3 `Merged into KEY/UC-NN` Status stays plain (§ The link, item 6).
7. Each data item that an acceptance criterion or business rule cited in the owner's Business Logic names (who changed a value, the old and new values) maps to a field in the serving contract (an `API-NN`, a List of APIs response, or an event payload) and to a column in the owner's Tables Design. A data item with neither is a finding, or a `[NEEDS CLARIFICATION: ...]` marker.
8. Each service whose §7.3 row needs an `API-NN` is in that contract's §15.2 Consumer (caller) cell (chunk 11 §15.2, Callers).

### SDDs derived before these rules

An SDD that has no § Document Lineage, or an SDD derived from a brd-unifier BRD that has no §7.3, was written before these rules. On its next resume or targeted update, do what was asked, then offer once to add them. For an SDD derived from a brd-unifier BRD: the Source BRDs register with a key for its BRD, the key on every BRD reference, the Child LLDs table, the 09 column, §7.3, the `**Use cases:**` lines, and links on the existing UC references. For an SDD with no source BRD: only § Document Lineage, with Source BRDs reading `None - generated without a BRD` and the Child LLDs table, nothing else. If the user accepts, it is a content change of that update (SKILL.md § Output conventions, Versions). Never add it without asking.

---

## What the BRD gives you (read this BEFORE walking the field mapping)

Each BRD (`brd-unifier` output) is **business-language only**: it states the WHAT. Everything technical is this skill's job. With several source BRDs, every input below is read from each of them and cited with its BRD key. The BRD's load-bearing inputs for derivation:

| BRD input | Where it lives | How it steers the SDD |
|---|---|---|
| **User journeys & use cases (UC-NN)** | Chunked: `05-user-journeys-overview.md` + `06a-use-cases-[persona].md`, `06b-…`; combined: `# User Journeys & Use Cases` | The core behavioural contract. Each UC has an actor, detailed Main Flow steps, alternate/exception flows, business rules, and acceptance criteria. UCs seed §7.2 Use Case Diagram, drive service decomposition (each gets one owner service in §13), fill per-service Business Logic, and are traced one row each in §7.3 (§ Use-case traceability). |
| **Users & Use Cases Matrix** | Chunked: `07-users-use-cases-matrix.md`; combined: `# Users & Use Cases Matrix` | The authorization contract: persona × UC with Yes/- cells and conditional footnotes. Seeds §7.1 Actors, the §16 Centralized User Roles & Authorities catalogue, per-service authorization notes in §17.X Constraints, and role definitions in §11 Cross-Cutting Security. |
| **Technical Inputs for the SDD** | Chunked: `12-appendix-and-wishlist.md` § Technical Inputs; combined: `# Appendix` § Technical Inputs | Source technical mandates parked **verbatim** by brd-unifier (named technologies, protocols, architecture rules, concrete technical targets). Highest-fidelity technical signal: seeds §6 Ecosystem Overview and **overrides CLAUDE.md defaults** where they conflict (a default that comes from a project file is also raised as an open item: § Project files and the BRD). May be absent. Then CLAUDE.md defaults + architect input carry §6. |
| **Business-language NFRs** | Chunked: `10-nfrs.md`; combined: `# Non-Functional Requirements` | The BRD states the what ("highly available", "handles seasonal peaks") with business measures. The SDD **quantifies** each into technical targets (§18; a recovery NFR's RPO and RTO: §8.6.4) and realisation decisions (§8, §11). Every quantification the BRD doesn't imply is `[NEEDS CLARIFICATION: ...]` or an architect ask. NFRs are also evidence for the architecture questionnaire and the ecosystem selection recommendations (SKILL.md steps 3b and 3c). |
| **Business-level integrations** | Chunked: `08-integrations.md`; combined: `# Integrations` | Partner, purpose, information exchanged, direction, criticality. The SDD **enriches** each partner into a §12 row: What (System) and Purpose from the BRD, a Notes link to the BRD row, and the SDD-only fields (How with protocol, mode, and data format; When; Auth; Timeout; Rate Limit; Retries & Backoff; Fallback). |

**Legacy BRDs (pre-restructure template):** older BRDs may carry a `Specs` section (`12-specs.md` / `# Specs`) and/or a `Technical Implementation Expectations` section, and FR-NN blocks instead of UC-NN. Consume them. Specs.Tech Stack / Technical Implementation Expectations rows go verbatim into §6 (they override CLAUDE.md defaults). Specs.Roadmap informs §13 phasing. Specs.Project Type answers the intake question. FR blocks map like UC blocks (the `How` plays the role of the Main Flow). Note "legacy BRD sections consumed" in the handoff summary. The Specs section is **owned by `lld-unifier` now**: it is never authored into the SDD, regardless of whether the BRD had one.

---

## Pre-SDD inputs (locked)

A loaded, G3-signed Pre-SDD (SKILL.md step 2a) settles the numbers and the shape this SDD builds on. In a light run, a loaded `Light - unsigned` Pre-SDD is applied the same way (SKILL.md § Light run). The SDD reads its chunk 12, the handoff guide, for the content, and the master's gate line and chunk 11 for the gate. Chunk 12 § 12.2 lists each locked item with what it measures, its value, its status, its owner, and the SDD places it lands in. It then lists the calculations §18 cites, the target-shape decisions, and the landing table. Each locked item is applied in its place as cited evidence or a constraint, `PSDD/<ID>` with a link, and is never recomputed, restated beyond the cited value, or edited (SKILL.md principle 20). The lock is on numbers and shape, never on the SDD's own questions.

| SDD place | How the SDD applies it |
|---|---|
| Project Type (SKILL.md step 3a) | Pre-filled from `PSDD/HDR-07`, the classification, and cited on the `**Project Type:**` line. A brownfield Pre-SDD with no codebase to extend gives Greenfield, and §1 carries the migration context. |
| Q3 (SKILL.md step 3b) | The evidence for load and availability, cited as `PSDD/<ID>`. Q3 stays the SDD's choice. |
| Q7 | Chosen within the isolation level of `PSDD/DAT-07` (`architecture-questionnaire.md` § Under a loaded Pre-SDD). |
| Q8 | The hosting target (cloud, on-prem, or hybrid; a named provider only when it is a hard constraint) is locked: the §6 Compute / Infra row carries it with Source `Pre-SDD (PSDD/<ID>)`. The runtime option stays the SDD's. |
| §6 Notes | Each row a locked item constrains carries the constraint in its Notes (SKILL.md step 3c item 9); the data-store row carries the store kind of each data workload (`PSDD/DAT-01`). A product that breaks one is an open item owned by the E2E Architect. |
| §8.3 | The high-level architecture follows the hosting, data, integration, and network shape: the data workloads and their store kind (`PSDD/DAT-01`), and the external dependencies with the partner quotas, latencies, SLAs, maintenance windows, and rate limits they impose (`PSDD/INT-03`). |
| §8.6 and §8.7 (chunk 05a) | §8.6 follows the hosting target, the topology, the availability targets, the failure scopes, the residency, and the client and edge locations. §8.6.4 holds the RTO and RPO per failure scope, with the DR strategy of each scope and the restore granularity. The storage redundancy meets the durability and correctness targets (`PSDD/REL-10`). §8.7 follows the network constraints, the threat posture, encryption in transit, and privileged access. Each is cited as `PSDD/<ID>` and locked (§ SDD-only sections, §8.6 / §8.7, the Pre-SDD row of its input table). Q7 and Q8 keep feeding them within the lock. |
| §11 | The cross-cutting defaults follow the DR strategy, the data classification, residency and retention, the isolation level, the security obligations, the business prohibitions and obligations (BUS-07, BUS-08), and the durability and correctness targets (REL-10). The deployment default follows the release, rollback and freeze rules (`PSDD/OPS-03`), and the observability default the log, trace and metric rules (`PSDD/OPS-05`). |
| §18 and §18.5 | §18 cites the `PSDD/CALC-NN` values from the calculations table of chunk 12 § 12.2, each linked to its chunk 04 anchor, and never recomputes them. The per-service breakdown stays the SDD's. Each §18.5 row cites the entry that settles its BRD NFR's target (§ Field mapping table, the NFR row). §18 also sizes within the partner quotas and latencies (`PSDD/INT-03`) and for the peak simultaneously active users (`PSDD/CAP-03`). It measures its latency targets where `PSDD/CAP-08` says, with what counts as a failure. A §18.5 latency row states that measurement point. A durability or correctness NFR takes its target from `PSDD/REL-10`. The tests that prove the targets are those of `PSDD/OPS-08`. Where `PSDD/REL-01` names a service window, the row states the allowance inside that window, never `PSDD/CALC-13` or `PSDD/CALC-14`, which count every hour. |
| §19 | The environments follow the DR strategy and the environment list. The names of that list (`PSDD/OPS-04`) replace the template's names in §8.6.2, §11.3, and §19. |
| §20 | The runbook follows the DR strategy, the recovery sequence, the failover authority, and the restore granularity. The restore and failover drills follow `PSDD/REL-09`, and the release and rollback steps `PSDD/OPS-03`. |

- **Left to the SDD:** products and versions, the provider when the business made none a hard constraint, the architecture style (Q4), communication (Q5), data ownership (Q6), the schema strategy per service within the isolation level, the integration mechanism, detailed DR procedures and failover mechanics, per-service sizing, and every other design choice (the Pre-SDD's chunk 12 § 12.4).
- **ADRs.** In the Standard's terms, ADR-PERF-001 (workload processing model), ADR-INT-001 (integration reliability), and ADR-IAM-001 (identity and tenancy) are SDD decisions. The SDD writes each as an ADR in chunk 06 (its own `ADR-NN`), citing the Pre-SDD answers that drive it as `PSDD/<ID>`, as the Pre-SDD's chunk 12 § 12.4 points to them. ADR-DR-001, ADR-DATA-001, the hosting part of ADR-PLATFORM-001, and ADR-MIG-001 when it exists are Pre-SDD decisions. The SDD cites them (`PSDD/ADR-DR-001`) and never rewrites them.
- **Conditions, exceptions, and unknowns.** Each open condition becomes a §4 risk citing `PSDD/COND-NN`, with its owner and due date read through the link. An exception or an unknown that chunk 12 § 12.5 lists, and an entry the lock list shows as `TBD` or `Open`, stays open. The section that relies on it carries a `[NEEDS CLARIFICATION: ...]` that cites it and names its Pre-SDD owner (for an entry, the Owner column of the lock list; for an exception or an unknown, § 12.5). The SDD designs around it and never fills it. E3 judges the marker like any other (SKILL.md step 8b).
- **A disagreement** with a locked item is an open item owned by the E2E Architect plus a handoff request, never an edit (SKILL.md principle 20).
- **Links.** A `PSDD/<ID>` link points into the Pre-SDD as its chunk 12 § 12.7 states (a register row to its row heading, a calculation to its chunk 04, a condition to its chunk 11), from the location of the Source Pre-SDD Link.
- **A new version** is taken as § Changes after the SDD exists says ("Pre-SDD has a new version").

---

## Project files and the BRD

SKILL.md principle 19 says which project files are read, what a conflict does, and what the handoff reports. This section adds what is specific to a BRD.

1. **Compare before the ecosystem selection.** Read the project files with the BRDs and compare them with every Technical Input and with every other BRD statement that sets a technical or UI/UX choice. Do it before the ecosystem selection (SKILL.md step 3c), so the table shown there can note each conflict.
2. **The BRD text stands until the item is decided.** A Technical Input stays `BRD-mandated` and locked, and the project file is not applied to that statement. After the review pass the author raises one open item per conflict (SKILL.md step 7, Author items). Its Where is the SDD section the conflict lands in (for example, the §6 row). Its Type is `Inconsistency`. Its Concern names the project file with its section and the BRD side as a keyed link (`[REFUNDS 12 TI-01](...)`: § The link). The options are to keep the BRD's text or to follow the project file.
3. **Following the project file overrides a BRD-mandated row.** It gets an ADR in §10 and a note in the handoff, as SKILL.md step 3c item 5 says. This skill does not edit the BRD.

---

## Phase-based BRDs

A source BRD is phase-based when its Use Case Summary has a `Phase` column. Every brd-unifier BRD now has one: each use case of every phase is written in full and carries its phase, and so does every chunk 04 scope item, for example `Loyalty points (Phase 2, Q2-2027)`. Inside the BRD a phase is written `Phase 1`, `Phase 2`, ..., and a scope item's phase label takes that form. A bare `Pn` on a BRD scope item is read as a phase only when the BRD is phase-based (the BRD's to-do uses a bare `P1` for a priority). The SDD writes the same phase as `Pn`: `Phase 2` in the BRD is `P2` in the SDD. A value tagged `(proposed)` is read as its phase; the BRD's own marker keeps the question open. Phase, Priority and Complexity have their home in the BRD's chunk 05: the SDD never restates Priority or Complexity, and writes a phase only where a template has a Phase column (rule 4). A BRD with no `Phase` column is read as the rest of this file says.

Phases are project-wide: every source BRD of one SDD uses the same phase numbers, the project's phase plan. Two phase-based BRDs whose phase numbers disagree for the same delivery (for example, the same roadmap period is `Phase 1` in one and `Phase 2` in the other) are a cross-BRD conflict (§ Source BRDs and lineage, Cross-BRD reconciliation). It is asked before the architecture questionnaire, with both BRDs' labels shown, and never resolved silently. The question carries no recommendation, since the phase plan is the project's to state, so an answer policy never answers it (SKILL.md step 8, Answer policy).

1. **Design every use case, whatever its phase.** A later phase is never a reason to leave a use case out of the design or to list it in §2.2. Services, events, and contracts are derived for all the use cases the BRD has, under the rules that already hold:
   - A service serves a use case or a platform concern (`parts-mode.md`, part 1 exit checklist).
   - No per-service spec comes from the BRD alone (§ SDD-only sections, §17.X).
   - §7.3 has one row per BRD use case (§ Use-case traceability).
2. **An older BRD can leave a phasing boundary.** A BRD written under the retired `phase=N` option may hold later-phase scope items whose phase has no use case yet. These items, and only these, are the phasing boundary. Such an item gets no service, event, contract, or §7.3 row until a BRD version adds its use cases. §2 cites these items as the phasing boundary. It has one §2.2 Out of Scope line per later phase (`P2`, ...). The line links its scope items in the BRD (reference + delta, never restated). It says they are designed once a BRD version adds their use cases. Such an item is neither a `Missing scenario` open item nor a scope proposal.
3. **Every phase is a driver.** The use cases of every phase, and any phasing-boundary items, count as drivers for the architecture questionnaire (`architecture-questionnaire.md` § The flow) and for ADR-01's extraction or consolidation trigger.
4. **Phase columns carry the phase of what exists.** The Phase columns the templates already have hold `Pn` values: a §14.4 topic takes the phase of the use cases it serves (the earliest, when they span phases), and the §14.5 sub-section headings and the §24.1 Service Landscape follow §14.4. No Phase value names a phase that has no use case yet.
5. **The boundary closes.** A BRD version that adds the missing use cases of a phasing-boundary item is taken as "BRD <KEY> has a new version" (§ Changes after the SDD exists). Its use cases are derived like any new ones. The back-fill removes that phase from the §2.2 phasing boundary.

---

## What derivation is, and is not

**Derivation IS:**

- Reading the BRD in full.
- Auto-filling SDD sections that have direct BRD analogues (Glossary, Personas → Actors, Integrations, Scope, NFRs context).
- Producing an SDD skeleton with all section headings present, in template order.
- Flagging SDD-only sections (ADRs the architecture questionnaire, the ecosystem selection, and the stated defaults do not settle, Cross-cutting overrides per service, Operations Runbook procedures) with `[NEEDS CLARIFICATION: ...]` markers naming the specific decision needed.
- Taking the architecture style from the architecture questionnaire (SKILL.md step 3b), then falling back to the project defaults (SKILL.md step 3c) for the stack, adapted to that style (Java 21, Spring Boot 3.5+, PostgreSQL 17+, UUIDv7, Kafka on-prem or SNS+SQS on AWS, Keycloak, Angular 17+ standalone) for the Ecosystem Overview when the BRD's parked technical inputs don't override, always confirmed through the ecosystem selection flow (SKILL.md step 3c).

**Derivation IS NOT:**

- Inventing technical decisions the architect hasn't made.
- Producing per-service detailed specs from use cases alone. UCs describe behaviour; per-service detailed specs describe implementation choices (DB schema, API list, event model). The leap requires architect input. The one exception is the endpoint that starts an owned use case: its method and path are proposed, never its fields (§ SDD-only sections, §17.X).
- Fabricating performance numbers from business-language NFRs. Business measures carry over as context; the technical targets in §18 need architect input or explicit derivation flags.
- A finished SDD. The output is an architect-ready skeleton.

---

## Detecting BRD input form

Each source BRD arrives in one of two forms; detect each one on its own:

### Chunked form (brd-unifier output)

The user points the skill at a folder. Recognise it by:

- Folder path matches `brd-*/` (kebab-case slug after `brd-`).
- Contains 14+ files with names like `00-cover-and-changelog.md`, `01-executive-summary-and-context.md`, `02-glossary-assumptions-facts.md`, `03-definitions-and-domain-concepts.md`, `04-scope-and-personas.md`, `05-user-journeys-overview.md`, `06a-use-cases-*.md` (one or more), `07-users-use-cases-matrix.md`, `08-integrations.md`, `09-reporting-and-analytics.md`, `10-nfrs.md`, `11-summary-and-uiux.md`, `12-appendix-and-wishlist.md`, `13-open-items-and-clarifications.md`. Newer BRDs also carry delivery chunks: `14-todo.md` always, and `15-implementation.md`, `16-uat-bat-test-cases.md`, `17-for-ppt.md` only once the BRD's to-do has been fully cleared (see the reading order below for how each is treated). (Legacy chunked BRDs use `05-fr-overview.md`, `06a-fr-*.md`, `07-integrations.md`, `10-summary-uiux-tech.md`, `12-specs.md`. Same logical reading order.)
- Each file begins with `<!-- CHUNK: NN ... PART OF: BRD - ... -->`.

**Reading order:** numeric (00, 01, 02, 03, 03a, 03b, 04, 05, 06a, 06b, 06c, 07, 08, 09, 10, 11, 12, 13). Multi-letter chunks (`06a`, `06b`) are read alphabetically within their numeric prefix.

**Unfinished BRD.** If `[brd-slug]-brd-master.md` shows a generation part that is `Pending` or `In progress` (brd-unifier writes BRDs in parts), the BRD is not finished. Stop, tell the user which part is missing, and do not derive an SDD from it. A BRD folder from an earlier brd-unifier version may name the master plain `brd-master.md`: read it the same way, and link it under that name until brd-unifier renames it.

**Delivery chunks (14-17) are not BRD requirements.** They are derived from chunks 00-13 by `brd-unifier` and never add a requirement:

- **Skip** `14-todo.md` (product-manager checklist) and `17-for-ppt.md` (presentation and video brief) entirely. They are also never part of a merged or combined BRD.
- Read `15-implementation.md` and `16-uat-bat-test-cases.md` **as input context only**, after chunk 13, when they exist (see the field mapping table). They are absent until the BRD's to-do is cleared; their absence is not a gap. In a combined or merged BRD they are the `# Implementation Plan` section and the `# UAT/BAT Test Cases` section (in a merged file the second heading carries the project name: `# [Project Name] - UAT/BAT Test Cases`).
- Read 15 and 16 as current only when their status is `Up to date`: the State column of `[brd-slug]-brd-master.md` for a chunked BRD, or the `**Plan status:**` and `**Suite status:**` lines for a combined BRD, which has no master. A `Stale` or `Provisional` one is read with care and named in the handoff.
- If a delivery chunk and the BRD body disagree, the body wins; note the discrepancy in the handoff.

A legacy unnumbered `uat-bat-test-cases.md` in a BRD folder gets the same treatment as chunk 16 when the folder has no `16-uat-bat-test-cases.md`. When both exist, read only chunk 16: brd-unifier regenerated the suite from the legacy file, which it keeps only as input.

**The BRD decision register (`decision-log.md`) is not a BRD requirement.** It is brd-unifier's decision history. Do not map it into any SDD section and do not import its narration. Read it only to understand why a BRD rule exists when that matters for a design choice (for example, to write the context of an ADR); the rule itself is always cited from the BRD chunk that is its `Rule home`. The SDD keeps its own `decision-log.md` for SDD decisions.

**Treat each BRD as one logical BRD.** Do not produce one SDD per chunk. Read all chunks of every source BRD first, build one unified mental map, then write one SDD.

### Combined form (single BRD .md file)

The user points the skill at a single `.md` file. Recognise it by:

- Filename starts with `BRD-` (e.g., `BRD-WalletManagement-v1.0.md`) OR the file's section headings match the BRD template (5+ of: Executive Summary, Background, Business Objectives, Glossary, Assumptions / Constraints, Facts, Challenges, Dependencies, Definitions & Important Details, Project Scope, Personas, User Journeys & Use Cases, Users & Use Cases Matrix, Integrations, Reporting / Analytics, Non-Functional Requirements, Summary, UI/UX Expectations, or their legacy equivalents Functional Requirements / Technical Implementation Expectations).

**Read in full** before writing anything.

### When both forms exist for the same project

Prefer the chunked form (it is the editable source-of-truth in the user's workflow). If both are clearly the same BRD at the same version, use the chunked one. If the versions differ, use the higher version and note the discrepancy in the handoff.

---

## Field mapping table

This is the authoritative mapping. Each row says: BRD source section → SDD destination section + a note on transformation.

| BRD section | SDD destination | Transformation note |
|---|---|---|
| Cover & Changelog | §0 Cover & Changelog (regenerated) | New SDD has its own version (v1.0). Fill § Document Lineage: one Source BRDs row per BRD (key, name, version, link to its master or combined file, what it covers), the Source Pre-SDD row (the loaded Pre-SDD: § Source BRDs and lineage, Source Pre-SDD), and the Child LLDs table (`None yet`). New Changes Log entry: "Initial SDD draft, derived from [KEY] v[X.X] (and [KEY] v[X.X]) via sdd-unifier." |
| Executive Summary (BRD) | §1 Executive Summary (SDD) | Recast as **technical** summary. Drop business framing; lead with what the system *is technically*, the architecture style at a glance (placeholder if undecided), and the key technology pillars. The BRD's exec summary becomes input, not output, and later distils into the LLD's Specs Mission (lld-unifier reads §1 for it). |
| Background and Context / Problem Statement | §1 Executive Summary context paragraph | Optional: only carry if it informs technical decisions. Otherwise leave it to the BRD link in § Document Lineage. |
| Business Objectives | §1 Executive Summary "Key technical bets and trade-offs" | Translate each business objective into a technical implication (e.g., "300+ tenants by Y2" → "horizontal scalability is a primary NFR; multi-tenancy strategy is a critical decision"). |
| Glossary | §5 Glossary | **Reference + delta.** One line linking the BRD glossary (`../brd-[brd-slug]/02-glossary-assumptions-facts.md`), then ONLY new SDD-specific technical terms (architecture style names, infra components). Business terms are not restated. |
| Assumptions / Constraints | §3 Assumptions | **Reference + delta.** Link the BRD assumptions; list ONLY new technical assumptions. A BRD assumption that is really a risk becomes a §4 Risk row referencing the BRD assumption by number. |
| Facts | Distributed: §1 Executive Summary, §6 Ecosystem Overview, §8.1 Architecture Style.Why | Facts often carry technical implications. Classify each into the section it most informs. |
| Challenges | §4 Risks | Convert each challenge to a risk row: assign Likelihood (L/M/H), Impact (L/M/H), Mitigation (paraphrase from BRD if stated; otherwise `[NEEDS CLARIFICATION: mitigation strategy for R-NN]`), Owner (`[NEEDS CLARIFICATION: risk owner]`). |
| Dependencies | §12 Integrations + §4 Risks (for hard dependencies) | Each external dependency becomes an Integration row. If the BRD marked a dependency as Hard with a real concern, also add it to Risks. Its `Needed before` cell (the build of a use case, BAT sign-off, or go-live) says when it must be in place. One needed before BAT sign-off or go-live is also a launch condition: name it as a gate in the §11.3 promotion path. |
| Definitions & Important Details | Distributed: §6 Ecosystem Overview hints, §13/§17 per-service Business Logic & DB Modeling cues | The BRD's deep-dive section and the highest-value source for decomposition. Domain concepts often map to bounded contexts (services, DDD default). Business lifecycles map to per-service `Business Logic → State machine` and often imply domain events for the §14 event catalog. Concept structures inform per-service DB Modeling (conceptually: the schema is architect work). |
| Project Scope (In Scope / Out of Scope) | §2 Scope (In / Out) | **Reference + delta.** Link the BRD scope; state only the solution-design-level refinements (technical items in/out, and an older BRD's phasing-boundary items: § Phase-based BRDs, rule 2). BRD scope items are cited by their bullet, not restated. |
| Personas / Actors | §7.1 Actors | Each persona becomes an Actor row. Add `Type (Human / System)` classification: usually all BRD personas are Human; supplement with System actors derived from Integrations (each external system that calls in is also a System actor). |
| User Journeys (per-persona narratives) | §7.2 Use Case Diagram input + §8.4 Workflow Diagrams | Each journey seeds a workflow diagram candidate (inline Mermaid). The BRD's Summarized Workflow is the first §8.4 diagram to re-express technically. |
| Use Case Summary + Detailed UC blocks (UC-NN) | §7.2 Use Case Diagram (UC IDs only) + §7.3 Use Case Traceability (one row per UC) + §13 `Use cases (BRD)` column (owner service) + distributed: §17.X per-service Business Logic, API list, Event Model | Each UC keeps its ID into the SDD's use case model: **cited by ID + link, never restated** (link format and tracing rules: § Use-case traceability). The UC's Main Flow + Alternate/Exception Flows inform the Business Logic of the service that owns it (write the technical realisation, reference `UC-NN` for the behavioural steps). Acceptance Criteria translate to API contract notes and possibly event names (which land in the §14 catalog). Exception flows seed error-handling design. **This is the heaviest derivation work** and produces partial content + many flags. |
| Users & Use Cases Matrix | §7.1 Actors (roles), §16 Centralized User Roles & Authorities, §11 Cross-Cutting Security (role model), §17.X per-service Constraints | The authorization source of truth. Roles = personas; permissions = Yes cells (+ conditional footnotes → attribute-based rules). The matrix seeds the §16 role catalogue, capability matrix, and grant-authority table. Every service owning a UC gets the authorization note for that UC's allowed personas. Conditional footnotes ("own region only") become explicit authorization rules: flag each for the architect to place (token claim, row-level filter, etc.). |
| Integrations (BRD, business-level) | §12 Integrations (SDD) | Carry the partner into What (System) and the purpose into Purpose, and cite the BRD row in Notes (`[KEY 08 § Integrations](...)`, one per BRD). Information exchanged, direction, and criticality are read through that link, never restated; they steer the SDD-only fields. **Fill the SDD-only fields**: How (protocol, mode, and data format), When (trigger), Auth, Timeout, Rate Limit, Retries & Backoff, Fallback. Check the BRD's parked Technical Inputs first (the source may have stated mechanisms), and an imported eco-system file's Part C block for that system (SKILL.md step 3c item 8); each remaining field becomes `[NEEDS CLARIFICATION: ...]`. Each partner also gets its §8.7 egress row (§ SDD-only sections, §8.6 / §8.7). |
| Integrations (BRD, business-level) | §15 Service Integration API Contracts | Every integration the BRD names that is called synchronously gets an `API-NN` contract. The BRD names the partner and purpose only, so an external partner's contract is `TBD - external` with a `[TBD - EXTERNAL: ...]` marker (URI, headers, body, error codes, auth) for the user to complete from the provider's documentation. An imported eco-system file fills the provider-owned fields it states (SKILL.md step 3c item 8). Internal service-to-service contracts are designed by the architect or flagged. Never invent a provider's API. |
| Reporting / Analytics | Distributed: §17.X per-service Output (where the report is served from), §18 Performance & Capacity context | Each report becomes an Output row in the service that produces it. Reporting frequency/audience inform §18 load estimates. Analytics-style consumers often become universal subscribers in the §14 event hub. |
| Non-Functional Requirements (business language) | §18 Performance & Capacity (one §18.5 NFR Targets row per NFR) + §11 Cross-Cutting Concerns + §8 architecture drivers + §8.6 and §8.7 (availability, recovery, data residency) | The BRD gives the what + business measure ("no more than X minutes of disruption per month"). The SDD **quantifies and realises**: translate each business measure into technical targets (availability %, latency budgets, capacity). Derive where arithmetic allows, otherwise `[NEEDS CLARIFICATION: technical target for KEY/NFR-NN]`. Security/privacy NFRs inform §11 defaults; availability/scalability NFRs are §8.1 architecture-style drivers. Availability, disaster recovery, and data residency NFRs also feed §8.6 and §8.7 (§ SDD-only sections, §8.6 / §8.7); a recovery NFR's RPO and RTO go to §8.6.4, and its §18.5 row links there (§ SDD-only sections, §18). When a Pre-SDD is loaded, §18.5 takes its settled targets: each row cites the `PSDD/<ID>` entry that quantifies its NFR in place of a derived figure or a marker, and a recovery NFR's RPO and RTO in §8.6.4 cite it too (§ Pre-SDD inputs (locked)). |
| Summary (BRD) | §1 Executive Summary closing paragraph (optional) | Often redundant; only carry if it adds a technical angle. |
| UI/UX Expectations | §11 Cross-Cutting Concerns notes (UX standards) + §6 Frontend Stack context | UX standards (error-message expectations, table/export standards, locale) inform §11 where they touch the backend; error-message expectations shape the §15.1 error model (e.g., plain-language Problem Details messages). Frontend technology is NOT in the BRD: take it from parked Technical Inputs, CLAUDE.md defaults, or architect input. |
| Appendix § Technical Inputs for the SDD | §6 Ecosystem Overview (primary), §9 Principles, §12 Integrations enrichment, §18 targets, §8.6 hosting | **Read first among technical sources.** Verbatim source mandates: named technologies → §6 rows (override CLAUDE.md defaults; shown as `BRD-mandated` / locked in the ecosystem selection flow; a project-file default or rule they contradict is also raised: § Project files and the BRD); architecture rules → §9 Principles or §8.1; integration mechanisms → §12 enrichment; concrete technical targets → §18 (an RPO or RTO → §8.6.4); a hosting mandate → §8.6 (§ SDD-only sections, §8.6 / §8.7). Note each consumed row in the handoff. |
| Appendix (other rows) | §21 Appendix | Carry references; add SDD-specific rows (OpenAPI specs path, event schemas, ADR repo, threat model, capacity plan). |
| Wishlist | §22 Wishlist | **Reference + delta.** Link the BRD wishlist; list ONLY architectural/platform-level future enhancements the SDD adds. |
| Open Items & Clarifications (BRD chunk 13) | Input context only | Read the BRD's resolved/deferred items: deferred business decisions often become SDD risks or flags. Do not copy the section; the SDD gets its own reviewer pass (chunk 18). |
| Implementation Plan (BRD chunk 15 / `# Implementation Plan`) | Input context only | Business-level delivery order of the use cases and of the stated capabilities with no use case. Its Dependency problems and `Provisional` / `Blocked` tasks often become §4 Risks or flags, and the task ordering is context when ordering §13 Services Decomposition. Never copy tasks and never treat a task as an architectural decision: the plan states the what, the SDD decides the how. |
| UAT/BAT Test Cases (BRD chunk 16 / `# UAT/BAT Test Cases`) | Input context only | Business acceptance expectations. Context for §19 Environments (UAT) and for the §18 stress-testing scenarios; technical test cases belong to the SDD, so nothing is copied. `(Provisional)` cases point at business decisions still open. |
| Product Manager To-Do (BRD chunk 14) and Presentation & Video Brief (BRD chunk 17) | Ignored | Working and presentation artifacts, not requirements. Do not read them as BRD content. |

---

## SDD-only sections (always need architect input)

These sections have no BRD analogue. When deriving from a BRD, they get `[NEEDS CLARIFICATION: ...]` markers for every decision that the architecture questionnaire (SKILL.md step 3b), the ecosystem selection (step 3c), and the stated defaults (§10, §11 below) leave open:

### §6 Ecosystem Overview (partial: see CLAUDE.md fallback)

The BRD's parked Technical Inputs may pre-fill some rows (Locked, Source `BRD-mandated (KEY)`), and an imported eco-system file others (SKILL.md step 3c item 8). Rows the BRD typically doesn't have:

- Service Mesh / Ingress
- Caching tier
- Object Storage
- Secrets Management specifics
- API Gateway specifics
- CI/CD platform
- Observability stack specifics

For each missing row, fall back to the project defaults (`project default`) if applicable, then to the stack defaults (`skill default`), then to a recommendation the BRD evidence supports (`recommended`), each shown as Proposed in the selection table until the user confirms it (SKILL.md step 3c), otherwise: `[NEEDS CLARIFICATION: <component> + version + topology]`.

### §8.1 Architecture Style

Written from the architecture questionnaire (SKILL.md step 3b, `architecture-questionnaire.md` § Effect on the SDD). A style mandated in the BRD's Technical Inputs is locked there. The style is never assumed: without the questionnaire, it comes from the source or is flagged.

### §8.2 / §8.3 / §8.4 / §8.5 Diagrams

The BRD's Summarized Workflow may seed §8.4 Workflow Diagrams. Otherwise:

- §8.2 Context Diagram: derivable from Integrations + Personas → draw the Mermaid, flag for architect verification.
- §8.3 High-Level Architecture: drawn from the questionnaire answers (Q4 style, Q5 communication, Q6 data ownership, Q8 deployment), the §6 ecosystem rows, and the §13 decomposition. A marker names only what these leave open. Without the questionnaire: `[NEEDS CLARIFICATION: layer composition, primary components, async backbone topology.]`
- §8.5 Sequence Diagrams: one per critical interaction, each under its own heading with its `**Use cases:**` line, drawn from the §13 services and the Q5 communication model (which steps are synchronous calls and which are events). Arrows carry plain labels until chunks 10 and 11 exist, then take the event names and API IDs (in `parts`, the part 2 back-fill). A step the answers leave open gets a `[NEEDS CLARIFICATION: ...]` below the diagram. Without the questionnaire, the body is `[NEEDS CLARIFICATION: sequence diagram for <flow name> - see the use cases above.]`

### §8.6 / §8.7 Infrastructure and Network Architecture

Chunk 05a, written in part 1. The table below is the one list of its derivation inputs: every other file points here. With several source BRDs, each input is read from every BRD and cited with its key.

| Input | Where it lives | What §8.6 and §8.7 take from it |
|---|---|---|
| BRD NFRs: availability, disaster recovery, data residency | Each BRD's `10-nfrs.md` (combined: `# Non-Functional Requirements`) | Availability: the zones and the redundancy of §8.6. Disaster recovery: the backups, RPO, and RTO of §8.6.4. Data residency: the regions or sites of §8.6, and where data may flow in §8.7. |
| BRD Technical Inputs: hosting | Each BRD's Appendix § Technical Inputs for the SDD | A hosting mandate (cloud or on-premises, a named region or site), cited as its keyed label (`[REFUNDS 12 TI-NN](...)`: § Source BRDs and lineage, rule 3). |
| BRD integrations | Each BRD's `08-integrations.md`, through the §12 rows | One §8.7 egress row per external system, linked to its §12 row. |
| Questionnaire Q7: multi-tenancy model | §11.2 and its ADR (SKILL.md step 3b) | The tenant isolation of the data-store topology (§8.6) and of the network policies (§8.7). |
| Questionnaire Q8: deployment target | The §6 Compute / Infra row, and its ADR when one records it | The deployment target (§8.6); the deployables follow ADR-01 and §13. |
| The eco-system file, when the user imports it (SKILL.md step 3c item 8) | The Network access field of each Part C block | The egress path each provider requires (§8.7). |
| A loaded, G3-signed Pre-SDD (SKILL.md step 2a) | Its chunk 12 § 12.2: the locked entries and target-shape decisions for these sections | What its chunk 12 lands in §8.6 and §8.7 (§ Pre-SDD inputs (locked), the §8.6 and §8.7 row), each cited as `PSDD/<ID>` and locked. Where it settles a value, the rows above stay cited as context and never override it; a disagreement is a chunk 18 open item owned by the E2E Architect (SKILL.md principle 20). Q7 and Q8 feed §8.6 and §8.7 within the lock. |

- **Link, never restate.** §8.6 and §8.7 link the home of each fact (the §6 rows, the ADRs, §11.2, §11.3, §11.6, §12, §19) and add only the topology and the network paths. The comment under the chunk 05a heading names each home.
- **A missing input is a marker.** A region no source names, an RPO or RTO no BRD NFR and no loaded Pre-SDD states, and a provider's network requirement no source document gives each get a `[NEEDS CLARIFICATION: ...]`. An RPO or RTO is derived from an NFR only where its business measure allows it, as a §18.5 target is.
- **No invention.** Never an IP range, CIDR, hostname, or vendor product that no source states (SKILL.md § Things this skill never does).

### §10 Architectural Decisions (ADRs)

ADR-01 records the architecture style from the questionnaire (SKILL.md step 3b). The questionnaire and the ecosystem selection (step 3c) also settle the message broker or its absence (Q5 and the §6 broker row), the multi-tenancy strategy (Q7), synchronous vs event-driven cross-service calls (Q5), the database engine and data ownership (the §6 RDBMS row and Q6), and the authentication mechanism (the §6 IAM row). Their ADRs are written from those answers, with the drivers and the BRD evidence. The API style ADR is written from the stated default, REST with OpenAPI and URI-prefix versioning, as `Accepted` with the source "default per CLAUDE.md", like the §11 defaults (outside Claude Code, this skill's own default: the §15.1 conventions). When a BRD mandate or the user names another style, the ADR is written from that source instead. The API style ADR gets a marker only when no source settles the style. The candidate they leave open gets a `[NEEDS CLARIFICATION: ...]` on its intended ADR:

- Authorization enforcement approach for the Users & Use Cases Matrix (role claims, policy engine, per-service checks).

### §11 Cross-Cutting Concerns (defaults)

Many of these have CLAUDE.md defaults: apply them and note "default per CLAUDE.md". The role model comes from the BRD's Users & Use Cases Matrix. For per-service overrides under §17.X:

`[NEEDS CLARIFICATION: any service-specific override of the default DB engine / multi-tenancy strategy / deployment strategy / observability instrumentation.]`

### §14 Centralized Event Hub

The BRD never names topics or events: this section is architect work seeded by derivation. The EDA doctrine plus UC flows imply the candidate events (state changes in UC Main Flows), and BRD integrations imply provider webhooks (which are NOT bus events). Produce: the envelope + topology skeleton with doctrine defaults (outbox, at-least-once, inbox dedup), candidate topic-per-service rows for the proposed decomposition, event names per UC state change (in §14.5, or in §14.10 for an in-process domain event; each with Status `candidate` until its payload contract, or its DTO, is ratified), and `[NEEDS CLARIFICATION: ...]` on payload contracts. The per-service Event Models draft these candidate events first and chunk 10 consolidates them (SKILL.md step 6, generation order; the §17.X Event Model below). The catalog firms up as the per-service Event Models are decided, then reconciles per SKILL.md Step 6a.

### §17.X per-service detailed specs

The biggest gap. From the BRD, for each service identified in §13:

- **Boundaries**: derive from UC ownership; flag for confirmation.
- **Input**: derive from Integrations and UCs (user actions, events consumed); always partial.
- **Business Logic**: derive from UC Main Flows and business rules; usually substantial but lacks state-machine detail. Flag state machines explicitly.
- **Output**: derive from UCs and Reporting; partial.
- **Integrations (per service)**: derive from system-level Integrations table; flag direction and failure handling.
- **DB Modeling**: `[NEEDS CLARIFICATION: ERD, table list with each table's purpose, column details, retention. Once the tables are known, write each in the Tables Design format (Table name, Table purpose, Column details). The BRD describes concepts conceptually but does not commit to a relational schema.]`
- **API Standards + List of APIs**: propose one endpoint for each owned use case that a request starts: its method and path under the §15.1 conventions, which §7.3 shows as the use case's entry point. Its request and response fields stay `[NEEDS CLARIFICATION: request and response fields for <endpoint>. The BRD's UCs imply them but do not specify them.]` until the architect gives them. The part 2 summary names these endpoints as proposals to review (`parts-mode.md` § The checkpoint); without a part 2 stop, the step 9 handoff names them (SKILL.md step 9).
- **Event Model + Messaging Infra**: list the candidate events the service's use cases imply (one per UC state change it publishes, and the events it consumes or handles), with names, producer, and consumers exactly as §14 lists them, in the published and consumed tables, or in the in-process table for a module. Their Status (`candidate` until the payload contract or DTO is ratified) lives only in chunk 10. The delivery guarantee is the doctrine default (§14.6; for in-process events, the §14.10 Delivery line). Flag what the BRD does not give: `[NEEDS CLARIFICATION: payload fields, partitions, retention, and key of the <service> events. The BRD's UCs imply the state changes but do not commit to a payload structure.]` (for in-process events: their DTO fields). Whatever is decided must match the §14 catalog verbatim (both published and consumed tables).
- **Constraints**: derive from BRD Assumptions + UC Business Rules & Constraints + matrix authorization notes.
- **Error Handling**: seed from UC Exception Flows (what the user must experience), each cited as `[KEY/UC-NN](link) E1`. The error envelope is the §15.1 error model; the service's own retry and poison-message strategy is `[NEEDS CLARIFICATION: ...]`.
- **Observability**: apply CLAUDE.md defaults; flag service-specific metrics.
- **Compliance**: derive from BRD Challenges and any explicit compliance language; flag GDPR/PCI/ISO applicability per service.
- **Deployment Strategy**: apply CLAUDE.md defaults; flag service-specific overrides.
- **Future Enhancements**: carry from BRD's per-UC Future Enhancements where the UC maps to this service.

### §16 Centralized User Roles & Authorities

Seeded directly from the BRD's Users & Use Cases Matrix, the strongest BRD-derivable of the platform catalogues. Personas → user types/roles; Yes cells → capabilities; conditional footnotes → attribute-based rules; invite/create UCs → the grant-authority table. Flag for the architect: permission token naming, the resolution model (where each gate is enforced), and the implementation seed.

### §18 Performance & Capacity

- §18.1 Load Estimates: derivable from BRD business measures + Reporting frequencies; partial. Flag missing year-over-year projections.
- §18.2 Throughput Targets: `[NEEDS CLARIFICATION: per-service sustained RPS, peak RPS, p50/p95/p99 latency targets. The BRD's business-language NFRs don't give per-service technical granularity.]`
- §18.3 Peak Scenarios: derive triggers from BRD NFR business expectations ("seasonal peaks of N times normal traffic") where stated; multipliers and duration usually `[NEEDS CLARIFICATION: ...]`.
- §18.4 Stress Testing Strategy: `[NEEDS CLARIFICATION: tooling, environments, scenario set, acceptance criteria, cadence.]`
- §18.5 NFR Targets: one row per NFR of every source BRD, keyed (`REFUNDS/NFR-02`), with the technical target it is quantified into (with a loaded Pre-SDD, the settled target it cites as `PSDD/<ID>`: § Pre-SDD inputs (locked); otherwise derived where arithmetic allows, else `[NEEDS CLARIFICATION: technical target for KEY/NFR-NN]`) and where the design realises it. A recovery NFR's RPO and RTO live in §8.6.4 (§8.6 / §8.7 above): its row links there and carries neither a figure nor a marker of its own.

### §19 Environments

`[NEEDS CLARIFICATION: per-environment data refresh policy, sizing rules, feature flag defaults, DNS naming, secrets strategy. The BRD does not specify the environment model.]` With a loaded Pre-SDD, the environment list and the DR strategy its chunk 12 lands in §19 are cited as `PSDD/<ID>` (§ Pre-SDD inputs (locked)); the rest stays the marker.

### §20 Operations Runbook

Always `[NEEDS CLARIFICATION: ...]` for the procedures: the BRD never specifies them. With a loaded Pre-SDD, the DR strategy, the recovery sequence, the failover authority, and the restore granularity its chunk 12 lands in §20 are cited as `PSDD/<ID>` (§ Pre-SDD inputs (locked)). Produce the section heading and the standard sub-sections (Restart, Clear Cache, Replay DLQ, Rotate Secrets, DB Failover, Tenant Incident Response) as empty templates with the marker.

### §24 End-to-End System Design (gated: written only after §23 is cleared)

Not derived from the BRD. It is a faithful consolidation of the completed §6 to §17. It is written only through SKILL.md step 8b once the open items (§23) are cleared. A clarification marker in the derivation skeleton blocks the gate while an E2E claim depends on it, and a §7.3 owner or entry-point marker always does (SKILL.md step 8b, E3), until it is settled (the marker walk of SKILL.md step 8 offers that on a first run). The handoff says whether the gate opened.

### Specs (NOT an SDD section)

The constitution-grade Specs (Mission, Tech Stack, Roadmap, Project Type) is owned by `lld-unifier` and synthesised at LLD time from the SDD body. Do not author it here.

---

## Workflow when deriving from BRD

1. **Detect each BRD's form** (chunked / combined) per "Detecting BRD input form" above, and propose a key for each BRD (§ Source BRDs and lineage). Then run the Pre-SDD check (SKILL.md step 2a): a signed Pre-SDD of these BRDs is loaded (§ Pre-SDD inputs (locked)); without one, the derivation stops there.
2. **Read every BRD in full.** For chunked: read all chunks in numeric order. For combined: read end-to-end. Read Appendix § Technical Inputs for the SDD and the Users & Use Cases Matrix with particular care: they are the technical and authorization contracts. With two or more BRDs, run the cross-BRD reconciliation (§ Source BRDs and lineage) before going on. Read the project files too (SKILL.md principle 19) and compare them with the Technical Inputs (§ Project files and the BRD).
3. **Build a unified mental map.** What's the system? Who uses it and for what (personas × UCs, across every BRD)? What are the bounded contexts (likely services)? What technical mandates are parked? What business qualities must the design realise?
4. **Identify the service decomposition.** This is the most-important inferred decision. From UC groupings / domain concepts, propose a service list, and give every active use case of every BRD exactly one owner service (it goes into the §13 `Use cases (BRD)` column). If the mapping is clean, use it. If not, flag and ask once: "Proposed service decomposition: [list]. Confirm or revise before I generate per-service chunks?"
5. **Run the architecture questionnaire** (SKILL.md step 3b, `architecture-questionnaire.md`): drivers from the BRD (stage, teams, load), then style, communication, data ownership, tenancy, and deployment, each recommended from those drivers. Accept all or walk through. **Then run the ecosystem selection flow** (SKILL.md step 3c): parked Technical Inputs (Locked), then CLAUDE.md defaults adapted to the chosen style and BRD-evidence recommendations (Proposed), settled in one of three ways: accept all proposed, answer one by one, or import the project's `[project-slug]-eco-system.md`.
6. **Walk the field mapping table** above, filling each SDD section.
7. **Produce SDD-only section skeletons** with `[NEEDS CLARIFICATION: ...]` markers per the "SDD-only sections" list above.
8. **Draw the derivable Mermaid diagrams inline** (Context, parts of HL Architecture, Workflow per critical journey, the §8.6 deployment and §8.7 network diagrams), each with a prose Summary; flag undecided diagrams as `[NEEDS CLARIFICATION: diagram pending architect input]`.
9. **Write output** per the chosen mode (chunks / combined).
10. **Reconcile contracts** (chunks 10, 11, 12 against the `13x` chunks) and the use-case traceability (§7.3 against 09, 05, 10, 11, `13x`, and the BRD) per SKILL.md step 6a, then run the reviewer pass (chunk 18) and the acceptance loop, then check the e2e gate (step 8b). Chunk 19 is written only if the gate is open.
11. **Surface a structured handoff summary**: file paths, chunk count, Mermaid diagram count, ecosystem selection outcome, count of `[NEEDS CLARIFICATION: ...]` markers grouped by section, list of service-decomposition assumptions made, list of parked Technical Inputs consumed and CLAUDE.md defaults applied, the project files found and used, and the use-case traceability line (SKILL.md step 9). The marker count is the architect's backlog, not a verdict on the BRD. The count bands in `source-transformation.md` do not apply, and rebuilding a BRD is never advised on the count alone. Markers that only a BRD owner can answer (a business rule, actor, or measure the BRD leaves out) are listed apart, as BRD follow-ups for brd-unifier.

---

## Service decomposition heuristics

The BRD almost never names "services" explicitly. Inferring the service list is the highest-value derivation step.

**Strong signals (a service likely exists):**

- A persona journey with a clear bounded-context name ("Wallet Management", "Notification Dispatch", "Billing"), or a cluster of UCs around one domain concept.
- A domain concept in §3 that owns its own business lifecycle.
- An external integration that owns a clear surface (e.g., the payment-gateway integration → likely a dedicated payment service).
- An NFR business expectation that isolates one area (e.g., "money movements are never lost or duplicated" → the ledger is its own service).

**Weak signals (might not be a service):**

- A single UC (one use case ≠ one service).
- A domain concept that's a value object (no lifecycle, no ownership).
- A reporting requirement (often consumed-from rather than owned-by a service).

**When unclear:** propose a decomposition based on bounded contexts in §3 Definitions & Important Details and the UC-to-persona groupings, and explicitly flag it as a derivation assumption in the handoff: "Proposed services: [list]. This was inferred from §3 domain concepts and UC groupings. Confirm or revise."

Default to **fewer**, larger services rather than premature micro-decomposition. Per the user's CLAUDE.md: "Reach for a modular monolith only when the bounded context is genuinely small and stable", but also "default to microservices for new services". The tension is resolved by starting with one service or module per stable bounded context, not one per use case. The architecture questionnaire (SKILL.md step 3b) decides whether they are modules or services.

---

## Concrete example

Given a brd-unifier output at `./brd-wallet-management/` containing:

- 14 chunks following the canonical BRD chunk map.
- `02-glossary-assumptions-facts.md` defining "Wallet", "Reseller", "Tenant", "Ledger".
- `03-definitions-and-domain-concepts.md` describing wallet lifecycle, reseller hierarchy, ledger anatomy (business terms).
- `04-scope-and-personas.md` with personas Tenant Admin, Reseller, Finance Operator.
- `05-user-journeys-overview.md` + `06a-use-cases-tenant-admin.md` (UC-01..04), `06b-use-cases-reseller.md` (UC-05..07), `06c-use-cases-finance-operator.md` (UC-08..09).
- `07-users-use-cases-matrix.md`: 3 personas × 9 UCs, with a footnote "own sub-resellers only" on UC-06.
- `08-integrations.md` listing Payment Gateway (collect payments/refunds), Notification partner (customer messages), Audit archive (regulatory record-keeping); business purpose only.
- `10-nfrs.md` with business expectations: always available for payments, grows to 300 tenants, money movements never lost.
- `12-appendix-and-wishlist.md` § Technical Inputs parking the SoW's "Backend must be Java 21 / Spring Boot; PostgreSQL" mandate.

Derived SDD service decomposition (proposed, flagged for confirmation):

- **wallet-core** (owns Wallet, Ledger; owner of WALLET/UC-01, WALLET/UC-02, WALLET/UC-03, and WALLET/UC-04, and of the ledger reads WALLET/UC-08 and WALLET/UC-09).
- **reseller-management** (owns Reseller hierarchy; owner of WALLET/UC-05, WALLET/UC-06, and WALLET/UC-07; enforces the "own sub-resellers only" matrix footnote).
- **reporting-aggregator** (owns reporting projections; serves chunk 09's reports, likely a read-side service consuming events from the other two). It owns no use case, so its §13 `Use cases (BRD)` cell reads `None - serves the BRD chunk 09 reports`.

§0 Document Lineage: one Source BRDs row, key `WALLET` (Wallet Management, v1.0, linked to `../brd-wallet-management/wallet-management-brd-master.md`); Child LLDs `None yet`. Every BRD reference below carries the key.

§6 Ecosystem Overview: Java 21 / Spring Boot and PostgreSQL from the parked Technical Inputs (Status `Confirmed`, Source `BRD-mandated (WALLET)`); remaining rows from the stack defaults (Source `skill default`), each confirmed through the ecosystem selection.

§7.3 Use Case Traceability, the group row and two rows once part 2 has filled them (in part 1, Entry points, APIs, and Events read `Pending (part 2)` and the owner is plain text):

| Use case (BRD) | Title | Owner (§17.X) | Entry points | Flows (§8.4 / §8.5) | APIs (§15) | Events (§14) | Status |
|---|---|---|---|---|---|---|---|
| **[Wallet Management v1.0](../brd-wallet-management/wallet-management-brd-master.md) (WALLET)** | | | | | | | |
| [WALLET/UC-02](../brd-wallet-management/06a-use-cases-tenant-admin.md#uc-02-top-up-a-wallet) | Top Up a Wallet | [wallet-core](./13a-service-wallet-core.md) | `POST /v1/wallets/{walletId}/top-ups` | [§8.4.1](./05-workflows-and-sequences.md#841-workflow-wallet-top-up) | API-02 | `WALLET_TOPPED_UP` | Active |
| [WALLET/UC-06](../brd-wallet-management/06b-use-cases-reseller.md#uc-06-invite-a-sub-reseller) | Invite a Sub-Reseller | [reseller-management](./13b-service-reseller-management.md) | `POST /v1/resellers/{resellerId}/invitations` | - | - | `SUB_RESELLER_INVITED` | Active |

If a Reseller Portal BRD is added later ("add BRD"), it is registered as `RESELLER`, gets its own group in §7.3, and its `UC-01` never collides with `WALLET/UC-01`.

§17.1 wallet-core gets:
- Boundaries (derived from UC ownership).
- Business Logic (derived from the Main Flows of WALLET/UC-01, WALLET/UC-02, WALLET/UC-03, and WALLET/UC-04, each cited as a link with the steps it realises, e.g. `[WALLET/UC-02](../brd-wallet-management/06a-use-cases-tenant-admin.md#uc-02-top-up-a-wallet) steps 3-5`; wallet lifecycle from §3 flagged as a state machine to formalise).
- Constraints (derived from BRD Assumptions + UC business rules + matrix authorization notes).
- DB Modeling: `[NEEDS CLARIFICATION: full ERD and tables for wallet, ledger entry, reseller-association.]`
- API list: proposed endpoints, one per owned use case a request starts, for example `POST /v1/wallets/{walletId}/top-ups` for [WALLET/UC-02](../brd-wallet-management/06a-use-cases-tenant-admin.md#uc-02-top-up-a-wallet), named as proposals at the part 2 stop (or in the handoff of a `whole` run). Their fields: `[NEEDS CLARIFICATION: request and response fields for each proposed endpoint, implied by the acceptance criteria of the use cases it owns but not specified.]`
- Event Model: the candidate events chunk 10 lists for wallet-core, names, producer, and consumers verbatim (for example `WALLET_TOPPED_UP`, fired by [WALLET/UC-02](../brd-wallet-management/06a-use-cases-tenant-admin.md#uc-02-top-up-a-wallet)), and `[NEEDS CLARIFICATION: payload fields, partitions, retention, and key of the wallet-core events. The BRD's UCs imply the state changes but do not commit to a payload structure.]`

…and so on for each service.
