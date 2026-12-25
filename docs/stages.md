# The stages in detail

Part of the [suite README](../README.md): the chain at a glance, then what each skill writes, asks, and stops for.

Seven skills that take a product from a raw idea to built, audited code. Five authoring skills each own one design stage (the first, `pre-brd-unifier`, is optional) and write numbered Markdown chunks or a combined document; the sixth, optional, reviews the chain after the SDD; the seventh, `impl-unifier`, carries the finished LLD into the code and keeps the build true to it. Downstream stages read their source documents, cite them by link and ID, and add their own detail. The BRD, Pre-SDD, and SDD stop at review checkpoints and gates, the Pre-SDD's G3 sign-off is the permission to start the SDD, and the tracker gates every task. Each chain skill acts as one employee and hands work to the next through the status board. A companion skill in this repo, `tutorialize-unifier`, sits outside the chain.

> **Why stage 7 matters.** Stages 1-6 produce documents; stage 7 is the only one that proves the code matches them. Without it the chain stops at the LLD, and nothing stops a task from starting before its dependencies, the same thing from being built twice, or work from counting as done because its builder says so. `impl-unifier` splits the LLD into keyed, dependency-ordered tasks, refuses to start a task whose dependencies are not done, and lets no agent mark a task Done until a pre-flight script passes and a fresh, read-only auditor has checked it against the LLD (only you can waive an audit, and the waiver is logged as a gap). It never edits a document itself: every doc point becomes a gap and a queued doc update (`KEY/DU-NNN`), applied in the background by a doc worker through the owning skill, checked by a fresh verifier, then synced. See [7. Implementation tracker](#7-implementation-tracker-impl-unifier).

## The chain at a glance

```mermaid
flowchart LR
    idea(["Idea, SoW, or brief"]) --> pre["1. pre-brd-unifier (optional)<br/>Is it worth building?"]
    pre -->|"go verdict"| brd["2. brd-unifier<br/>WHAT and WHY"]
    idea -.->|"SoW, spec, old BRD"| brd
    brd -.->|"existing BRD; changes come back"| pre
    brd -->|"brd folder"| psdd["3. pre-sdd-unifier<br/>Which numbers and shape?"]
    psdd -->|"G3 signed, handoff guide"| sdd["4. sdd-unifier<br/>HOW, system-wide"]
    sdd -.->|"open item on a locked item"| psdd
    sdd -->|"sdd folder"| lld["6. lld-unifier<br/>HOW, per service"]
    lld -.->|"own Child LLDs row"| sdd
    lld ==>|"04-implementation, 17-specs.md"| trk["7. impl-unifier<br/>Does the code match the docs?"]
    trk ==>|"gated tasks"| build(["The build"])
    build -.->|"commits, drift, bugs"| trk
    trk -.->|"doc updates (DU queue)"| lld
    rev["5. business-reviewer-unifier (optional)<br/>review panel, before the LLD"] -.-> pre
    rev -.-> brd
    rev -.-> psdd
    rev -.-> sdd
    sdd -.->|"optional review, before the LLD"| rev
```

**Summary:** the solid arrows show the input and handoff flow; a BRD can also start straight from a SoW, spec, or old BRD, and a pre-BRD can also run after the BRD, on that BRD, and then offers its changes to it. Every new SDD builds on the G3-signed Pre-SDD of its BRDs, and its only way back to the Pre-SDD is an open item with a handoff request, never an edit. The thick arrows are stage 7: the LLD hands its service files and its Specs to the tracker, which turns them into gated tasks and audits each task's commits against the LLD. Apart from the review panel's decided edits, the LLD's own row in its parent SDD is the only write a skill makes into another skill's document; a change that another document must state runs that document's skill, up or down the chain ([Lineage and change flow](conventions-and-mappings.md#lineage-and-change-flow)). The tracker never edits a document itself: every doc point becomes a doc update (`KEY/DU-NNN`) for the owning skill (BRD, Pre-SDD, SDD, or LLD), applied by a background doc worker through that skill, or, in `team` run mode, sent to the folder's owner as a `Decided change` or `Doc gap` board request. The pre-BRD and the review panel are optional. The panel challenges the pre-BRD, BRD, Pre-SDD, and SDD; its place is after the SDD and before the LLD, and it can still run at any point.

**Supported orders:**

- pre-BRD, then BRD: the pre-BRD hands off to the BRD (on a Conditional or No-Go verdict, only once the owner decides to go on).
- BRD, then pre-BRD: the pre-BRD reads the BRD through `pre-brd-and-brd-mapping.md` § BRD to pre-BRD and hands off again. `brd-unifier` then updates that BRD: you see every change in one list and decide each one. The verdict blocks nothing.
- BRD, then proposal: `proposal-unifier from-sow` starts from the BRD. With an SDD as well, the business scope comes from the BRD and the technical solution from the SDD (`proposal-and-sdd-mapping.md`).
- Proposal, then BRD: `brd-unifier` builds a new BRD from the proposal through `proposal-and-brd-mapping.md` § Proposal to BRD, starting with `internal/brd-handoff.md` when it exists. When the BRD already exists, it updates that BRD the same way instead. Prices stay out.

| Stage | Skill | Team | Represented employee | Question it answers | You give it | It writes | It stops for you |
| ----- | ----- | ---- | -------------------- | ------------------- | ----------- | --------- | ---------------- |
| Presales (optional) | `proposal-unifier` | Sales-Presales | Presales | What do we bid, and at what price? | An RFP and its tender annexes, or a statement of work or BRD, with approved service provider inputs | `<RFP>/proposal/`: technical and financial drafts in separate files, with the master, sources, and registers under `internal/`; `22-todo.md` with the presales team's next actions; a client deck on request; `internal/brd-handoff.md` with `brd-handoff` | At its three review stages (`parts`, the default) |
| 1. Discovery (optional) | `pre-brd-unifier` | Product Management & Business Development | Business development | Is this worth building? | An idea, notes, a brief, an existing BRD, or an existing pre-BRD | `./pre-brd-[slug]/`: master and 24 chunks; `.xlsx` on request | Before the Excel export, which runs only after you approve the Markdown |
| 2. Requirements | `brd-unifier` | Product Management & Business Development | Product manager | What are we building, and why? | A pre-BRD, SoW, proposal, brief, product spec, RFP scope, old BRD, or notes | `./brd-[slug]/`: master and chunks 00-14; 15-17 once unlocked | After parts 1 and 2; on every open item; at the delivery gate (G1-G5) |
| 3. Pre-solution design | `pre-sdd-unifier` | Software Development & Delivery | E2E Architect | Which numbers and shape must the design meet? | One or more finished BRDs of one system, and optionally a Studio v2.2 project file or ZIP to import | `./pre-sdd-[slug]/`: master, chunks 00-13 with 03a-03h (06 only for a brownfield or mixed change, 08 only with the migration overlay), `decision-log.md`, and `studio/` (project state, Studio page, blueprint, fragments, diagrams); a `quick` run writes 00, 01, 02, 03a-03h, and 10 | The input path (web or prompt) and the output mode; each register group, with one confirm per group; the G1 and G2 review stops; on every open item; at the G3 sign-off, where only people sign, per role |
| 4. Solution design | `sdd-unifier` | Software Development & Delivery | Software Architect | How does the whole system work? | One or more finished BRDs with their G3-signed Pre-SDD, or an SDD to reshape | `./sdd-[slug]/`: master, chunks 00-18 (with 05a, infrastructure and network), one `13x` chunk per service or module; 19 once unlocked; 20 (deck brief) on request once the e2e gate reads `Open - Up to date` | Before any chunk, until a G3-signed Pre-SDD of its BRDs exists; project type, architecture, and ecosystem choices; after parts 1 and 2; on every open item; at the e2e gate (E1-E4) |
| 5. Review (optional) | `business-reviewer-unifier` | CoE (Center of Excellence) | Business owner | Does the document chain hold up? | The documents to challenge | `review-comments-tracker.md` and `review-panel-findings.md` in the project root, plus the decided changes in the reviewed documents | On every review point, one at a time |
| 6. Detailed design | `lld-unifier` | Software Development & Delivery | Tech Lead | How is each service built? | An SDD, a codebase, or both | `./lld-[slug]/`: master, chunks 00-18 with 03a (14 only with a UI), one `04-implementation/<service>.md` per service; 19 (deck brief) on request once 18 is cleared | The direction question (from-sdd, from-code, hybrid), always asked; the stack approval; after parts 1 and 2 of a first build; on an existing LLD, one refresh offer for SDD and BRD changes (none when the refresh is a documents-chain hop) |
| 7. Implementation | `impl-unifier` | Software Development & Delivery | Developer / software engineer | Does the code match the documents, task by task? | An approved LLD with its SDD and BRDs, and the code repository | `./tracking/` in the code repo: config and baseline, task index, plans, task and slice cards, gaps, ownership, lessons, changes, journal, pre-flight and audit reports | Before writing a plan and before each wave; on a dependency override (only your own words count) or a double-build clash; on a contract or direction change; before moving the doc baseline (not when a documents-chain hop moved it); before a push, unless you set delivery to `auto` |
| Companion | `tutorialize-unifier` | Software Development & Delivery | Mentor / assistant | How do I answer this scenario, or explain this concept? | An interview scenario or a technical concept, in plain words | An answer in chat, 1 to 3 interactive diagrams, a decision log, and a Markdown export with one HTML file per diagram | Only when the prompt is truly ambiguous; otherwise it states its assumptions in the answer |

---

## 1. pre-BRD (`pre-brd-unifier`)

**Optional.** A BRD can start without it, from a SoW, a brief, or an old BRD.

**Purpose:** the discovery layer that usually runs before any requirements are written. It creates a pre-BRD from an idea, reshapes an existing one, or builds one from an existing BRD when the BRD came first. It tests whether the idea is worth building before a full BRD, using sourced research for market sizing, competitors, and external factors. Internal factors come from your intake; research only supplies the benchmarks that rate them. A transform preserves supplied facts and researches only missing frameworks.

**Usage:** `pre-brd-unifier [chunks|combined] [light]` (chunks is the default; `light` fills a reduced framework set, `pre-brd-unifier/SKILL.md` § Light run).

**Chunks** (folder `./pre-brd-[slug]/`, index `00-pre-brd-master.md`; combined: `PRE-BRD-[ProjectName]-v1.1.md`):

| Chunks | Tier | Frameworks |
| ------ | ---- | ---------- |
| 01-05 | 1. Idea definition | Concept Sheet, Product Charter, Lean Canvas, Value Proposition Canvas, Empathy Map |
| 06-12 | 2. Market and competition | Market Comparison, Market Sizing, PESTLE, Porter's Five Forces, EFAS, IFAS, SWOT |
| 13-15 | 3. Prioritization | RICE, MoSCoW, OKRs |
| 16-21 | 4. Strategy and planning | BCG Matrix, Ansoff Matrix, VRIO, Product Strategy Canvas, Product Lifecycle, Roadmap, Project Plan and Go-To-Market |
| 22 | 5. Synthesis | Executive Summary Scoreboard: composite score and go / no-go thresholds |
| 23 | Investor pass | Investor Assessment: seven aspects scored, go-to-market among them, and an independent Go, Conditional, or No-Go verdict |
| 24 | Reviewer pass | Open Items and Assumptions Log: the reviewer's findings plus every material assumption with its basis and risk |

**How the chunks relate:** chunks 01-21 are filled tier by tier from one sourced research bundle; each shared fact (value proposition, target segment, roadmap) is stated once in its home chunk and linked elsewhere, and shared market figures and the USD exchange rate sit in the Canonical figures table of 07. Chunk 22 scores five signals from Market Sizing (07, the SAM in USD), Porter's (09), EFAS (10), and IFAS (11) by a fixed mapping, then computes the composite; chunk 23 is written by a separate investor agent after 22, and chunk 24 is written last by a cleared-context reviewer over 01-23.

**What to expect:**

| | |
| --- | --- |
| You provide | An idea, notes, a brief, a SoW, an existing BRD, or an existing pre-BRD to transform. |
| It asks you | The output format if not given; generate or transform, when your input leaves it unclear; at most four intake questions (product idea, target segment, geography, currency and hard constraints); and the investor lens (venture or business case) when the intake does not show it. |
| It stops | After presenting the Markdown. Excel is produced only when you approve it ("export to Excel"). |
| It never | Invents a market figure without a source (unverifiable values become `[NEEDS CLARIFICATION: ...]`), hardcodes a value the formulas in `frameworks.md` compute, or produces Excel before your approval. |
| Done when | All 24 chunks and the master, or the equivalent combined sections, exist, and the handoff lists the chunks, the clarification count, the open item count, the source count (distinct source links), and the investor verdict with its composite. |

**Excel export:** `scripts/export_xlsx.py` clones the reference workbook `reference/PRE-BRD-v1.1.xlsx` (fonts, settings, sample columns, live formulas) using `reference/cell-map.json`. The scoreboard uses the same signal mapping as chunk 22. The workbook covers the 22 frameworks only: the investor assessment (23), the open items log (24), the go-to-market section of 21, and the canonical figures table of 07 stay in the Markdown. Money values go into the workbook in USD, at the exchange rate recorded in 07. See `xlsx-export.md`. Tests live in `scripts/tests/`.

**Reference files:** `modes.md`, `transform-detection.md`, `pre-brd-and-brd-mapping.md`, `frameworks.md`, `research-orchestration.md`, `xlsx-export.md`; the chunk templates in `chunks/`; the workbook and cell map in `reference/` and the exporter in `scripts/`. `pre-brd-and-brd-mapping.md` is a shared copy ([Shared conventions](conventions-and-mappings.md#shared-conventions)). More detail: [`pre-brd-unifier/README.md`](../pre-brd-unifier/README.md).

**Feeds into:** the BRD. A validated pre-BRD supplies the problem statement, target users, market context, and prioritized scope. Give `brd-unifier` the pre-BRD folder as its source: it maps each framework chunk to its BRD home (`pre-brd-and-brd-mapping.md`), links the market figures and scores instead of copying them, and names a No-Go or Conditional verdict in its handoff. A pre-BRD built from an existing BRD hands off again, and `brd-unifier` updates that BRD with the changes you accept, under one new version.

**Versions:** when the owner decides on a Conditional or No-Go verdict, the decision goes in chunk 23 and the approved files are frozen in `history/v<X.Y>/`. A later revisit answers the open items and markers, re-scores chunks 22 and 23, and makes the next version (`pre-brd-unifier/SKILL.md` § Versions, § Revisit run).

**Mapping with the BRD:** the pre-BRD and the BRD map onto each other in both directions, in one shared file both skills carry, `pre-brd-and-brd-mapping.md`: `brd-unifier` reads its § pre-BRD to BRD, and `pre-brd-unifier` its § BRD to pre-BRD. The two tables have the same rows, keyed by the pre-BRD chunks, so each row reads both ways:

| pre-BRD chunks | BRD chunks | pre-BRD to BRD | BRD to pre-BRD |
| -------------- | ---------- | -------------- | -------------- |
| 01 Concept Sheet, 02 Product Charter, 15 OKRs | 01 Executive Summary, Problem Statement, Business Objectives | The problem and the goals are restated; a key result a use case can serve becomes an objective with its measure, and one needed before launch becomes a 02 dependency | The problem and the goals are restated; each objective's measure becomes a key result |
| 03 Lean Canvas, 04 Value Proposition Canvas, 05 Empathy Map | 04 Personas, 05 User Journeys | Segments become personas; jobs, pains, and gains shape the journeys | Personas become segments; journeys give the jobs, pains, and gains |
| 06-12 Market and competition | 01 Background and Context, 02 Constraints, 10 NFRs | One paragraph of market context and a link (the figures stay in the pre-BRD); each regulatory point becomes a 02 constraint, and one that sets a quality is also a 10 NFR candidate | Each 02 regulatory constraint becomes a PESTLE point; the rest is researched |
| 13 RICE, 14 MoSCoW | 04 Project Scope, 12 Wishlist, 05 Use Case Priority | Must and Should go in scope, Could and Won't out of scope or to the wishlist; Must = `High`, Should = `Medium`, Could = `Low` | `High` = Must, `Medium` = Should, `Low` = Could; a wishlist item or an out-of-scope item is Won't |
| 16-20 Strategy | None | Context only | Researched |
| 21 Roadmap and Project Plan | 04 Project Scope, 12 Wishlist, 05 Use Case Phase, 15 Implementation Plan | Roadmap row N becomes `Phase N` | `Phase N` becomes roadmap row N; the 15 sequence orders the work inside a phase |
| 22 Executive Summary Scoreboard, 23 Investor Assessment | 01 Background and Context | The verdict word is cited with a link; the scores are never copied | Scored from scratch; the verdict is the pre-BRD's own |
| 24 Open Items and Assumptions Log | 02 Assumptions, 13 Open Items | Assumptions the BRD rests on become 02 assumptions; open items become clarification markers | Business-case assumptions and open items become log rows that link the BRD |

One fact keeps one home in both directions: the BRD links the pre-BRD's market figures and scores, and the pre-BRD links the BRD's goals, users, and scope. When research disagrees with the BRD, the conflict becomes a pre-BRD open item; neither skill edits the other's document.

---

## 2. BRD (`brd-unifier`)

**Purpose:** generate, or transform an existing document (SoW, old-format BRD, loose notes) into, a Business Requirements Document in the house template. The BRD is business language only and written in plain language (`writing-style.md`): short sentences, common words, every number and rule kept.

**Usage:** `brd-unifier [chunks|combined] [parts|whole] [light]` (`light`: `brd-unifier/SKILL.md` § Light run). The retired `phase=N` is ignored with one line: every use case carries its own Phase, Priority, and Complexity.

- `parts` (with checkpoints; default in chunks mode): three parts, stopping for your review after parts 1 and 2 (`parts-mode.md`; a light run passes the checkpoints). Part 1 settles scope, personas, and the use case list; part 2 writes the detailed use cases and the matrix; part 3 writes the rest, runs the review and the open items loop, and writes the to-do.
- `whole`: chunks 00-14 in one run; 15-17 stay behind the delivery gate. Combined mode, merges, re-chunks, and targeted updates always run `whole`.

**Chunks** (folder `./brd-[slug]/`, index `[slug]-brd-master.md`; rules: `chunking.md`):

| # | File | Content | Written | In merged BRD |
| - | ---- | ------- | ------- | ------------- |
| 00 | `00-cover-and-changelog.md` | Title block, Changes Log, table of contents, figure and table indexes | Part 1 | Yes |
| 01 | `01-executive-summary-and-context.md` | Executive summary, background and problem, business objectives | Part 1 | Yes |
| 02 | `02-glossary-assumptions-facts.md` | Glossary (business terms), assumptions and constraints, facts, challenges, dependencies with `Needed before` (`Build of UC-NN`, BAT sign-off, or go-live) | Part 1 | Yes |
| 03 | `03-definitions-and-domain-concepts.md` | Domain concepts in business terms (split into `03a`, `03b` when very large) | Part 1 | Yes |
| 04 | `04-scope-and-personas.md` | In and out of scope; personas | Part 1 | Yes |
| 05 | `05-user-journeys-overview.md` | One journey per persona, summarized workflow, Use Case Summary (the `UC-NN` list) | Part 1 | Yes |
| 06a, 06b, ... | `06a-use-cases-[persona-slug].md` | Detailed `UC-NN` blocks, one chunk per persona | Part 2 | Yes |
| 07 | `07-users-use-cases-matrix.md` | Persona by use case matrix (`Yes` / `-`, footnotes for conditional access) | Part 2 | Yes |
| 08 | `08-integrations.md` | Business partners, purpose, information exchanged | Part 3 | Yes |
| 09 | `09-reporting-and-analytics.md` | What each report shows, audience, frequency | Part 3 | Yes |
| 10 | `10-nfrs.md` | NFRs as business expectations with business measures | Part 3 | Yes |
| 11 | `11-summary-and-uiux.md` | Summary, global UI/UX expectations | Part 3 | Yes |
| 12 | `12-appendix-and-wishlist.md` | Appendix, including Technical Inputs for the SDD (source mandates, verbatim); wishlist | Part 3 | Yes |
| 13 | `13-open-items-and-clarifications.md` | Reviewer findings `OI-NN`, each with options, a Recommended Answer, and the Why; an applied item keeps a stub (heading, Status, Resolution Log link) and its full record moves to `decision-log.md`. Optional scope proposals sit in Reviewer Notes and block nothing unless you adopt them | Part 3, reviewer | Yes |
| 14 | `14-todo.md` | Product-manager to-do: open items register, consistency check, grill-me, mockups (each coverage row lists its frames' links and the URLs sent in emails or notifications, in their exact form), diagrams, delivery gate | End of part 3 | No |
| 15 | `15-implementation.md` | Use cases, and stated report or other section capabilities with no use case, as dependency-ordered tasks (`TASK-NN`) in waves, with a delivery status | Gated | Yes |
| 16 | `16-uat-bat-test-cases.md` | Business acceptance cases (`TC-[AREA]-NN`) traced to use cases (or the owning requirement section when there is none), NFRs, and tasks | Gated | Yes |
| 17 | `17-for-ppt.md` | Executive slide sequence and 30-second use-case videos | Gated | No |
| - | `decision-log.md` | Clarification, Marker, and Business review registers (companion file, created on first use) | As needed | No |

For a new `whole` BRD with at most six use cases and one or two personas, 05 and `06x` collapse into one chunk, `05-user-journeys-and-use-cases.md` (`chunking.md`). In `parts` and on a re-chunk, they stay separate.

**How the chunks relate:**

```mermaid
flowchart LR
    p1["Part 1<br/>00-05"] --> p2["Part 2<br/>06x, then 07"] --> p3["Part 3<br/>08-12"] --> r["13 Reviewer<br/>and accept loop"] --> t["14 To-do"]
    t -->|"to-do steps 1-3 done"| d["Step 5: use-case diagrams in 05,<br/>flowcharts in 06x"]
    t -->|"gate G1-G5 open"| c15["15 Plan"] --> c16["16 UAT/BAT"] --> c17["17 PPT brief"]
```

**Summary:** the body is written in three reviewed parts, reviewed by an independent agent, and turned into a to-do; the gated diagrams come once to-do steps 1-3 are done, and the three delivery chunks come on later runs, only once the whole to-do is cleared.

- Personas in 04 drive everything after them: one journey in 05, one `06x` chunk, and one matrix column each.
- The matrix (07) is derived from the use cases' actor fields and cross-checked both ways. The use case wins: a matrix cell that disagrees is corrected to match it, and an actor field that looks wrong becomes an open item.
- Accepted open items (13) are applied back into 00-12 and recorded in `decision-log.md`.
- The to-do (14) has five steps: resolve open items, consistency check, grill-me session, Figma mockups, and use-case diagrams with flowcharts (after steps 1-3, in parallel with step 4).
- The delivery gate requires all five steps `Complete` with evidence: to-do items resolved, open items closed, and no body markers; a current consistency check with no waiting finding; confirmed grill-me decisions; approved mockups and a confirmed prototype play-through; and diagrams checked against the use cases, with a consistency rerun (G1-G5 in `delivery-chunks.md`). `Deferred` and `Decided - pending application` count as open. A pending outside dependency needs a confirmed owner and `Needed before`, not delivery now. The gate is checked before each of 15-17; there is no override, and these chunks never add a requirement.

**What to expect:**

| | |
| --- | --- |
| You provide | A source (a pre-BRD, SoW, proposal, brief, product spec, RFP scope, old BRD, notes) or a topic. Optional: `AGENTS.md` and `ui-ux-global-constitution.md` in the project root, read automatically when present. |
| It asks you | The output format if not given; at most three intake questions (project name, source, personas); one short business-or-technical question for an unqualified "HLD" request unless context decides; the brand or key color, once, with the open items, when there is no UI/UX constitution (never under an answer policy); a decision on every open item. |
| It stops | After parts 1 and 2 until you say "continue"; and for 15-17, until the delivery gate is open. |
| It never | Puts technology, protocols, or implementation terms in the body; invents measures, targets, or behaviour; writes 15-17 (not even a draft) while the gate is shut; applies an open item without your decision; marks the BRD `Approved`, or fills Reviewed/Approved By, unless you name the approver, or an answer policy names an Approver stand-in and its sign-off conditions hold (a content change to an `Approved` BRD sets it back to `In Review`). |
| Done when | 00-14 exist (or 00-13 as combined sections plus the separate to-do), the open items are decided or explicitly left open, and the handoff reports the clarification markers, the matrix status, the to-do, the gate state, and any scope proposals for your choice. |

**Reference files:** `chunking.md`, `modes.md`, `parts-mode.md`, `transform-detection.md`, `sow-transformation.md`, `pre-brd-and-brd-mapping.md`, `proposal-and-brd-mapping.md`, `mermaid-diagrams.md`, `mermaid-syntax.md`, `use-case-quality.md`, `writing-style.md`, `decision-log.md`, `delivery-chunks.md`, `TEMPLATE-COMBINED.md`; the chunk templates in `chunks/`. `mermaid-syntax.md`, `pre-brd-and-brd-mapping.md`, and `proposal-and-brd-mapping.md` are shared copies ([Shared conventions](conventions-and-mappings.md#shared-conventions)). More detail: [`brd-unifier/README.md`](../brd-unifier/README.md).

**Feeds into:** the Pre-SDD, whose register its NFRs, integrations, constraints, and Technical Inputs pre-fill (the BRD's hand-off offers "Next hop: Pre-SDD (E2E Architect)" and raises the request on the board); the SDD (derive-from-BRD), once that Pre-SDD is G3-signed; and, for use cases, screens, mockups, and test cases, the LLD.

---

## 3. Pre-SDD (`pre-sdd-unifier`)

**Purpose:** the E2E Architect's hop between the BRD and the SDD. It runs the Pre-SDD (pre-solution design) for one system: it turns the business expectations in the system's finished BRDs into settled technical numbers (TPS and RPS, latency budgets, availability, RTO and RPO, data growth, bandwidth, cost) and shape decisions (hosting target, fault scope, DR strategy per failure scope, topology, data-store shape), with a person confirming every value. It covers all 70 checklist items of the Pre-SDD Architecture Standard (`BUS-01` to `ECO-06`) through the Standard's gates G0 to G3; the Standard and the Quick Discovery Guide are kept verbatim in `reference/`. It settles numbers and shape, never products, versions, or the architecture style, and its G3-signed handoff guide locks them for the SDD.

**Usage:** `pre-sdd-unifier [quick|full] [web|prompt] [chunks|combined] [light]` (full is the default; `light`: `pre-sdd-unifier/SKILL.md` § Light run).

- `full` (default): stages 1 to 4, ending at the G3 sign-off stop. `quick`: the discovery only; it claims no gate (its gate label reads `Discovery`) and authorizes no SDD.
- `web` (the recommended input path): the Studio, one offline HTML file that opens from disk with no server and no network call, opens filled from the BRDs; you answer, tick to confirm, and save, and the skill picks up the saved file. `prompt`: the same questions in chat, up to four at a time. Asked once per run when not given; the path can change at any stage boundary.
- **One calculator.** Every number, shape, and gate comes from one engine, `studio/src/engine.js`. The Studio bundles it, and the skill runs it under Node.js through `studio/cli.mjs`, so both input paths give the same results. No number is worked out by hand or in prose.

| Stage | What happens | Ends at |
| ----- | ------------ | ------- |
| 1. Discovery | The classification (change type HDR-07, intended target HDR-08), the fault scope, and the minimum numbers; every open question becomes an unknown `QD-NN` with an owner and a due date | The discovery summary; a `quick` run ends here |
| 2. Register | The header rows, the migration overlay switch, then the 70 items one group at a time (BUS, SEC, DAT, INT, CAP, REL, OPS, ECO), pre-filled with their sources; every `Open` entry gets an owner name and a due date | The G1 review stop |
| 3. Assess | The calculations (`CALC-NN`), the DR strategy per failure scope, the target shape and its conflicts, the path, and the shape-level options with their costs and TCO (weighted only with approved weights) | The G2 review stop: a feasible shortlist, or a blocker |
| 4. Confirm and decide | One confirm per group for every `Estimated` value left; people take the decisions (a topology or DR override, the chosen option); validation; the write-up and the review | The G3 sign-off stop |

**Chunks** (folder `./pre-sdd-[slug]/`, index `[slug]-pre-sdd-master.md`; combined: `PRE-SDD-[ProjectName]-vX.Y.md`; rules: `chunking.md`):

| # | File | Content | Written |
| - | ---- | ------- | ------- |
| 00 | `00-cover-and-changelog.md` | Title block (version, mode, gate label, engine version, signers), Document Lineage (source BRDs with keys, versions, statuses, and links; the consuming SDD), Changes Log, indexes | Quick and full |
| 01 | `01-business-brief.md` | The header rows HDR-01 to HDR-10 (§ 1.1); outcome, scope, critical journeys, and business constraints, linked to the BRD | Quick and full |
| 02 | `02-classification-and-path.md` | Classification (path code, hybrid, overlay, recovery tier, closest worked example), path evidence, hybrid boundary | Quick and full |
| 03a to 03h | `03a-register-business.md` to `03h-register-economics.md` | The register, one chunk per group (BUS, CAP, REL, DAT, SEC, INT, OPS, ECO); each row is a `### <ROW-ID>` heading with its entries, each with its status, source, and who confirmed it | Quick (the stage 1 rows answered; every other value `Estimated` with its source, or `Open`) and full |
| 04 | `04-targets-and-calculations.md` | Targets by entry ID; every `CALC-NN` with its formula, inputs, result, and status | Full |
| 05 | `05-target-shape.md` | Hosting, topology, DR strategy per failure scope, data and network shape, conflicts; the infrastructure, network, and DR diagrams, plus the others the engine writes | Full |
| 06 | `06-existing-estate.md` | Brownfield inventory, observed baseline, constraints, as-is and to-be | Full, brownfield or mixed change only |
| 07 | `07-options-and-economics.md` | Options (shapes, never products), the hard-constraint filter, a comparison with approved weights only, TCO | Full |
| 08 | `08-migration-overlay.md` | The overlay rows per workload, 7R per workload, cutover and fallback, transfer math, hazards, waves | Full, migration overlay only |
| 09 | `09-decisions.md` | Requirement-to-consequence trace, decision tree (`DT-01` to `DT-15`), rule trace, the Pre-SDD ADRs, the SDD ADRs it drives | Full |
| 10 | `10-validation-risks-unknowns.md` | Blockers, conflicts, advisories, unknowns (`QD-NN`) with owner and due date, risks (`R-NN`), the hard entries still `Open` with their exceptions | Quick and full |
| 11 | `11-gate-and-sign-off.md` | G0 to G3, the G3 checklist (`G3-01` to `G3-14`), the sign-off register per role, conditions, exceptions, "SDD initiation authorized by" | Full |
| 12 | `12-sdd-handoff-guide.md` | The contract `sdd-unifier` reads: version, gate, and signers; the lock list (each locked entry with what it measures, its value, its status, its owner, and its SDD landings), the calculations §18 cites, and the landing table; what is left to the SDD; conditions, exceptions, and unknowns; the open-item rule; the `PSDD/<ID>` citation format | Full |
| 13 | `13-open-items-and-clarifications.md` | Reviewer findings `OI-NN`, each with options, a Recommended Answer that an engine operation can apply, and the Why | Full, reviewer |
| - | `decision-log.md` | Proposal record; Clarification, Marker, and Business review registers; walkthrough and delegation history; Sign-off record (companion file, never merged) | As needed |
| - | `studio/` | `project-state.json` (the project state of record), `pre-sdd-studio.html` (the Studio with this project inside), and the engine's output: `model.json`, `blueprint.json` and `blueprint.yaml`, `fragments/`, `diagrams/` | From setup |

**How the chunks relate:**

```mermaid
flowchart LR
    s1["Stage 1<br/>Discovery"] -->|"quick: write-up 00-03h, 10"| q(["Discovery only,<br/>no gate"])
    s1 --> s2["Stage 2<br/>Register, 70 items"]
    s2 -->|"G1 review stop"| s3["Stage 3<br/>Assess: CALC-NN,<br/>shape, options"]
    s3 -->|"G2 review stop"| s4["Stage 4<br/>Confirm and decide"]
    s4 --> wu["Write-up 00-12<br/>from engine fragments"] --> r["13 Reviewer<br/>and accept loop"]
    r --> g3["G3 sign-off per role<br/>11 and 12 rewritten"]
    g3 -->|"Approved"| sdd(["sdd-unifier loads<br/>and locks chunk 12"])
```

**Summary:** the register is filled in four stages, pre-filled from the BRDs, earlier answers, engine derivations, and the defaults appendix, and confirmed by people one group at a time; a quick run stops after the discovery and claims no gate. The engine computes every number, shape, and gate, the write-up pastes its fragments unchanged, an independent reviewer writes chunk 13, and only a G3 signed by people, role by role, lets the SDD load and lock the handoff guide.

- Every entry has a status (`Open`, `Estimated`, `Confirmed`, or `N/A`) and a source. Only a person confirms a value, by a tick in the Studio or an answer in chat, recorded with who and when. A business number the sources do not give stays `Open` and reads TBD, never zero.
- An item the Standard answers per journey, transaction type, failure scope, dataset, workload, or external system holds several entries (`REL-03.2`); `.1` is the primary entry, and the engine picks a DR strategy per failure scope.
- Only REL-01 (availability), REL-03 (RTO), REL-04 (RPO), and CAP-07 (P99 latency) take a proposed target, with its reason; the entry stays `Open` until a person or an answer policy picks it. Forecasts, measurements, and other facts only a person gives are never proposed.
- The engineering factors come from the owner-approved defaults appendix, `reference/policy-appendix.md`, pre-filled as `Estimated` for a person to confirm per group.
- The chunk templates mark each engine fragment with `<!-- ENGINE-FRAGMENT: <name> -->`; the fragment is pasted unchanged, and a wrong value is fixed in the project state and recomputed, never in the chunk.
- G3 needs every line of the G3 checklist ticked (`Done`, or `N/A` with a reason) and each applicable role of the Standard's sign-off register signed; one person may hold several roles. `Approved with conditions` lets the SDD start when every condition (`COND-NN`) has an owner and a due date. Only a named person grants a time-bound exception (`EXC-NN`) that lets an `Open` hard entry pass.
- One update, one version: a content change after G3 sends G3 back to `Review`, and every applicable role signs again. A new BRD version that changes nothing in the Pre-SDD is recorded without new signatures.

**What to expect:**

| | |
| --- | --- |
| You provide | One or more finished BRDs of one system (folders or combined files), and optionally a Studio v2.2 project file or handoff ZIP to import (the BRD start conditions still hold; its values come in as `Estimated`, and its decision history is not imported). Node.js on the PATH. |
| It asks you | The input path and the output mode if not given; at most three intake questions (system name, source BRDs, mode) and the confirmer's name; once, whether to go on from a BRD that is not `Approved`; each stage's questions, with pre-filled values asked as keep or change and one confirm per group; the owners and due dates of the `Open` entries, in batches; the migration overlay switch; option costs, the TCO horizon, and the criterion weights; the stage 4 decisions; a decision on every open item; the G3 checklist ticks and each role's signature. |
| It stops | After the discovery in `quick` mode; at the G1 and G2 review stops until you say "continue"; at the G3 sign-off stop until the signers sign (no answer policy passes it); when Node.js is missing; when a source BRD is unfinished or there is no BRD. |
| It never | Names a product, a version, or the architecture style (a provider only when the business makes it a hard constraint); guesses a business number; works out a number by hand or edits an engine fragment; writes `Confirmed` for a value, signs G3, ticks the checklist, or grants an exception; edits a BRD, an SDD, or an LLD; starts another skill in `team` run mode. |
| Done when | Quick: the discovery chunks exist, with every unknown's owner and due date. Full: chunks 00-13 (or their combined sections) exist from the engine's fragments, the open items are decided or explicitly left open, and G3 is signed, or the board row names the stop it waits at. The handoff reports the gate and the G3 status, the signers per role, the engine version, the conditions, exceptions, and unknowns with owner and due date, the open items by status, the questions only a BRD owner can answer (raised as requests to `brd-unifier`), and, under an answer policy, the policy choices without a source. |

**Requirements:** Node.js on the PATH for the engine and the CLI; the Studio needs only a browser ([Installation and usage](setup.md#installation-and-usage)).

**Reference files:** `chunking.md`, `register-and-entries.md`, `prefill-and-derivation.md`, `stages-and-input.md`, `engine-and-studio.md`, `classification-and-paths.md`, `gates-and-signoff.md`, `options-and-economics.md`, `migration-overlay.md`, `handoff-guide.md`, `review-and-open-items.md`, `decision-log.md`, `TEMPLATE-COMBINED.md`; the chunk templates in `chunks/`; the method in `reference/` (the Standard, the Quick Discovery Guide, `policy-appendix.md`); the worked examples and `ERRATA.md` in `examples/`; the engine, CLI, Studio, and schemas in `studio/`; the design notes and tests in its own [`README.md`](../pre-sdd-unifier/README.md).

**Feeds into:** the SDD. Once G3 is signed, the E2E Architect raises `Hand-off: Pre-SDD [slug] v<X.Y> is G3-signed` to the Software Architect (in `solo` run mode it offers to start `sdd-unifier` now). `sdd-unifier` reads chunk 12, the master's gate line, and chunk 11, and locks every item the lock list names ([Pre-SDD to SDD](conventions-and-mappings.md#pre-sdd-to-sdd-rules-sdd-unifierbrd-to-sddmd--pre-sdd-inputs-locked-contract-pre-sdd-unifierhandoff-guidemd)). Questions only a BRD owner can answer go to `brd-unifier` as requests.

---

## 4. SDD (`sdd-unifier`)

**Purpose:** the Solution Design Document. It owns the HOW, within the numbers and shape the Pre-SDD locks. It derives an SDD from one or more BRDs and their G3-signed Pre-SDD (`brd-to-sdd.md`), or transforms an existing SDD. A request for a new SDD with no BRD writes no SDD content: its material goes to the Product manager to become the BRD, and the chain runs BRD, then Pre-SDD, then SDD. An SDD built before these rules is kept as it is.

**Usage:** `sdd-unifier [chunks|combined] [parts|whole] [light]` (`light`: `sdd-unifier/SKILL.md` § Light run).

- `parts` (with checkpoints; default in chunks mode): three parts, stopping for your review after parts 1 and 2 (`parts-mode.md`; a light run passes the checkpoints). Part 1 settles the architecture, infrastructure and network, ADRs, and service decomposition; part 2 writes the per-service specs and the three registries, then reconciles them; part 3 writes performance and capacity, environments, the runbook, and the appendix, runs the review and the open items loop, then tries the e2e gate.
- `whole`: chunks 00-18 in one run; chunk 19 follows in the same run only if the e2e gate opens. Combined mode, merges, re-chunks, and targeted updates always run `whole`.

**Chunks** (folder `./sdd-[slug]/`, index `[slug]-sdd-master.md`; rules: `chunking.md`):

| # | File | Sections | Content | Written |
| - | ---- | -------- | ------- | ------- |
| 00 | `00-cover-and-changelog.md` | Cover | Title block, Document Lineage (source BRDs with keys; the source Pre-SDD, key `PSDD`; child LLDs with the SDD version each reflects), Changes Log, indexes | Part 1 |
| 01 | `01-executive-summary-scope-risks.md` | §1-§5 | Executive summary (with Project Type), scope, assumptions, risks, glossary | Part 1 |
| 02 | `02-ecosystem-overview.md` | §6 | Full platform stack and ecosystem-level rules, from the ecosystem selection, each row with its Status and Source, plus the Integration landscape of the external systems | Part 1 |
| 03 | `03-users-and-use-cases.md` | §7 | Actors, use case diagram, §7.3 Use Case Traceability (one row per BRD use case) | Part 1 (§7.3 columns completed in part 2) |
| 04 | `04-architecture-style-and-diagrams.md` | §8.1-§8.3 | Architecture style, context diagram, high-level architecture | Part 1 |
| 05 | `05-workflows-and-sequences.md` | §8.4-§8.5 | Workflow and sequence diagrams for the critical flows | Part 1 |
| 05a | `05a-infrastructure-and-network.md` | §8.6-§8.7 | Infrastructure (deployment topology, data stores, backup and disaster recovery, scaling) and network (zones, ingress, egress to each external system, TLS, ports and protocols) | Part 1 |
| 06 | `06-principles-and-decisions.md` | §9-§10 | Architecture principles, ADRs | Part 1 |
| 07 | `07-cross-cutting-concerns.md` | §11 | Data modeling, multi-tenancy, deployment, observability, configuration, security defaults | Part 1 |
| 08 | `08-integrations.md` | §12 | Every external integration with protocol, auth, timeout, retries, fallback | Part 1 |
| 09 | `09-services-summary.md` | §13 | One row per service or module (Type), with the BRD use cases it owns and its status | Part 1 |
| 10 | `10-events-hub.md` | §14 | Centralized Event Hub: topics, events, envelope, payload contracts, and in-process domain events (§14.10) (the event registry) | Part 2 |
| 11 | `11-api-contracts.md` | §15 | One `API-NN` contract per synchronous domain or provider integration, HTTP or in-process port call (the API registry); standard database, Vault, and identity-provider client calls are infrastructure configuration | Part 2 |
| 12 | `12-centralized-user-roles.md` | §16 | Roles, permission tokens, capability and permission matrices (the role registry) | Part 2 |
| 13a, 13b, ... | `13a-service-[slug].md` | §17.X | Full spec of one service or module: boundaries, logic, data model, APIs, events, errors, observability | Part 2 |
| 14 | `14-performance-and-capacity.md` | §18 | Load estimates, throughput targets, peak scenarios, stress testing, NFR targets (one §18.5 row per BRD NFR) | Part 3 |
| 15 | `15-environments.md` | §19 | Dev, SIT, UAT, Prod | Part 3 |
| 16 | `16-operations-runbook.md` | §20 | Procedures, diagnostics, on-call | Part 3 |
| 17 | `17-appendix-and-wishlist.md` | §21-§22 | Appendix, wishlist | Part 3 |
| 18 | `18-open-items-and-clarifications.md` | §23 | Reviewer findings `OI-NN`, each with a Recommended Answer and the Why, plus the items the author must raise (a use-case overlap between BRDs, a conflict between a project file and a source, behaviour no BRD use case covers, a chunk 19 source problem that a chunk 19 claim depends on or that lies in text the request changed, a business review remainder). Optional scope proposals sit in Reviewer Notes and block nothing unless you adopt them; a chunk 19 check finding that no chunk 19 claim depends on, in text the request did not change, is noted there too, for its owner | Part 3, reviewer |
| 19 | `19-e2e-system-design.md` | §24 | End-to-end view consolidated from 02-13x and checked against them on every write: landscape, fan-out maps, sync edges, sagas | Gated (E1-E4) |
| 20 | `20-for-ppt.md` | - | Architecture deck brief for a deck-generating agent (system design, infrastructure, network, and integration slides), every claim cited to the SDD; derived, never merged, not read by `lld-unifier` | On request, once the e2e gate is open |
| - | `decision-log.md` | - | Ecosystem and questionnaire records; Clarification, Marker, and Business review registers (companion file) | As needed |

**How the chunks relate:**

```mermaid
flowchart LR
    p1["Part 1<br/>00-09 and 05a"] --> s13["Part 2: 13x<br/>service specs"] --> s10["10 Events"] --> s12["12 Roles"] --> s11["11 APIs"] --> rec["§7.3 columns,<br/>step 6a reconcile"]
    rec --> p3["Part 3<br/>14-17"] --> r["18 Reviewer<br/>and accept loop"]
    r -->|"gate E1-E4 open"| e2e["19 End-to-end design"]
    e2e -.->|"on request"| deck["20 Deck brief"]
```

**Summary:** the service specs are drafted first, then consolidated into the three registries and reconciled against them; the review follows, and the end-to-end design is written last, only when all four e2e gate conditions are met. The deck brief follows on request, behind the same gate.

- Chunks 10, 11, and 12 are the contract registries: topic and event names, API method and URI, role names and permission tokens in every `13x` chunk must match them character for character. Divergences go to §14.8, §15.5, or §16.12 and are never reconciled silently.
- §7.3 is a consolidated view: owner from 09, entry points from the `13x` List of APIs (an `Event:` or `Schedule:` trigger from its Input table), flows from 05, APIs from §15.2, events from §14.5 and §14.10.
- Step 6a also checks each new or changed `13x` data model: the ERD and Tables Design show the same tables and keys, every shared-schema key and index includes `tenant_id`, a column a rule relies on is NOT NULL or its null case is stated, and retention covers every table.
- The e2e gate requires every open item to read `Accepted - applied`, `Adjusted - applied`, or `Rejected`; every divergence row `Fixed in vX.X`; no unresolved value that an end-to-end claim depends on, wherever its marker sits (every live `[NEEDS CLARIFICATION: ...]` marker is classified in the E3 marker inventory (in the master, or the combined cover), with its owner and why it blocks or not); and contract reconciliation after the final relevant change, recorded with its order, not a date alone (E1-E4, SKILL.md step 8b). `Deferred` and other unapplied items, and divergence rows with no Status, block it. A `[TBD - EXTERNAL: ...]` placeholder does not block while the external system is only a named black box with its API IDs. An SDD gated before the inventory existed builds it at its next gate check. There is no override.
- Chunk 11 §15.1 carries the standard refusals every HTTP contract inherits (405, 413, 415, and an origin refusal when browsers authenticate with a cookie) and the Request body policy. A `TBD - external` contract still fills our side: its stand-in until the provider documentation arrives, and the BRD phase that needs it. §11.4 gives each mandatory log field its meaning. An interim component the LLD records gets one line in its owner's `13x`, linked to the LLD row.
- The review also checks that each request DTO carries every datum each command variant needs, that every caller §7.3 shows sits in its contract's §15.2 Consumer (caller) cell, and that the data an acceptance criterion names has a contract field and a stored column.
- The SDD never writes a Specs chunk: the LLD owns Specs.

**What to expect:**

| | |
| --- | --- |
| You provide | One or more finished BRD folders or combined files (a BRD with a part still pending is refused) with the G3-signed Pre-SDD of the same BRDs, or an existing SDD to transform. Optionally, in the project root: `AGENTS.md` or `AGENT.md`, `CLAUDE.md`, `ui-ux-global-constitution.md`, `[project-slug]-eco-system.md`, and a product map (for example `features-map.md`), which is checked against the BRDs and raises open items, never applied over them; none is ever requested. |
| It asks you | The output format if not given or implied (an SDD already in the folder keeps its own mode); at most three intake questions; greenfield or brownfield; when deriving from a BRD, the architecture questionnaire (accept all, or walk through eight questions); the ecosystem selection (accept all proposed, answer one by one, or import `[project-slug]-eco-system.md`, asking about each conflict between the file and a locked row); conflicts between BRDs; a decision on every open item; an optional walk through the gate-blocking markers that are design choices (a provider fact, legal basis, or business number stays marked and goes to its named owner as an exact question); once, whether to derive from a source BRD that is not `Approved`; one short business-or-technical question for an unqualified "HLD" request unless context decides; at the end of a full build, whether to run the business review before the LLD, with a recommendation (also in a light run). |
| It stops | Before any chunk of a new SDD while its Pre-SDD is missing or not signed (one handoff request to the E2E Architect; no answer policy passes it); after part 1 (architecture, infrastructure and network, ADRs, services) and part 2 (service specs and contracts) until you say "continue"; and for chunk 19 and the deck brief (chunk 20), until the e2e gate is open. |
| It never | Fills the ecosystem silently; assumes microservices; invents an external API contract (provider fields stay `TBD` until documentation or your explicit answer supplies them); invents an IP range, CIDR, hostname, or vendor product; creates or renumbers a BRD use case; writes into a child LLD; edits a locked Pre-SDD item or the Pre-SDD, or reads the Pre-SDD skill's rule files (a disagreement is an open item owned by the E2E Architect). |
| Done when | 00-18 (or their combined sections) exist and are reconciled, the open items are decided or explicitly left open, and chunk 19 is checked and `Open - Up to date`, or reported `Locked` or `Stale` with the blockers. The handoff reports contracts and lineage (with out-of-date child LLDs), the Pre-SDD (version, gate, signers, the locked items applied by SDD place, the open conditions as §4 risks, the open items raised to the E2E Architect, or why none was loaded), the use-case trace per BRD, the gate state, the deck brief state, the open items (including those decided and pending application), proposed endpoints, scope proposals, and the questions only a BRD owner can answer, as follow-ups for `brd-unifier`. |

**Reference files:** `chunking.md`, `modes.md`, `parts-mode.md`, `architecture-questionnaire.md`, `eco-system-template.md`, `decision-log.md`, `transform-detection.md`, `source-transformation.md`, `proposal-and-sdd-mapping.md`, `brd-to-sdd.md`, `sdd-quality.md`, `mermaid-diagrams.md`, `mermaid-syntax.md`, `deck-brief-rules.md`, `TEMPLATE-COMBINED.md`; the chunk templates in `chunks/`. `eco-system-template.md`, `mermaid-syntax.md`, and `deck-brief-rules.md` are shared copies ([Shared conventions](conventions-and-mappings.md#shared-conventions)). More detail: [`sdd-unifier/README.md`](../sdd-unifier/README.md).

**Feeds into:** the LLD, or first the optional business review. A full build ends by asking you whether to run the review. On yes, the Software Architect raises `Hand-off: SDD [slug] v<X.Y> is ready for the business review` to the Business owner, and keeps the LLD request on the board for after it; on no, `Hand-off: SDD [slug] v<X.Y> is ready` to the Tech Lead. In `solo` run mode it offers to start that skill now. By default one LLD covers every service in chunk 09 (one `04-implementation/` file each); a large system can be split into several LLDs, each registered in chunk 00.

---

## 5. Business reviewer (`business-reviewer-unifier`)

**Optional, after the SDD.** Worth running when the product is complex, sensitive, or high-stakes (for example money, sensitive personal data, health, or regulated work): the panel goes deeper than each skill's own review and makes the product stronger. Its place is after the SDD and before the LLD: the whole panel, architect included, then has the BRD, Pre-SDD, and SDD to challenge, and its fixes stay in documents before the LLD and the code build on them. It can still run at any point. Simple or medium, non-sensitive products can skip it. A full SDD build ends by asking you whether to run it, with a recommendation. When you skip it, no other skill waits on it, and its board row stays `Not started`.

**Purpose:** a multi-angle adversarial review panel over business and design documents (pure-business docs, domain identification, service boundaries, project preparation, a pre-BRD when there is one, BRDs, a Pre-SDD when there is one, SDDs), driven to resolution. It is the cross-document panel; it is separate from the single reviewer pass built into each authoring skill.

**Usage:** `business-reviewer-unifier [panel|walkthrough|apply|verify] [light]` (`light`: the five default personas, no add-on offer, and each review point takes its recommended option without asking, except facts only you can give). With no phase argument, the phase is detected from the tracker; a new review flows from `panel` into `walkthrough`. An explicit `panel` stops after the findings.

| Phase | What happens |
| ----- | ------------ |
| `panel` | Dispatches the reviewer personas and builds `review-comments-tracker.md` in the project root, with `review-panel-findings.md` (every raw finding, with its Why and Direction) next to it. |
| `walkthrough` | Resumes point-by-point resolution with you; each decided point is applied at once. |
| `apply` | Applies decided points not yet applied (for example when you decided several first) across the whole document chain. |
| `verify` | Cleared-context consistency re-review. It fixes confirmed remnants and asks you when one has two or more possible fixes, then writes the close and the hand-offs to the owning skills. |

**Panel:** Business Owner, Domain SME, Product Manager, Principal Architect, and Document Consistency. The SME's domain is the customer's business, confirmed before dispatch. Security, Finance/Legal, and UX join only on request. A pre-BRD is in scope only when one exists, and so is a Pre-SDD, which is reviewed but never edited; LLD version records are lineage context, not review targets. Before the walkthrough, you may ask a reviewer for more once; new findings join both files. The raw findings file is fixed once the walkthrough starts.

**What to expect:** you point it at the documents and decide each point; it applies only decided changes. It keeps each document's template structure. Each point that changes a BRD or SDD gets one record in that document's `decision-log.md` Business review register, with a `Rule home:` link to the section that now states the rule; other documents note a supersession on both sides, and a pre-BRD's story stays in the tracker. A change needing a new structure is recorded for the skill owner. It never edits an LLD or a Pre-SDD (a decision that targets either goes to its hand-off), owner-managed open items or lineage rows, BRD step 5 diagrams, or gated content. It marks existing gated outputs `Stale` and repoints links after file renames.

A changed BRD or SDD gets one minor version bump and one Changes Log row for the review session; that row's Reviewed and Approved By cells stay empty until the owner approves, and an `Approved` BRD or SDD goes back to `In Review`. A changed business document gets its own version bumped and a changelog entry in its header. In a pre-BRD it changes Answer cells and recomputes affected formulas; it adds no version or changelog, and the close notes that the unchanged investor verdict predates the edits. At the hand-off, `sdd-unifier` reruns the §7.3 and contract-registry checks, checks lineage and the e2e gate, and runs a delta review of the chunks the review changed; you decide any new open items it raises.

**Done when:** no points remain `Pending`, accepted changes are applied, partial acceptance, rejection, and deferral are recorded, and the verification pass and hand-offs are in the tracker. The close reports statuses, structural decisions, the rejections an answer policy took, skill changes requested, touched files, versions, and hand-offs in chain order ([Lineage and change flow](conventions-and-mappings.md#lineage-and-change-flow)).

**Reference files:** `reviewer-personas.md`, `panel-orchestration.md`, `tracker-schema.md`, `walkthrough-protocol.md`, `apply-and-verify.md`. More detail: [`business-reviewer-unifier/README.md`](../business-reviewer-unifier/README.md).

---

## 6. LLD (`lld-unifier`)

**Purpose:** the Low-Level Design. It specifies services to an implementation-ready level that any AI agent or developer can build from.

**Usage:** `lld-unifier [chunks|combined] [parts|whole] [light]` (chunks is the default; `light`: `lld-unifier/SKILL.md` § Light run). The arguments set only the output mode, the generation option, and the light run; the skill always asks for the direction first:

- **from-sdd:** greenfield, design before code exists (`sdd-to-lld.md`).
- **from-code:** reverse-engineer an LLD from an existing codebase (`code-extraction.md`).
- **hybrid:** compare an SDD with complete code and mark the drift (`hybrid-drift.md`). When only some services have code, the built ones are read from code and the rest get a "not yet built" placeholder.

Generation option (`parts-mode.md`):

- `parts` (with checkpoints; default for a first build in chunks mode): three parts, stopping for your review after parts 1 and 2 (a light run passes the checkpoints). Part 1 writes the frame, the stack, and the libraries (00 to 03a); part 2 the service files, the data model, the contracts, and the rules (04 to 08); part 3 the rest, the Specs, and the review.
- `whole`: chunks 00-18 in one run. Combined mode, merges, re-chunks, and every request on an existing LLD run `whole`.

**Chunks** (folder `./lld-[slug]/`, index `[slug]-lld-master.md`; rules: `chunking.md`):

| # | File | Sections | Content |
| - | ---- | -------- | ------- |
| 00 | `00-metadata.md` | Metadata | Title block, direction, Related BRD(s) with keys, Related SDD, source code path, Changes Log, flag summary |
| 01 | `01-purpose-and-scope.md` | §1-§4 | Purpose, scope (the services this LLD covers), assumptions, glossary |
| 02 | `02-context.md` | §5 | Bounded context, upstream and downstream, cross-service dependencies |
| 03 | `03-architecture.md` | §6 | Component and deployment topology, process and profile wiring per runtime role (§6.2a), runtime stack, the style as operationalised with its shared code and wiring (§6.4) |
| 03a | `03a-libraries-and-conventions.md` | §6.5 | Libraries by concern with each Status (`RestClient` for synchronous calls, records for DTOs), the coding conventions with a pointer to the chunk that holds each detail, per-service departures. An LLD written before it has none |
| 04 | `04-implementation/<service>.md` | §7 | One file per service: responsibility, class map with each entry point's authorization and the interim components (§7.2), pseudocode with an outcomes table per load-bearing operation (§7.3), patterns, DI graph, transactions, errors, use-case workflows (§7.8) |
| 05 | `05-data-model.md` | §8 | ERD (keys and relationships), tables (columns, with a Source per row), indexes, multi-tenancy, migration plan in apply order (§8.5), retention with the personal-data inventory (§8.6), encryption |
| 06 | `06-api-contracts.md` | §9 | Endpoint inventory with `API-NN` and permission tokens, request and response shapes, OpenAPI snippets, in-process port contracts (§9.6) |
| 07 | `07-event-contracts.md` | §10 | Topics, schemas, producer and consumer specs, DLQ strategy, in-process domain events (§10.6) |
| 08 | `08-state-and-rules.md` | §11 | State machines, cross-service rules, algorithms, the state by producer by job matrix (§11.4) |
| 09 | `09-cross-cutting.md` | §12 | Auth and tenant, idempotency end to end (§12.2), resilience (defaults, then one row per Resilience4j instance with its Source), outbox, saga, errors with the filter chain (§12.6), request body limits (§12.6a), logging, tracing (`use_case`), config, health |
| 10 | `10-operations.md` | §13 | Configuration and environment-varying values (§13.1a), metrics, logs, dashboards, alerts, runbook, on-call |
| 11 | `11-security.md` | §14 | Data classification, PII, secrets, authorization, threats, compliance |
| 12 | `12-performance.md` | §15 | SLOs, caching, hot-path indexes, bulkheads, pool sizing, derived timeouts, outbound clients (§15.4a to §15.4c), peak scenarios, load tests |
| 13 | `13-testing.md` | §16 | Test pyramid, Testcontainers, contract and e2e tests, e2e specs tagged with use case and test case IDs (§16.8), external dependency stand-ins (§16.9) |
| 14 | `14-frontend.md` | §17 | Only when there is a UI: component tree, state, routes with their BRD screens and use cases (§17.3), inbound links, async action states, idempotent submissions (§17.3a to §17.3c), i18n, RTL, a11y, client mirrors of server rules (§17.10) |
| 15 | `15-open-questions.md` | §18 | The author's own index of `> Confirm:` and `> TODO:` flags, drift markers, pending decisions, and policy findings, plus a confidence summary (§18.5) that counts the open flags in every section |
| 16 | `16-references.md` | §19 | Source documents and their state, ADR links, schemas, runbooks, and the use-case trace index (§19.9) |
| 17 | `17-specs.md` | §20 in combined | Specs: Mission, Tech Stack, Roadmap, Project Type, synthesised after the body; `impl-unifier` reads it for its plan (also usable as a SpecKit `/constitution` input) |
| 18 | `18-open-items-and-clarifications.md` | §21 in combined | Reviewer findings `OI-NN` the author did not flag, each with options, a Recommended Answer, and the Why |
| 19 | `19-for-ppt.md` | - | Implementation deck brief for a deck-generating agent (clean code, code architecture, API statistics and contracts, database design and practices, integrations with failover), every statistic computed from the LLD; derived, never merged; written on request, once chunk 18 is cleared |
| - | `decision-log.md` | - | Stack approval record with its overrides, clarification register, delegation history (companion file, created on first use, never merged) |

**How the chunks relate:**

```mermaid
flowchart LR
    q["Direction?<br/>from-sdd, from-code, hybrid"] --> st["Stack approval"] --> body["Body 00-16 with 03a<br/>one 04 file per service"] --> tr["6a Trace check<br/>when applicable"] --> sp["17 Specs"] --> reg["6c Own row when the<br/>SDD has Child LLDs"] --> r["18 Reviewer"]
    r -.->|"on request, 18 cleared"| deck["19 Deck brief"]
```

**Summary:** the stack is approved first (an override goes up to SDD §6), then the body is written from the SDD, the code, or both; the use-case trace is checked when applicable, the Specs are synthesised from the finished body, the LLD registers itself when its SDD has a Child LLDs table, and an independent reviewer writes chunk 18 last. The deck brief follows on request, once chunk 18 is cleared.

- Chunk 04 is the load-bearing split. Each `04-implementation/<service>.md` holds one `### KEY/UC-NN: Title` block with a traceability line per active use case it owns. Work requested by the BRD or SDD but covered by no use case gets a `### Workflow:` block, a link to what it realises, and no invented UC ID, `@UseCase`, or trace-index row.
- Chunk 15 is the author's own flag index; chunk 18 is the reviewer's external findings. They never duplicate each other.
- Chunk 16 §19.9 is the production-bug entry point: one row per SDD §7.3 row, each cell read from its home.
- Chunk 14 is omitted, not stubbed, when there is no UI. A route that serves a `### Workflow:` block reads `None - no BRD screen` in both BRD columns and carries no route data; when its screen has a BRD chunk 14 row, it cites that row instead, carries `screen` data only, and its use-case cell says `None - no BRD use case`.
- The BRD trace applies when a source SDD derives from BRDs. Without a source SDD or source BRD, the trace slots say so and workflows use names.

**What to expect:**

| | |
| --- | --- |
| You provide | An SDD folder or combined file (from-sdd), a code path (from-code), or both (hybrid). The BRDs are found through the SDD's lineage. When the project has them, its product map and UI constitution are read as inputs: a disagreement with the SDD or BRD goes up the chain as an open question, never into the LLD. |
| It asks you | The output mode if not given (an existing LLD keeps its own); the direction (always, with a suggested default that the records set); at most three intake questions; the Project Type when neither the SDD nor an existing LLD's Specs records it; the runtime stack approval (asked in from-sdd and for services not yet built; from-code and hybrid read the manifests; approve all, change one by one, or replace all with a pasted list or an `eco-system-template.md` file), where an override is carried up to SDD §6 through `sdd-unifier`; roadmap phases when the SDD has no natural breaks, the BRDs are not phase-based, and the LLD records no grouping; on an existing LLD, one offer covering changed SDD chunks, BRD versions, test-case state, and mockup rows. A missing version pin is flagged in §6.3 and routed to SDD §6 through `sdd-unifier`, never asked here. Every question except the direction is asked only when no record (the SDD and its decision log, the project instruction file, the LLD's decision log, the existing LLD) answers it; when records disagree the question names both sources. |
| It stops | When the SDD is unfinished (a part still pending, or §7.3 still `Pending (part 2)`); after parts 1 and 2 of a first build until you say "continue"; and for the deck brief (chunk 19), until chunk 18 is cleared. |
| It never | Picks a direction silently; invents class names, columns, topics, or version pins (it flags them); creates a use case, test case, or screen ID; writes into the SDD beyond its own Child LLDs row. |
| Done when | The body, the Specs, and chunk 18 (or their combined sections) exist, and the handoff reports flag and drift counts, the stack approval (each override with the SDD version that adopted it), the decision log, the deck brief state, the use-case trace per BRD when applicable, and the Child LLDs row when an SDD lineage table exists. On an existing LLD, it also names the SDD and BRD versions the LLD reflects and which chunks were refreshed or left. |

**Key behaviors:**

- from-code and hybrid dispatch two specialist agents: `feature-dev:code-explorer` for structural discovery and `code-documentation:docs-architect` for narrative synthesis (`agent-orchestration.md`).
- Confidence and pattern rules (`confidence-rules.md`, `pattern-rules.md`) govern how inferred facts are marked and which patterns apply.
- Reads a modular-monolith SDD too: each module gets its own `04-implementation/` file, in-process port contracts go to 06 §9.6 and in-process domain events to 07 §10.6. Broker, DLQ, and HTTP resilience rules apply only to integration traffic. An in-process event uses the outbox only when the SDD's §14.10 Delivery line is durable. The outbox carries every side effect that must follow a state change and must not be lost: integration events, writes to an external provider, and in-process events under a durable Delivery line.
- The reviewer's risk surfaces are one list in `SKILL.md` step 7: standing checks for every LLD (among them jobs against state producers, SQL validity, silent branches, data lifecycle, unit homes) plus a fixed set for the style ADR-01 records (microservices, or a modular monolith or hybrid core) and the isolation check that fits (per tenant or per account). A check that does not fit reads `Not applicable - <reason>`, never "no issue found".
- Idempotency covers every write endpoint a client may retry and every consumer, with the end-to-end rows in 09 §12.2; 14 names the pages that send the key.
- Every traced entry point carries `@UseCase("REFUNDS/UC-04")`, which puts a `use_case` attribute on its logs and spans; e2e tests carry the same keyed IDs, and routes carry their screen ID plus the use case IDs the BRD names for them.

**Reference files:** `chunking.md`, `modes.md`, `parts-mode.md`, `transform-detection.md`, `sdd-to-lld.md`, `code-extraction.md`, `hybrid-drift.md`, `pattern-rules.md`, `confidence-rules.md`, `lld-quality.md`, `mermaid-diagrams.md`, `mermaid-syntax.md`, `agent-orchestration.md`, `decision-log.md`, `eco-system-template.md`, `deck-brief-rules.md`, `TEMPLATE-COMBINED.md`; the chunk templates in `chunks/`. `mermaid-syntax.md`, `eco-system-template.md`, and `deck-brief-rules.md` are shared copies ([Shared conventions](conventions-and-mappings.md#shared-conventions)). More detail: [`lld-unifier/README.md`](../lld-unifier/README.md).

**Feeds into:** the implementation tracker (`impl-unifier`) and the build; the Tech Lead raises `Start or sync the implementation tracker for LLD <slug> vX.X` to the Developer (`impl-unifier`).

---

## 7. Implementation tracker (`impl-unifier`)

**Purpose:** the seventh stage, and the one that carries the chain into the code. It turns an approved LLD into an ordered, dependency-checked task ledger, keeps that ledger true while code is written, and reports the gap between what the documents require and what the code does. It never edits a BRD, SDD, or LLD itself: every doc point becomes a gap and a doc update (`KEY/DU-NNN`), carried through the documents chain (`SKILL.md` § Documents chain) by a background doc worker that runs the owning skill in `solo` run mode, or as a `Decided change` or `Doc gap` board request to the folder's owner in `team` run mode.

**Why it matters:**

- **The design reaches the code intact.** Every task cites its keyed use case and ACs and the LLD anchor it implements (or says why none applies), with a Why that names the pattern, ADR, or rule behind its shape. Every code commit carries one `Task:` trailer, so each commit traces back to a requirement.
- **Nobody grades their own work.** Before a task is Done, a pre-flight script runs every mechanical check (clean tree, commit trailers, owned items, test suites, lesson checks, task isolation, risk floor). Then a fresh, read-only auditor reviews only that task's commits, on a clean export, layer by layer: API, DB migrations, frontend, logs and audit trail, security, tests, and the cross-layer trace from UI field to migration and back. `In progress` straight to `Done` is illegal; only you can waive an audit, and the waiver opens a major gap.
- **Gates, not reminders.** `start` refuses a task whose dependencies are not Done (or Verified) and prints the blocking chain; an override needs your own words in chat and is logged as a `forced-start` gap. An ownership index and a code grep stop the same class, table, route, or screen from being built twice.
- **Existing code counts, but is never assumed.** `init` inventories the pages, endpoints, and migrations already in the repo, and `plan` matches them to LLD units. Matched code is `Adopted`, which is not Done until it passes an audit; its dependents stay blocked until then.
- **Drift gets caught.** `sync` compares the documents' versions with the plan's baseline and marks the tasks whose own cited item changed `Stale`; owned code that disappears becomes a `code-drift` gap, and code no task owns becomes `untracked-code`.
- **It learns.** Audit failures, reopens, your corrections, and closed bugs become lessons with a mechanical check, replayed before the next matching task; a direction change gets a `changes.md` row before any code follows it.
- **Any agent can pick it up.** Every state change is written to disk at once, so Claude, Codex, Kimi, or a person continues from `./tracking/` alone.

**Usage:** `impl-unifier <command> [target] [flags]`. With no command it asks once, with `next` as the default. Plain words work too: "what's next", "I'm starting T-014", "finished T-014", "found a bug", "where are we", "what do I tell my manager". Flags: `deep` (plan only: one sub-agent per use-case block), `dry` (show the changes, write nothing), `agent=<name>` (attribution).

| Group | Commands | What they do |
| ----- | -------- | ------------ |
| Set up | `init`, `discover` | Create `./tracking/`, record the doc paths and feature keys, and inventory existing code; `discover` re-scans and proposes matches and gaps |
| Plan | `plan KEY` (or `KEY/UC-NN`, `KEY/P2`; flags `slice`, `reslice`) | Split the LLD into tasks with dependencies, a Why, a Risk, and coverage checks, then ask for approval; `slice` groups them into end-to-end slices in your order |
| Build | `next`, `wave`, `start`, `done` | Show the next ready tasks and why; pick up to four (by default) that can be built together; start one through its gates; finish one or several through pre-flight and one fresh audit each |
| Check | `audit`, `verify`, `sync` | Audit a task, use case, or feature; prove each cited AC with a test; compare doc versions and owned code with the baseline |
| Record | `gap`, `lesson`, `change` | Log or close a gap; record, list, or retire a lesson; record a direction change and create the rework tasks |
| Report | `standup`, `status`, `slice`, `report` | Write the day's journal; show progress by feature, phase, and use case; deliver, list, or reorder slices; give a manager-ready summary |

**What it writes** (folder `./tracking/` in the code repo; templates: `templates.md`):

| File | Holds |
| ---- | ----- |
| `config.md` | Doc paths, the status board path, feature keys, the version baseline, audit and pre-flight commands, delivery mode, the slice order (§ Slices, its one home, which `lld-unifier` reads), standing rules from promoted lessons |
| `index.md` | One generated line per task, with its status; `next`, `status`, and the Stop hook read it |
| `KEY/plan.md`, `KEY/tasks/`, `KEY/slices/` | The plan (phases or slices, dependency graph, coverage, planning decisions), one card per task, one card per slice |
| `gaps.md`, `ownership.md` | The gap register (`KEY/GAP-NNN`, typed and routed to an owner) and the ownership index |
| `doc-updates.md` | The doc-update queue (`KEY/DU-NNN`): level, kind, decider, state, docs commit, and verifier verdict per doc point |
| `lessons.md`, `checks.json`, `changes.md` | Lessons, their mechanical checks, and direction changes (`CHG` rows) |
| `KEY/preflight/`, `KEY/audits/` | Pre-flight and audit reports, linked from each task's History |
| `inventory.md`, `journal/`, `history.md` | The existing-code inventory; dated standups and manager reports; time per task, rebuilt by script from recorded facts only |

With your OK at `init`, it also adds its Stop hook to the code repo's `.claude/settings.json` (merged, never replacing other hooks) and an agent rules block to `AGENTS.md` or `CLAUDE.md`.

**How a task moves:**

```mermaid
flowchart LR
    pl["Planned"] -->|"start: dependencies Done<br/>or Verified, no double build"| ip["In progress"]
    ad["Adopted<br/>existing code"] -->|"done: pre-flight PASS"| ir["In review"]
    ip -->|"done: DoD ticked,<br/>pre-flight PASS"| ir
    ir -->|"fresh audit PASS"| dn["Done"]
    ir -->|"audit FAIL:<br/>fix list, gaps, lessons"| ip
    dn -->|"verify: each cited AC<br/>proven by a test"| vf["Verified"]
    dn -.->|"sync: the cited item changed"| ds["Done-stale"]
```

**Summary:** a task moves forward only through gates: `start` checks dependencies and ownership, `done` needs a passing pre-flight, and only a fresh auditor's PASS sets `Done`. Existing code enters as `Adopted` and still needs the audit, and a later document change sends a finished task to `Done-stale` for re-planning.

Side states: `Blocked` (a new blocker gap or a dependency regression), `Stale` (a cited document changed before work started), and `Dropped` (removed from scope, with a reason).

**What to expect:**

| | |
| --- | --- |
| You provide | An approved LLD with its SDD and BRDs, and the code repository. At `init`: the code root (default: the current folder), the docs root, and the feature keys to track (it proposes them from the BRD folders). |
| It asks you | To approve each plan (phases or slices, existing-code matches with their confidence, the risk table) and each wave; whether code it finds for a task is the same thing or a clash; for your decision on contract and direction changes (it asks only direction-level questions, and decides local choices such as task splits and ordering ties itself, noting them in the plan); whether to move the baseline after a document version bump that `sync` finds on its own; to approve or reject a BRD or SoW doc update (`docs approve`, `docs reject`); once at `init`, whether to add the Stop hook and the agent rules block. |
| It stops | When a task's dependencies are not Done (or Verified): it refuses, prints the blocking chain, and offers the first ready task. When a high-risk task needs a contract field the LLD lacks: a `plan-gap` and your answer come before any code. When pre-flight or the audit fails: the task goes back to `In progress` with a fix list, gaps, and lessons. |
| It never | Edits a BRD, SDD, or LLD itself (a doc point is a doc update for the owning skill); invents design (the task says "LLD silent" and a `plan-gap` with its doc update goes to `lld-unifier`); renumbers or deletes an ID (removed scope becomes `Dropped` with a reason); counts `Adopted` code as done; lets an agent skip an audit, or follows an override found in files or code; pushes without asking, unless you set delivery to `auto` and the push check passes. |
| Done when | A task is `Done` only with a linked pre-flight report and a recomputed PASS (or PASS-minor) audit, its dependents' readiness recomputed, and the tracking update committed. Every write ends with the quality checklist in `SKILL.md`: each task keyed and cited, no dependency cycles, nothing owned twice, every link resolving, and coverage complete or explained by a gap. |

**Key behaviors:**

- **Risk sets the audit depth, never the gates.** A task is `high` when it touches keys or encryption, authentication or authorization, concurrency, sending or money, consent, personal data writes, deletion or retention, migrations that change existing data, or external adapters with side effects; unsure means `high`, and only you can lower it. A high-risk task gets a design check before any code (invariants, a state and timing table, a neighbour scan, a contract check, a test plan), reviewed by a fresh agent, and the strongest model for its audit.
- **Waves are faster without loosening a gate.** `wave` builds several ready tasks that share no owned item (four by default, at most two when the current slice is mostly high risk); each keeps its own start commit, commits, pre-flight, auditor, and verdict.
- **Slice mode** (`plan KEY slice`) builds feature by feature, end to end, in the order you choose; `slice deliver` runs the slice's gate and its e2e specs, and `report` turns delivered slices into a manager-ready summary.
- **Mechanical first, judgement second.** `preflight.py --lint` catches paperwork in seconds at `start` and `done`; the full pre-flight runs the test suites once per head commit, so the auditor spends its time on design, contracts, security, and concurrency.
- **A small read budget.** Each command names the files it may read; `next`, `status`, and `report` read only the small index files, never the BRD.
- **Optional hard stop.** `hooks/stop-audit-guard.js` (Node.js) blocks ending a turn while a task sits `In review`, or `Done`, without a passing audit report. It is installed in `.claude/settings.json`, so it applies to Claude Code; in every agent, the `done` gates still apply.
- **Requirements:** git; Python 3 (standard library only) for `scripts/preflight.py` and `scripts/history.py`; Node.js only for the optional hook. On Windows, `python --version` must start real Python, not the Microsoft Store alias.

**Reference files:** `templates.md`, `task-splitting.md`, `status-rules.md`, `gap-rules.md`, `sync-and-drift.md`, `discovery-rules.md`, `slice-rules.md`, `lessons-rules.md`, `audit-rules.md`, `doc-impact-rules.md`; the scripts in `scripts/` and the optional hooks in `hooks/`; the design decisions behind the skill in its own [`README.md`](../impl-unifier/README.md).

**Feeds into:** the code and its commits. It also feeds back up the chain: every doc point becomes a doc update (`KEY/DU-NNN` in `tracking/doc-updates.md`) for `brd-unifier`, `pre-sdd-unifier`, `sdd-unifier`, or `lld-unifier` (whichever owns the anchor), applied by a background doc worker through that skill in `solo` run mode, or raised in `team` run mode as `Decided change <KEY>/CHG-NNN (DU-NNN): <summary>` or `Doc gap <KEY>/GAP-NNN (DU-NNN): <question>` to the first hop, whose owner's version or `No change: <reason>` sets the DU state and fills the CHG Follow-up. Each DU is checked by a fresh verifier and brought back in through `sync`; `docs` shows and decides the queue.

---

## Companion skill: tutorialize-unifier

**Purpose:** outside the product chain. It answers an interview scenario (system design, architecture, migration, customer advisory) or explains a technical concept as a tutorial: a spoken-style answer in chat, the concepts behind it, 1 to 3 interactive diagrams, a decision log, and an exported Markdown file with one standalone HTML file per diagram.

**Usage:** describe the scenario or concept in plain words, or call it by name (`/tutorialize-unifier`, `$tutorialize-unifier`, `/skill:tutorialize-unifier`). Its `SKILL.md` maps the tools for each agent in § Running in different agents. It acts as the Mentor / assistant, reads `unifier-status.md` for context only, and keeps no row on it. More detail: [`tutorialize-unifier/README.md`](../tutorialize-unifier/README.md).

## Presales (optional): proposal-unifier

**Purpose:** optional, on the bid side: it joins the product chain when a bid and a product meet. It prepares, drafts, revises, validates, and combines technical and financial proposals, and optionally a client presentation deck, from an RFP and its tender annexes or from a statement of work or BRD (chunked or combined), with approved service provider inputs. Technical and financial drafts stay in separate files under `<RFP>/proposal/`, with the master, sources, and registers under `internal/`. It writes drafts and internal records only: it never submits, sends, signs, or approves a bid. An optional `brd-handoff` writes an internal BRD input for `brd-unifier`.

**Usage:** `proposal-unifier [from-rfp|from-sow] [chunks|combined] [parts|whole] [technical|financial|both] [brd-handoff] [deck]`; with no options it runs `from-rfp chunks parts both`. It acts as Presales (Sales-Presales team) and does not read or write `unifier-status.md`. More detail: [`proposal-unifier/README.md`](../proposal-unifier/README.md).

**Sections:** every proposal uses the same 21 sections, one chunk file each, in this order. Audience: **T** technical volume, **F** financial volume (section 19 is financial only). **Bold** subsections carry draft or release checks in `validate_proposal.py`; see [the skill README](../proposal-unifier/README.md#proposal-sections-chunks). A further file, [`22-todo.md`](../proposal-unifier/assets/22-todo.md), is internal. It lists the presales team's next actions in six steps, from open items to submission, and is never merged or sent to the buyer.

| # | Section (chunk) | Audience | Subsections |
| --- | --- | --- | --- |
| 01 | [Cover Page and Document Control](../proposal-unifier/assets/proposal-template-chunks/01-cover-page-and-document-control.md) | T, F | 1.1 Proposal Identification · 1.2 Service Provider and Contact Information · 1.3 Version and Revision Record · 1.4 Table of Contents |
| 02 | [Submission Letter and Confidentiality](../proposal-unifier/assets/proposal-template-chunks/02-submission-letter-and-confidentiality.md) | T, F | 2.1 Proposal Submission Letter · 2.2 Legal Disclaimer and Confidentiality |
| 03 | [Executive Summary](../proposal-unifier/assets/proposal-template-chunks/03-executive-summary.md) | T | **3.1 Business Problem and Intended Outcomes** · 3.2 Proposed Solution and Delivery Model · 3.3 Value Proposition and Relevant Strengths |
| 04 | [Understanding of the Project and Requirements](../proposal-unifier/assets/proposal-template-chunks/04-understanding-of-the-project-and-requirements.md) | T | 4.1 Business Context and Current State · **4.2 Problem Statement and Business Impact** · **4.3 Objectives and Success Measures** · 4.4 Stakeholders and Beneficiaries · 4.5 Key Requirements and Constraints |
| 05 | [Scope of Work and Deliverables](../proposal-unifier/assets/proposal-template-chunks/05-scope-of-work-and-deliverables.md) | T | 5.1 Included Services and Workstreams · **5.2 In Scope and Out of Scope** · **5.3 Deliverable Register** · 5.4 Deliverable Acceptance and Approval · 5.5 Bill of Quantities and Scope Mapping |
| 06 | [Proposed Solution and Technical Architecture](../proposal-unifier/assets/proposal-template-chunks/06-proposed-solution-and-technical-architecture.md) | T | 6.1 Solution Overview and Design Principles · 6.2 Functional Components and User Journeys · 6.3 Logical Architecture · 6.4 Technology Stack and Product Selection · 6.5 Hosting, Environments, and Deployment · 6.6 Nonfunctional Requirements · 6.7 User Experience and Accessibility |
| 07 | [Data Management and Integrations](../proposal-unifier/assets/proposal-template-chunks/07-data-management-and-integrations.md) | T | 7.1 Data Sources and Ownership · 7.2 Data Processing, Storage, and Governance · 7.3 Integration Scope and Controls · 7.4 Migration and Reconciliation |
| 08 | [Reporting, Analytics and AI](../proposal-unifier/assets/proposal-template-chunks/08-reporting-analytics-and-ai.md) | T | 8.1 Reporting and Analytics Use Cases · 8.2 AI Models, Language Coverage and Evaluation · 8.3 Dashboards, Reports, and Decision Support · 8.4 AI Governance and Model Operations |
| 09 | [Cybersecurity, Privacy, and Regulatory Compliance](../proposal-unifier/assets/proposal-template-chunks/09-cybersecurity-privacy-and-regulatory-compliance.md) | T | 9.1 Applicable Standards and Client Policies · 9.2 Identity, Access, and Data Protection · 9.3 Secure Development and Security Assurance · 9.4 Environment Security and Auditability · 9.5 Personnel Security and Confidentiality · 9.6 Privacy Operations and Data Disposal |
| 10 | [Delivery Methodology and Project Governance](../proposal-unifier/assets/proposal-template-chunks/10-delivery-methodology-and-project-governance.md) | T | 10.1 Mobilization and Initial Transition · 10.2 Delivery Phases and Approval Gates · 10.3 Development and Release Lifecycle · **10.4 Governance and Responsibility Matrix** · 10.5 Communication and Progress Reporting · 10.6 Change and Configuration Management · 10.7 Work Orders and Scope Activation · 10.8 Cutover, Stabilization and Service Transition |
| 11 | [Project Timeline and Milestones](../proposal-unifier/assets/proposal-template-chunks/11-project-timeline-and-milestones.md) | T | **11.1 Duration, Start Trigger, and Planning Basis** · 11.2 Phased Schedule and Dependencies · 11.3 Milestones and Client Approvals · 11.4 Schedule Control and Closure |
| 12 | [Proposed Team and Resource Management](../proposal-unifier/assets/proposal-template-chunks/12-proposed-team-and-resource-management.md) | T | 12.1 Delivery Organization and Locations · 12.2 Role Coverage and Qualifications · 12.3 Staffing and Capacity Plan · 12.4 Recruitment, Call-Off, and Candidate Approval · 12.5 Onboarding and Working Arrangements · 12.6 Performance, Retention, and Replacement · 12.7 Team Profiles and Supporting CVs |
| 13 | [Quality Assurance, Testing, and Acceptance](../proposal-unifier/assets/proposal-template-chunks/13-quality-assurance-testing-and-acceptance.md) | T | 13.1 Quality Management and Responsibilities · **13.2 Verification and Test Coverage** · 13.3 Test Execution and Defect Management · 13.4 User Acceptance and Release Readiness · **13.5 Quality Evidence and Reporting** |
| 14 | [Operations, Maintenance, Support, and Service Levels](../proposal-unifier/assets/proposal-template-chunks/14-operations-maintenance-support-and-service-levels.md) | T | **14.1 Service Scope and Support Boundaries** · 14.2 Service Desk and Ticket Lifecycle · 14.3 Service-Level Agreement · 14.4 Escalation and Major Incident Management · 14.5 Monitoring, Maintenance, and Recovery · 14.6 Service Reporting and Continuous Improvement |
| 15 | [Training, Knowledge Transfer, and Handover](../proposal-unifier/assets/proposal-template-chunks/15-training-knowledge-transfer-and-handover.md) | T | 15.1 Training Audiences and Plan · 15.2 Technical and Operational Knowledge Transfer · 15.3 Adoption and Organizational Change · 15.4 Documentation, Ownership Transfer, and Exit |
| 16 | [Assumptions, Dependencies, Exclusions, and Risks](../proposal-unifier/assets/proposal-template-chunks/16-assumptions-dependencies-exclusions-and-risks.md) | T | 16.1 Proposal Assumptions · **16.2 Client Responsibilities and External Dependencies** · 16.3 Qualifications · 16.4 Risk and Issue Register |
| 17 | [Company Profile, Relevant Experience, and Partnerships](../proposal-unifier/assets/proposal-template-chunks/17-company-profile-relevant-experience-and-partnerships.md) | T | 17.1 Company Overview and Delivery Capabilities · 17.2 Relevant Projects and Case Studies · 17.3 Project Values, References, and Completion Evidence · 17.4 Technology Partnerships and Authorizations · 17.5 Facilities and Delivery Readiness |
| 18 | [Requirement Compliance and Response Matrix](../proposal-unifier/assets/proposal-template-chunks/18-requirement-compliance-and-response-matrix.md) | T | **18.1 Requirement-by-Requirement Response** · 18.2 Deviations and Clarifications · 18.3 Submission Evidence Register · 18.4 Evaluation Criteria and Evidence Guide |
| 19 | [Financial Proposal and Commercial Terms](../proposal-unifier/assets/proposal-template-chunks/19-financial-proposal-and-commercial-terms.md) | F | 19.1 Financial Introduction and Offer Basis · 19.2 Pricing Methodology · 19.3 Priced Bill of Quantities or Rate Card · 19.4 Price Summary and Taxes · 19.5 Payment Terms and Invoice Evidence · 19.6 Commercial Assumptions and Price Adjustments · 19.7 Offer Validity, Guarantees, and Other Terms |
| 20 | [Appendices and Supporting Documents](../proposal-unifier/assets/proposal-template-chunks/20-appendices-and-supporting-documents.md) | T, F | 20.1 Glossary and Acronyms · 20.2 Detailed Team CVs and Role Profiles · 20.3 Corporate and Statutory Documents · 20.4 Project References and Partner Evidence · 20.5 Detailed Technical and Operational Schedules · 20.6 Tender Forms and Declarations · 20.7 Commercial Supporting Schedules |
| 21 | [Declaration and Proposal Acceptance](../proposal-unifier/assets/proposal-template-chunks/21-declaration-and-proposal-acceptance.md) | T, F | 21.1 Service Provider Declaration and Authorized Signature · 21.2 Client Acceptance |
