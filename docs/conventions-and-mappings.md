# Conventions and mappings

Part of the [suite README](../README.md): the rules the skills share, who owns each fact, how each document maps into the next, and how a change travels.

## Shared conventions

The six document skills (stages 1-6) share a house style, with these output and handoff rules. The tracker reads their output and keeps its own rules ([section 7](stages.md#7-implementation-tracker-impl-unifier)); the keyed IDs below are what its tasks cite.

- **Markdown by default.** BRD, SDD, and LLD write other formats only on explicit request. The pre-BRD produces Markdown and, on demand after approval, an `.xlsx` export. The Pre-SDD produces Markdown plus its Studio project file (`studio/project-state.json`) and the files its engine computes from it.
- **Chunks or combined.** Every authoring skill takes `chunks` (the default: one file per section group) or `combined` (one file). The BRD, SDD, and LLD also take `parts` (with checkpoints; the default in chunks mode: three parts, with a stop for your review after parts 1 and 2; for the LLD, a first build only; a light run passes the checkpoints) or `whole` (one run); the Pre-SDD takes `full` (the default, through G3) or `quick` (the discovery only). All five authoring skills convert between layouts in both directions (merge and re-chunk): pre-BRD uses `modes.md`; BRD, Pre-SDD, SDD, and LLD use `chunking.md`. A combined BRD still keeps 14 and 17 as separate files, a combined SDD or LLD keeps its deck brief (SDD 20, LLD 19) as a separate file, and the BRD, Pre-SDD, SDD, and LLD decision logs stay separate.
- **Stable file names.** `NN-kebab-name.md`, with a letter suffix where a chunk repeats (`06a`, `06b` per persona in the BRD; `13a`, `13b` per service in the SDD; `03a` to `03h`, one per register group, in the Pre-SDD); a letter also marks a section added later without renumbering (SDD `05a`, LLD `03a`). The LLD puts one file per service in `04-implementation/`. Numbers never shift, so links stay valid.
- **Self-describing chunks.** BRD, Pre-SDD, SDD, and LLD chunks open with a `CHUNK: NN` comment block and close with a `<!-- MASTER: ... | PREV: ... | NEXT: ... -->` footer. Each folder has a master index: `[project-slug]-brd-master.md`, `[slug]-pre-sdd-master.md`, `[project-slug]-sdd-master.md`, `[project-slug]-lld-master.md`, and `00-pre-brd-master.md`. The pre-BRD instead uses a `PRE-BRD CHUNK:` comment block with `TITLE:`, `TIER:`, `PROJECT:`, and `PART OF:`, and no navigation footer. The BRD, SDD, and LLD masters record part progress so interrupted runs can resume (the LLD's Part table exists only in a `parts` build), and the Pre-SDD master records its progress by stage and group; the pre-BRD master is an index.
- **What vs how.** The BRD is business language only (the WHAT). The Pre-SDD settles the numbers and the shape the design must meet (capacity, latency, availability, RTO and RPO, the DR strategy, the hosting target), and never names a product, a version, or the architecture style. The SDD owns every other technical decision (the HOW). The LLD owns implementation detail and its Specs synthesis (Mission, Tech Stack, Roadmap, Project Type), which `impl-unifier` reads for its plan (written in constitution voice, so it also serves as a SpecKit `/constitution` input).
- **One fact, one home.** A downstream document cites upstream content by link and ID and adds only its delta; restating it is a review defect (Type `Duplication`), except in an LLD derived view that names its SDD source on every row (the runtime stack, the libraries and conventions, tables, API contract blocks, port behaviour, resilience instances, configuration defaults, alerts, and SLOs). Inside the SDD, the registries (10 events, 11 APIs, 12 roles) are the single home of contract names; the service chunks and the LLD match them character for character. The SDD cites a locked Pre-SDD value as `PSDD/<ID>` and never recomputes it; the LLD reads Pre-SDD content only through the SDD section that carries it.
- **IDs are stable and owned.** IDs are never renumbered once seen. Use case, test case, and mockup IDs belong to the BRD; the register rows (`BUS-01` to `ECO-06`, `HDR-NN`, `OVL-NN`), entries (`REL-03.2`), `CALC-NN`, `OPT-NN`, `COND-NN`, `EXC-NN`, and `QD-NN` belong to the Pre-SDD; service names, `API-NN`, `INT-NN`, and event names belong to the SDD. Every BRD ID cited downstream carries its BRD's short key, even when there is one BRD: `REFUNDS/UC-04`. Every Pre-SDD ID cited downstream carries the key `PSDD`: `PSDD/REL-03.2`. The tracker keys its own IDs the same way (`REFUNDS/T-014`, `REFUNDS/GAP-007`, `REFUNDS/S-01`) and never renumbers or deletes them.
- **Gaps are flagged, never invented.** `[NEEDS CLARIFICATION: ...]` in the pre-BRD, BRD, Pre-SDD, and SDD; an `Open` register entry in the Pre-SDD, which every calculation reads as TBD, never zero; `[TBD - EXTERNAL: ...]` for provider-owned API fields in the SDD; `> Confirm:` and `> TODO:` confidence flags in the LLD.
- **Cleared-context review.** Every full generation includes an independent reviewer subagent that writes an Open Items chunk (pre-BRD 24, BRD 13, Pre-SDD 13, SDD 18, LLD 18). Each item has options, a recommendation, and the reason it wins. The BRD, Pre-SDD, SDD, and LLD then walk you through every item (accept, choose another option, defer, or reject) and apply only what you accept; the pre-BRD leaves the items for you and your team to decide. A Pre-SDD request allows at most three review passes (the baseline review and up to two scoped application passes), and a later Pre-SDD update that changes content gets a delta review of the changed chunks. For BRD, SDD, and LLD, the full review runs once, on the first build; a BRD also gets it on its first substantive migration into the current template when earlier review evidence does not cover the risks, or when it has no chunk 13. BRD consistency checks stop after three runs in one request, SDD reviews after three review passes, and LLD reviews after two (the full or delta review, then one check of the answers applied in that request). A BRD gets a new full review only when you ask. What the last run finds is not applied in that request: it stays open. In the BRD, SDD, and LLD, a decision the owner gives on it is recorded as `Decided - pending application` and applied by the next request. A later SDD update that changes chunks 01-17, or an LLD update that changes content, gets a delta review of the changed chunks (an SDD update that only applies decisions left pending by an earlier request gets an application check of them instead); in a BRD update, the rerun consistency check is that review. Every write of SDD chunk 19 also gets a cleared-context faithfulness check against chunks 02-13x. An open item that a later upstream change or business review settles is closed in that update.
- **Answer policy and stand-ins.** Every document skill accepts an answer policy you set for a run (for example "accept the recommended option"). It takes recommended options only: it never defers, rejects (one exception: a recommended rejection that changes no document, in the review panel, or a Recommended Answer that reads `No change: <evidence>`, in the BRD, SDD, and LLD), picks another option, or supplies a fact only a person or provider can give (a target the business sets, such as a time limit, is a choice, not a fact), and it never takes a decision your standing instructions for the project reserve (for example adopting a new dependency; proposing one, as a `Proposed` decision with its alternative, is not reserved), or a business rule a source document rules out. Each decision it takes is labelled `Policy: <policy> (set by <name>, <date>)`, and the handoff (the review panel: its close-out summary) lists each choice it took that adds behaviour no source states, for the owner's review. A policy may name stand-ins (Product Owner, Mockup, SME, Approver) whose labelled confirmations count where a person's would; a stand-in never approves its own work, and the Approver stand-in signs only a latest version whose gate is met. With no policy, every rule stays as written. In the Pre-SDD the engine enforces the limits: a policy never supplies a fact only a person gives (forecasts, costs, weights, owner names, due dates), never takes a stage 4 decision or scores an option, never ticks the G3 checklist or grants an exception, and its Approver stand-in signs the G3 roles only when the engine's G3 result names no other problem. Each skill states the rule once: the pre-BRD, the Pre-SDD, and the review panel in § Answer policy, the BRD and SDD in step 8, the LLD in step 7a.
- **Light runs.** Every document skill takes `light` for a lighter run that keeps templates, IDs, and hand-off contracts whole. Without `light`, the run is full and nothing below applies, except the last item, "A later full run restores the full rules", and only on a document a light run built: a full run works exactly as described in these pages. A light run keeps each skill's own cuts (its § Light run) and adds one common rule:
  - **No stops for review.** It passes the part checkpoints and every review stop of the skill, and runs straight through.
  - **Questions answer themselves,** in this order: a fact in the sources or project files, then an answer you already gave, then the question's recommended option or default. This covers mode and direction questions, open items, clarification markers, and review points, but not the SDD's business review question, which you always answer. Each answer is recorded as `Light run: <source|earlier answer|recommended option> (<date>)`.
  - **Facts only you can give stay open.** A business figure, a provider limit, a legal basis, or a brand colour is never invented: it stays a `[NEEDS CLARIFICATION]` marker or an `Open` item, listed in the hand-off.
  - **No lengthy steps.** No grill-me, no one-at-a-time walkthrough, no Figma, no Miro. The BRD to-do builds an HTML prototype (`prototype/`, not approved) instead of Figma mockups, skips the grill-me and the gated diagrams, and writes chunks 15 and 16 once G1 and G2 hold. The Pre-SDD reads `Light - unsigned` instead of G3 and feeds only a light SDD. The SDD writes chunk 19 without the e2e gate, marked `Light run - e2e gate not checked`. The LLD takes the recommended direction and stack.
  - **A later full run restores the full rules.** What light skipped reopens (BRD to-do steps 3-5, real G3 sign-off before a full SDD, the SDD e2e gate), and the answers light took are listed once for your review.
- **Decision history lives in `decision-log.md`** (BRD, Pre-SDD, SDD, and LLD), a companion file that is never merged. The BRD's and SDD's include the Clarification, Marker, and Business review registers; the Pre-SDD's holds the Proposal record, those three registers, the walkthrough and delegation history, and the Sign-off record; the LLD's holds the stack approval record, the clarification register, and the delegation history. Content chunks state only the settled rule.
- **One update, one version** (BRD, Pre-SDD, SDD, LLD; the Pre-SDD's own rule is in its `SKILL.md` § Output conventions, and its sign-offs, gate lines, and board rows bump nothing). An update is one request, up to its handoff; the first build is one update, at 1.0 (an SDD whose first build spans several requests may bump once per request that changes content; only the first of those rows reads `Chunks: none (initial build)`). Only a content change bumps the version: the update's first one moves it one minor step (1.0 to 1.1; a major step only when you ask) and opens one Changes Log row, which every later change in the update joins. Each row ends with `Chunks:`: the first build's row reads `Chunks: none (initial build)`; a later row names the chunks whose content changed in meaning (LLD service files by name; a combined document names its changed sections), not routine cover, navigation index, or footer updates. An update row is dated by the request's first content change; the first build's row by the build's completion. A BRD bumps only for changes to product content in 00-13; delivery tracking, refreshes, a merge or re-chunk, and rewording that changes no fact do not bump it. Writing, refreshing, or marking an SDD or LLD deck brief (SDD 20, LLD 19) bumps no version and adds no Changes Log row. A BRD that already has versions moves into the current template as one update, one minor step above its last version. The master and chunk 00 carry the current version; every other chunk keeps the version its content last changed in, and a gated chunk (BRD 15-17, SDD 19) the version it was written at; SDD 19 keeps it when a later write changes none of its content. Status lines, Stale marks, links, footers, the SDD gate lines and E3 marker inventory, an SDD review's coverage rows when nothing else changed, and the Child LLDs rows bump nothing; so do Figma link-only edits, diagram splits that keep every rule, actor, and path, adding a missing BRD key to a citation, setting an upstream version in an LLD link label to the one 16 §19.1 records, the SDD's `**Review passes:**` line, and a BRD or SDD sign-off.
- **BRD, Pre-SDD, SDD, and LLD diagrams are inline Mermaid,** each with a 1-2 sentence summary so the document reads without a renderer. The Pre-SDD's diagrams come from its engine (`compute`) and are pasted unchanged into chunk 05. Miro boards are created only on explicit request, and the board link is additive (`> Miro: <url>` under the Mermaid block), never a replacement.
- **Shared rule files.** `deck-brief-rules.md`, `eco-system-template.md`, `mermaid-syntax.md`, `pre-brd-and-brd-mapping.md`, `proposal-and-brd-mapping.md`, `proposal-and-sdd-mapping.md`, and `traceability-map-template.md` are shared byte for byte: edit the HOME copy named on line 1 and copy it to every carrier in the same change; `_fixtures/checkers/check_shared.py` compares the copies.
- **No em dash characters** in the authoring skills' generated documents. Use commas, colons, parentheses, or a short hyphen with spaces instead.
- **Tech defaults (SDD and LLD only).** Java 21, Spring Boot 3.5+, PostgreSQL 17+, UUIDv7 keys, Kafka on premises (SNS and SQS on AWS), Keycloak, Angular 17+ standalone with Tailwind and PrimeNG, UTC for all timestamps. The SDD proposes them and you confirm them; BRD Technical Inputs override them; a locked Pre-SDD item constrains them (a product that breaks one becomes an open item owned by the E2E Architect); the LLD follows the SDD's §6 over them, and a stack row it changes is an approved override that goes up to SDD §6 through `sdd-unifier`. The Pre-SDD names no product.
- **Roles: one employee per skill.** Each chain skill acts as one employee, in one of four teams, and says so in its `SKILL.md` ("You act as the ..."); `proposal-unifier` is the Presales employee and keeps no board row. Employees work together only through files: their documents, the status board, and the handoff requests on it. Two employees are optional: Business development (`pre-brd-unifier`) and the Business owner (`business-reviewer-unifier`). When a project skips one, its board row stays `Not started`.

  | Employee | Team | Skill |
  | -------- | ---- | ----- |
  | Presales | Sales-Presales | `proposal-unifier` |
  | Business development | Product Management & Business Development | `pre-brd-unifier` |
  | Product manager | Product Management & Business Development | `brd-unifier` |
  | Business owner | CoE (Center of Excellence) | `business-reviewer-unifier` |
  | E2E Architect | Software Development & Delivery | `pre-sdd-unifier` |
  | Software Architect | Software Development & Delivery | `sdd-unifier` |
  | Tech Lead | Software Development & Delivery | `lld-unifier` |
  | Developer / software engineer | Software Development & Delivery | `impl-unifier` |
  | Mentor / assistant | Software Development & Delivery | `tutorialize-unifier` |

- **The status board.** `unifier-status.md` in the project root (the folder that holds `./pre-brd-*`, `./brd-*`, `./pre-sdd-*`, `./sdd-*`, `./lld-*`) is the one shared file for handoffs. The first chain skill that runs creates it, and nobody deletes it. It holds a `Run mode:` line, an Employees table (one row per chain employee: folder, state, version, next step, and what it waits on), and a Handoff requests table (`HR-NNN`, from, to, request, why, state, link, with UTC times). Each skill writes only its own row and the requests it raises; the receiver alone sets a request `Accepted`, `Done`, or `Declined`. One request stands per blocker: a raiser reuses its own pending request instead of raising a second one. In `solo` mode a hop offers to start the next skill in the same session ("now" or "later"); in `team` mode it raises the request and stops. Only the user changes the run mode. The rules are one `## Status board` section, word for word the same in every chain skill's `SKILL.md`; `impl-unifier` writes its row from the code repo through the docs root it records, and `tutorialize-unifier` only reads the board.
- **The traceability map.** `traceability-map.md` in the project root, beside the status board, shows the whole chain on one page: one row per use case with its personas, screens, SDD owner and flows, APIs, events, LLD blocks, backend and frontend code, UAT/BAT cases, and automated tests; a cross-cutting table for the NFRs and the UI/UX standards; and a Findings (GAP) table of the endpoints where the SDD and the code disagree. It is a derived index, never a home: every cell comes from one named source by a fixed rule, never free text, so two runs over the same sources give the same file, and a fact is changed in its source document, never in the map. Several values in a cell are separated by `<br>` in a fixed order, links into the project are relative, use case and NFR IDs carry the BRD key, and a cell reads `NA` (does not apply), `TBD` (should exist, not written yet), or `GAP` (the sources disagree or a link is missing: a finding to fix upstream). Each column has one owner, which rewrites it, the Snapshot (UTC), and its own entry of the Sources line before its handoff:

  | Owner | Columns |
  | ----- | ------- |
  | `brd-unifier` (step 8d) | The rows; UC, Persona, Screens, and TC (UAT/BAT); the cross-cutting Requirement, Screens, and TC cells; the Design file line |
  | `sdd-unifier` (step 8d) | SDD, APIs, and Events; the cross-cutting SDD cell |
  | `lld-unifier` (step 7d) | LLD |
  | `impl-unifier` (§ The tracker's traceability columns, at the end of `done`, `wave`, `discover`, `sync`, and `verify`) | Code (backend), Code (frontend), and Tests (automated); the cross-cutting Code (frontend) and Tests cells; the Findings (GAP) table |

  `pre-brd-unifier` (step 6a), `pre-sdd-unifier` (step 13a), and `business-reviewer-unifier` (step 6a) own no column and write nothing in the map: they read it before their handoff. A skill that finds a missing or wrong cell it does not own never edits it: it raises a handoff request to the owner on the status board, `Traceability: <column> of <KEY>/UC-NN: <what is missing or wrong>` (the tracker logs a gap routed to the owner instead). Each handoff names the use case rows whose cells the run changed, so the next owner knows which rows to revisit. The brd-unifier creates the file from `traceability-map-template.md`, a shared file that also holds each column's exact value format; until it exists, the others write nothing, and the SDD and LLD ask the Product manager to create it. Before its handoff, each owner checks that every relative link it wrote resolves to an existing file and heading.

---

## How the skills link together

The BRD, Pre-SDD, SDD, and LLD form one traceable chain, and the tracker carries it into the code. The diagram shows the main chunk-to-chunk handoffs; the tables summarize the mappings, with the files that hold the full rules.

```mermaid
flowchart TB
    subgraph BRD["brd-unifier: ./brd-slug/"]
        B1["04 Personas<br/>05, 06x Use cases UC-NN"]
        B2["07 Users & Use Cases Matrix"]
        B3["08 Integrations<br/>10 NFRs"]
        B4["12 Appendix:<br/>Technical Inputs for the SDD"]
        B5["14 Mockup coverage MK-NN<br/>screens and flows"]
        B6["16 UAT/BAT test cases"]
    end
    subgraph PSDD["pre-sdd-unifier: ./pre-sdd-slug/"]
        P1["03a-03h Register<br/>04 CALC-NN, 05 Target shape"]
        P2["11 Gate and sign-off<br/>12 SDD handoff guide"]
    end
    subgraph SDD["sdd-unifier: ./sdd-slug/"]
        S1["00 Document Lineage<br/>Source BRDs, Source Pre-SDD,<br/>Child LLDs"]
        S2["02 §6 Ecosystem"]
        S7["05a §8.6-§8.7<br/>Infrastructure and network"]
        S3["03 §7.3 Use case traceability<br/>09 §13 Owner service"]
        S4["08 §12 Integrations<br/>14 §18 Performance"]
        S5["10 §14 Events, 11 §15 APIs<br/>12 §16 Roles"]
        S6["13x §17 Service specs"]
    end
    subgraph LLD["lld-unifier: ./lld-slug/"]
        L1["17 Specs"]
        L2["03 §6.2-§6.3 Topology, runtime stack<br/>03a §6.5 Libraries"]
        L3["04-implementation/<br/>§7.8 Use case workflows"]
        L4["06 API, 07 Event contracts<br/>11 Security, 12 Performance"]
        L5["13 §16.8 E2E specs<br/>14 §17.3 Routes"]
        L6["16 §19.9 Trace index"]
    end
    B1 --> S3
    B2 --> S5
    B3 --> S4
    B3 --> S5
    B4 --> S2
    B3 --> P1
    B4 --> P1
    P1 --> P2
    P2 -->|"locked, PSDD/ID"| S2
    P2 --> S7
    P2 --> S4
    S2 --> L1
    S2 --> L2
    S7 --> L2
    S3 --> L3
    S3 --> L6
    S4 --> L4
    S5 --> L4
    S6 --> L3
    B5 --> L5
    B6 --> L5
    B6 --> L6
    L6 -.->|"step 6c: own row"| S1
```

**Summary:** the BRD's use cases, matrix, integrations, NFRs, and technical inputs become the SDD's ownership, contracts, and ecosystem; the BRD's NFRs and technical inputs also pre-fill the Pre-SDD's register, whose signed handoff guide locks the numbers and shape that the SDD's ecosystem, infrastructure and network, and performance sections build on. The SDD's registries and service specs become the LLD's implementation, contracts, and Specs. The LLD also reads the BRD's screens, mockups, and test cases directly, and writes one row back into the SDD's lineage.

### Who owns what

| Fact | Home (the only place it is stated) | Cited by |
| ---- | ---------------------------------- | -------- |
| Personas, use cases (`UC-NN`), permissions | BRD 04, 05, `06x`, 07 | SDD 03 §7, 09, 12; LLD 04, 16 |
| Business NFRs and their measures | BRD 10 | Pre-SDD 03a-03h (pre-filled as `BRD: KEY/NFR-NN`); SDD 14 §18.5, one technical target row per BRD NFR with its realisation link |
| Capacity numbers (TPS, RPS, concurrency, latency budgets, growth, payload sizes, storage, bandwidth: `CALC-NN`) | Pre-SDD 03b, 04 (locked for the SDD through chunk 12) | SDD 14 §18 and §18.5 as `PSDD/<ID>`, never recomputed |
| Availability and DR targets (SLO, fault scope, RTO and RPO per failure scope, DR strategy, topology) | Pre-SDD 03c, 05, 09 ADR-DR-001 (locked through chunk 12) | SDD 05a §8.6 (§8.6.4 for RTO and RPO per failure scope), §11, §19, §20; Q3 evidence |
| Hosting shape (cloud, on-prem, or hybrid; a provider only when the business makes it a hard constraint) and data shape (store kind, consistency, replication, residency, isolation level) | Pre-SDD 05, 03d, 09 ADR-DATA-001 and the hosting part of ADR-PLATFORM-001 (locked through chunk 12) | SDD Q8 and the §6 Compute / Infra row (Source `Pre-SDD (PSDD/<ID>)`), Q7 within `PSDD/DAT-07`, §6 Notes, 04 §8.3, 05a §8.6-§8.7 |
| Pre-SDD gate and sign-offs (G0-G3, conditions, exceptions) | Pre-SDD 11 | Pre-SDD 12 § 12.1 and § 12.5; SDD 00 Source Pre-SDD row; each open condition as an SDD §4 risk (`PSDD/COND-NN`) |
| Integration partners and purpose | BRD 08 | SDD 08 §12 (mechanisms, `INT-NN`), 11 §15 (`API-NN`) |
| Screens and mockups (`MK-NN`), UAT/BAT cases (`TC-[AREA]-NN`) | BRD 14 Mockup coverage, 16 | LLD 04, 13 §16.8, 14 §17.3, 16 §19.9 |
| Technology stack and version pins | SDD 02 §6 (seeded by BRD Technical Inputs and the project's eco-system file) | LLD 03 §6.3, 03a §6.5.1, 17 Specs |
| Infrastructure and network architecture | SDD 05a §8.6-§8.7 | LLD 03 §6.2 |
| Services and use-case ownership | SDD 09 §13 | SDD 03 §7.3; LLD master and `04-implementation/` files |
| Event, API, and role contracts (HTTP and in-process) | SDD 10 §14 (with §14.10 in-process events), 11 §15, 12 §16 | SDD `13x`; LLD 06, 07, 09, 11 |
| Table design and configuration defaults | SDD `13x` DB Modeling, 15 §19 | LLD 05 §8.2 and 10 §13.1, restated with a Source per row |
| Classes, pseudocode, patterns, and the tables, columns, and settings the LLD adds | LLD 04, 05, 08, 09, 10 | Implementation |
| Specs (Mission, Tech Stack, Roadmap, Project Type) | LLD 17 | Tracker plan (its phases from the Roadmap); also usable as a SpecKit `/constitution` input |
| Source BRDs, the source Pre-SDD, and child LLDs | SDD 00 § Document Lineage (each LLD writes only its own row); a Pre-SDD's own source BRDs in its chunk 00 | The BRD key in every downstream ID; the key `PSDD` in every Pre-SDD citation |
| Tasks, gaps, lessons, direction changes, pre-flight and audit evidence | Tracker `./tracking/` in the code repo | Commits (one `Task:` or `Tracking:` trailer each), standups, manager reports |

### BRD to Pre-SDD (rules: `pre-sdd-unifier/prefill-and-derivation.md`)

| BRD chunk | Pre-SDD destination | How it moves |
| --------- | ------------------- | ------------ |
| 00 Cover | 00 § Document Lineage, Source BRDs; HDR-01 to HDR-10 in 01 § 1.1 | Each BRD gets a short capital key (`REFUNDS`); its version and status are recorded, and a BRD that is not `Approved` is asked about once |
| 01 Executive summary, objectives, deadlines | BUS-01, BUS-03, BUS-04, BUS-05, BUS-08; ECO-01 to ECO-06; header rows | Pre-filled only where the BRD states the value, as `Estimated` with the source `BRD: KEY/<ID>` or `BRD: KEY NN` |
| 02 Glossary, assumptions, facts, constraints, dependencies | BUS-04 to BUS-08, CAP, REL, DAT, SEC, OPS, ECO rows | A stated constraint can make an entry a hard guardrail; `Needed before` feeds BUS-05 |
| 03 Domain concepts | DAT-01, DAT-05, one entry per data workload | Concepts and lifecycles suggest the workloads and their data kind |
| 04 Scope, personas | BUS-03, BUS-06, BUS-07, CAP-10 to CAP-12, DAT tenancy rows, SEC rows, header rows | Geography and tenants inform residency and isolation |
| 05 Journeys and Use Case Summary | BUS-02, one entry per journey | Each journey the BRDs name also gets its own entry on the other per-journey rows (CAP-07, REL-01) |
| `06x` Use cases | CAP-07 to CAP-09, REL rows, DAT-01, DAT-05 | Deadlines, business rules, and exception flows |
| 07 Users & Use Cases Matrix | SEC rows | Access needs only; the authorization model stays the SDD's |
| 08 Integrations | INT-01 to INT-09 (one INT-01 and INT-03 entry per partner), BUS-04, BUS-08, CAP-10 to CAP-12, SEC rows | INT-03 (partner quotas, latencies, SLAs) is a fact only a person gives |
| 09 Reporting | CAP and DAT rows | Volumes, schedules, and freshness |
| 10 NFRs | CAP, REL, DAT, SEC, OPS rows | The main source of the numbers; a vague word ("fast", "always available") stays `Open`, and only REL-01, REL-03, REL-04, and CAP-07 take a proposal with its reason |
| 11 Summary and UI/UX expectations | BUS-06, BUS-07 | Locale and accessibility only |
| 12 Appendix § Technical Inputs for the SDD | BUS-06, BUS-07, CAP-06, DAT, SEC, INT rows, header rows, the classification (HDR-07, HDR-08) | A stated hosting or provider constraint becomes a hard constraint; the products in it stay for the SDD |
| 13 to 17 | No register row | Open items, plans, test cases, the to-do, and the presentation brief are not requirements |

A fact only a person gives (for example CAP-01 transactions per day, CAP-03 peak users, DAT-02 data volume, every option cost, owner names, and due dates) is never proposed and never guessed: it stays `Open`, reads TBD in every calculation, and is asked in its stage. The Pre-SDD refuses an unfinished BRD (a part still `Pending` or `In progress` in its master), and one Pre-SDD covers one system: several BRDs of that system give one Pre-SDD with several parents.

### Pre-SDD to SDD (rules: `sdd-unifier/brd-to-sdd.md` § Pre-SDD inputs (locked); contract: `pre-sdd-unifier/handoff-guide.md`)

The SDD reads three things of the Pre-SDD, in this order: chunk 12 (the handoff guide), the master's **Gate:** line, and chunk 11; it also reads chunk 00's Source BRDs to match the Pre-SDD to its own BRDs, and never reads the Pre-SDD skill's rule files. Chunk 12 § 12.2 holds the lock list (each locked entry with what it measures, its value, its status, its owner, and the SDD places it lands in), the calculations §18 cites, the target-shape decisions, and the landing table.

| Pre-SDD source (in chunk 12) | SDD destination | How it moves |
| ---------------------------- | --------------- | ------------ |
| § 12.1 Gate and signers, with the master's gate line and chunk 11 | Step 2a: load, wait, or ask; 00 § Document Lineage, Source Pre-SDD (key `PSDD`) | Only a G3-signed Pre-SDD (`Approved` or `Approved with conditions`, gate line not `Review`) is loaded and locked. A Pre-SDD that is not signed, or a missing one, stops the SDD before any chunk, with one handoff request to the E2E Architect |
| HDR-07 classification | Project Type (step 3a) | Pre-fills the question, cited on the `**Project Type:**` line; a brownfield Pre-SDD with no codebase to extend gives Greenfield, and §1 carries the migration context |
| Load and availability entries | Q3 | Cited evidence; Q3 stays the SDD's choice |
| DAT-07 isolation level | Q7 | Only the options the isolation level allows are offered; an open DAT-07.1 leaves Q7 open, waiting for its owner |
| Hosting target | Q8 and the §6 Compute / Infra row | Locked with Source `Pre-SDD (PSDD/<ID>)`; the runtime option stays the SDD's |
| Each constraint on an ecosystem row (the data store kind per workload, DAT-01, among them) | §6 Notes | The SDD still picks the product, within the constraint; a product that breaks one becomes an open item owned by the E2E Architect |
| Hosting, data, integration, and network shape (DAT-01, INT-03) | 04 §8.3 | The high-level architecture follows it |
| Topology, availability, failure scopes, RTO and RPO, DR strategy per scope, restore granularity, durability (REL-10); network constraints | 05a §8.6 and §8.7 | §8.6.4 is the SDD's home of the RTO and RPO per failure scope; the §18.5 row of a recovery NFR links there |
| DR strategy, classification, residency, retention, isolation level, security obligations, BUS-07 and BUS-08, REL-10 | §11 | The cross-cutting defaults follow them |
| The calculations table (`CALC-NN`), CAP-03, CAP-08, INT-03 | 14 §18 and §18.5 | Cited as `PSDD/CALC-NN` with a link to chunk 04, never recomputed; the per-service breakdown stays the SDD's |
| DR strategy, environment list, recovery sequence, failover authority | 15 §19, 16 §20 | Environments and runbook follow them |
| ADR-DR-001, ADR-DATA-001, the hosting part of ADR-PLATFORM-001, ADR-MIG-001 (with the migration overlay only) | Cited, never rewritten | ADR-PERF-001, ADR-INT-001, and ADR-IAM-001 are SDD ADRs, written in chunk 06 citing the Pre-SDD answers that drive them |
| § 12.5 Conditions, exceptions, and unknowns | 01 §4 risks (`PSDD/COND-NN`); `[NEEDS CLARIFICATION: ...]` markers that name the Pre-SDD owner | Never filled; E3 judges each marker like any other |
| § 12.4 Left to the SDD | The SDD's own questions and design | Products and versions, the architecture style (Q4), communication (Q5), data ownership (Q6), the integration mechanism, DR procedures, per-service sizing |

A disagreement with a locked item is never an edit: the SDD raises an open item in chunk 18 with `Owner: E2E Architect (pre-sdd-unifier)`, citing `PSDD/<ID>`, plus a handoff request on the board; the e2e gate treats it like any other open item, and it closes when the E2E Architect answers ("Pre-SDD has a new version", or a decision to keep the item with its reason). An SDD built before this rule (derived from BRDs, with no Source Pre-SDD table) is kept as it is: its next content update offers once to bring the Pre-SDD in, and a decline is recorded. An SDD made by TRANSFORM does not run the check.

### BRD to SDD (rules: `sdd-unifier/brd-to-sdd.md`)

| BRD chunk | SDD destination | How it moves |
| --------- | --------------- | ------------ |
| 00 Cover | 00 § Document Lineage, Source BRDs row | Each BRD gets a short capital key (`REFUNDS`) used on every BRD ID the SDD cites |
| 01 Executive summary, objectives | 01 §1 Executive summary | Recast as the technical summary; objectives become technical implications |
| 02 Glossary, assumptions, facts, challenges, dependencies | 01 §1, §3-§5; 02 §6; 04 §8.1; 08 §12; 07 §11.3 | Reference plus delta; challenges and hard dependencies inform risks; external dependencies become integrations. `Needed before` names the build of a use case, BAT sign-off, or go-live; the last two also become promotion gates in §11.3 |
| 03 Domain concepts | 09 §13 service boundaries; `13x` business logic and data | Concepts suggest bounded contexts; lifecycles suggest state machines and events |
| 04 Scope, personas | 01 §2 Scope; 03 §7.1 Actors | Reference plus delta; each persona becomes an actor |
| 05, `06x` Use cases | 03 §7.2 and §7.3; 09 §13 owner; 05 §8.4 and §8.5 flows; `13x` business logic and List of APIs | Cited by keyed link (`[REFUNDS/UC-04](...)`), never restated; exactly one owner service per use case. Each owned use case that a request starts gets a proposed endpoint (method and path only, fields flagged), named for your review at the part 2 stop or in the handoff |
| 07 Users & Use Cases Matrix | 12 §16 roles; 07 §11 security; `13x` authorization notes | Personas become roles, `Yes` cells become permissions, footnotes become conditional rules |
| 08 Integrations | 08 §12 (protocol, auth, timeouts); 11 §15 API contracts | The SDD adds the mechanism; partner contracts stay `TBD - external` until you supply the provider's documentation |
| 09 Reporting | `13x` Output; 14 §18 load context | |
| 10 NFRs | 14 §18.5 NFR targets; 07 §11; 04 §8.1 style drivers | Quantified technically; a target the BRD does not imply is flagged |
| 11 Summary and UI/UX expectations | 01 §1 (when it adds a technical angle); 07 §11 notes; 02 §6 frontend context; 11 §15.1 error model | UX expectations inform the design; frontend technology comes from parked Technical Inputs, defaults, or architect input |
| 12 Appendix § Technical Inputs for the SDD | 02 §6 Ecosystem (shown as `BRD-mandated`), §9, §12, §18 | Read first; overrides the CLAUDE.md defaults |
| 12 Other appendix references; wishlist | 17 §21 Appendix; §22 Wishlist | Carry references; wishlist is reference plus delta |
| 13 Open items; 15 Implementation plan; 16 UAT/BAT cases | Input context only | Never copied; deferred business decisions may become SDD risks |
| 14 To-do; 17 Presentation brief | Ignored | Working artifacts, not requirements |

The SDD refuses an unfinished BRD (a part still `Pending` or `In progress` in its master), and a new SDD waits for the G3-signed Pre-SDD of its BRDs ([Pre-SDD to SDD](#pre-sdd-to-sdd-rules-sdd-unifierbrd-to-sddmd--pre-sdd-inputs-locked-contract-pre-sdd-unifierhandoff-guidemd)). With two or more BRDs, it reconciles them before the design starts and never resolves a conflict silently.

### SDD to LLD (rules: `lld-unifier/sdd-to-lld.md`)

| SDD chunk | LLD destination | How it moves |
| --------- | --------------- | ------------ |
| 00 § Document Lineage | 00 Related BRD(s); 16 §19.1; this LLD's own Child LLDs row | The row (scope, Direction, version, the SDD version its content reflects, link) is the LLD's only write into another skill's document |
| 01 §1-§5 | 01 §1-§4; 15 §18 for implementation risks; 17 Specs Mission and Project Type | Reference plus delta; the SDD risk register is not copied |
| 02 §6 Ecosystem | 03 §6.3 Runtime stack; 03a §6.5.1 for a library the SDD names; 17 Specs Tech Stack | Version pins verbatim; the SDD wins over the CLAUDE.md defaults; an approved stack override is not drift |
| 03 §7.3 Use case traceability | 04 §7.8, one `### KEY/UC-NN` block per active use case; 16 §19.9 index | The trace spine: owner and entry points exactly as §7.3 states them |
| 04 §8.1-§8.3, 05 §8.4-§8.5 | 02 §5.4; 03 §6.1, §6.4; 04 §7.8 workflows and sequences | Operationalised per service, never restated |
| 05a §8.6-§8.7 | 03 §6.2 deployment topology | Referenced with the implementation delta; a value that differs is drift |
| 06 §9-§10 principles and ADRs | Principles followed and referenced from 03; ADR links in 16 §19.2 | |
| 07 §11 Cross-cutting | 09 §12 (all of it); 05 §8.4; 10 §13.3 and §13.6 (§11.4 Metrics and Dashboards) | Defaults become concrete configuration; metrics and dashboards are referenced with their implementation delta |
| 08 §12 Integrations | 06, 07; 09 §12.3 resilience | Each becomes an outbound call or an event subscription |
| 09 §13 Services and modules | One `04-implementation/<service>.md` per row, module rows included; the master; 17 Specs Roadmap | `Use cases (BRD)` becomes the file's `Owns use cases (SDD 09):` line |
| 10 §14 Event hub | 07 §10 Event contracts (§14.10 in-process events: 07 §10.6); 09 outbox | Names match character for character; payloads are referenced, not copied; in-process events get no topic or DLQ, and use the outbox only when the §14.10 Delivery line is durable |
| 11 §15 API contracts | HTTP: 06 §9.1 (with the `API-NN`); in-process ports: 06 §9.6; 04 §7.7 error mapping | Names, URIs, and port operations match; bodies are referenced; §9.6 carries the port's Idempotency and Transaction rows. `TBD - external` stays a `> TODO:`; internal HTTP calls carry the §15.1 client-credentials token, checked against the §16 permission token; port calls check the token at the port |
| 12 §16 Roles | 11 §14 Security; 09 §12.1; 04 §7.2 Authorization | Role names and permission tokens match; the catalogue is referenced |
| `13x` §17.X Service specs | 04 §7.1-§7.8; 05 §8; 06; 07; 08 §11.1; 09 §12.3; 10; 11 §14.6 | The heaviest derivation step. 05 §8.2 restates the Tables Design rows with a Source per row; the §8.1 ERD shows keys and relationships only |
| 14 §18, 15 §19, 16 §20, 17 §21-§22 | 12 §15; 10 §13.1 and §13.8; 16 §19; §18.5 targets also map to the place their `Realised in` cell names (12 §15.1 for a §18 row, 09 for a §11 default, the owner's 04 file for a §17.X section, or wherever an ADR's decision is implemented) | Targets are referenced with their implementation detail; environment configuration is a derived view with a Source per row; the §22 wishlist is not carried, except an item that informs near-term implementation, which goes to 15 §18.4 |
| Alerts: 07 §11.4 Alerting, or an 08 §12 integration row, 11 §15 error row, or `13x` section that raises one; the 16 §20 procedure each triggers | 10 §13.7 Alerts | A derived view with a Source per row: the metric and threshold that implement each SDD alert, and an Action that links its §20 procedure, or a `> TODO:` when §20 has none |
| 18 §23 Open items | Not carried: input context | A decided item reaches the LLD through the chunks it changed; an open or deferred one that an implementation choice depends on becomes a `> Confirm:` or `> TODO:` flag, and a `Decided - pending application` one a `> TODO:` with the decided option as its best guess; a refresh checks LLD chunk 18 against the change |
| 19 §24 (when written) | 02 §5.4; saga narratives in 04 | Optional: the LLD does not wait for the SDD's e2e gate. HTTP edges become outbound calls with resilience settings; in-process edges become port calls |
| 20 (deck brief) | Not read | Derived from the SDD; never an input to the LLD |

The LLD refuses an unfinished SDD (a part still pending, or §7.3 still `Pending (part 2)`).

### BRD to LLD, directly (found through the SDD's lineage)

| BRD chunk | LLD destination |
| --------- | --------------- |
| 05 Use Case Summary and the `06x` use case headings | 04 §7.8 block headings and links; 16 §19.9 |
| 14 Mockup coverage (one row per screen or flow, keyed `MK-NN` or a legacy screen ID; the row wins); a screen ID from the BRD text only when no chunk 14 row exists | 14 §17.3 route rows (`Screen (BRD)`, `Use cases (BRD)`); each link in the row's Links and sent URLs cell becomes a route row and a §17.3a Inbound Links row, in its exact form; the Screens field of each 04 traceability line |
| 16 UAT/BAT test cases | The UAT/BAT field of each 04 traceability line; 13 §16.8 e2e tags; 16 §19.9. While BRD chunk 16 is locked: `Pending (BRD 16 not written)` |

### LLD to tracker (rules: `impl-unifier/task-splitting.md`)

| LLD source | Becomes | Layer |
| ---------- | ------- | ----- |
| 05 Data model: a table or migration group | One task per aggregate's tables | data |
| 04 §7.2 repositories, services, and domain types; §7.3 pseudocode blocks | One task per repository, per pseudocode block, and per service with no §7.3 block; domain types join the first task that needs them | data, domain |
| 04 §7.4 cross-cutting patterns (outbox, idempotency, problem details) | One foundation task, before its first user | foundation |
| 06 API contracts: an endpoint group | One task per controller | api |
| 07 Event contracts: an event | A producer task, and a consumer task that depends on it | events |
| 14 Frontend: a route or screen (`MK-NN`) | One task per screen | ui |
| 13 Testing: an e2e spec row | One task per spec, after every task that realises its use case | e2e |
| Every other buildable unit: 05 §8.5 migration rows, 09 filters, limiters, and masking, 10 §13.2 probes, 14 route guards, 04 §7.2 Interim components rows | At least one task each, from its LLD home; the plan's coverage check proves it, and a unit with no home is a `plan-gap` for `lld-unifier` | per unit |
| 17 Specs Roadmap phases | The plan's phases; no task depends on a later phase. Slices stay with the tracker: their order lives in its `tracking/config.md` § Slices, which the LLD reads to fill its build columns (05 §8.5, 13 §16.8) | |

The plan reads BRD use cases only through the anchors the LLD links, and records the BRD, SDD, and LLD versions it planned against as its baseline; `sync` compares later versions with it. Each task cites its keyed use case and ACs (`[REFUNDS/UC-04](...) AC-3`) and its LLD anchor, or says why none applies (for example infrastructure). A shared-kernel or platform capability becomes a dependency on the `PLATFORM` task, never a rebuild. Every code commit carries exactly one `Task: KEY/T-NNN` trailer, so each commit traces back to its requirement.

### Use-case traceability, end to end

```mermaid
flowchart LR
    bug(["Bug on a page,<br/>or a failing test"]) --> ucid["Keyed use case ID<br/>route data, use_case log field,<br/>or e2e tag"]
    commit(["A commit"]) -->|"Task: KEY/T-NNN trailer"| card["Tracker task card<br/>Realises, Implements"]
    card --> ucid
    ucid --> idx["LLD 16 §19.9<br/>trace index row"]
    idx --> wf["LLD 04 §7.8<br/>workflow block"]
    idx --> s73["SDD 03 §7.3<br/>owner, entry points,<br/>APIs, events"]
    idx --> uc["BRD 06x<br/>use case heading"]
    idx --> tc["BRD 16 UAT/BAT cases<br/>LLD 13 §16.8 e2e specs"]
```

**Summary:** every traced entry point, route, and e2e test carries the keyed use case ID, so a production bug or a failing test leads to one row of the LLD's trace index, and from there one click reaches the design, the requirement, and its acceptance tests. A commit's `Task:` trailer leads to its tracker task card, which cites the same keyed IDs.

The same chain, for every use case at once, is the project's traceability map (`traceability-map.md`, [Shared conventions](#shared-conventions)).

### Lineage and change flow

- **One SDD, one or more parent BRDs, at most one source Pre-SDD, zero or more child LLDs.** An SDD generated from a brief before every new SDD needed a BRD has no parent BRD: its register says `None - generated without a BRD`. SDD chunk 00 § Document Lineage lists each source BRD (key, version, link), the source Pre-SDD (key `PSDD`, version, gate, link, or `None - <reason>`), and each child LLD (scope, direction, version, the SDD version its content reflects, link). Each LLD adds or updates only its own row; the SDD checks those rows on every run and marks a row out of date once the SDD has moved past the version that LLD reflects. Declining a refresh keeps the older version and the out-of-date note.
- **One Pre-SDD per system, between its BRDs and its SDD.** The Pre-SDD's chunk 00 lists its source BRDs (key, version, status, link) and, once an SDD loads it, the consuming SDD. Once G3 is signed, its numbers and shape are locked for the SDD. Any content change after G3 sends G3 back to `Review` (a new BRD version that changes nothing in it is recorded without new signatures), and until every applicable role signs again the SDD treats the Pre-SDD as not signed and keeps the version it loaded. The SDD never edits a locked item: a disagreement is an open item owned by the E2E Architect plus a handoff request; the E2E Architect decides with the owner, and a change runs one Pre-SDD update (new version, delta review, G3 again) that raises "Pre-SDD has a new version" to the Software Architect. The SDD takes a new version only once it is signed, as one targeted update, and closes the open items it answers. A Pre-SDD change reaches an LLD only as a new SDD version.
- **An upstream change on an existing LLD:** the LLD checks the SDD and BRD versions, BRD chunk 16 state, and mockup rows against its recorded state and routes. It reads each newer SDD Changes Log row's `Chunks:` list (mapping combined sections to chunks). It makes one offer covering the affected LLD chunks and trace changes, then runs one accepted update with one version bump for content changes and a delta review. For each field mapping row whose SDD source the change touched, the LLD places it maps to are checked against that whole source, not only the changed text. When SDD §1, §6, or §13 changed, the update also re-synthesises the Specs. In every case it settles, supersedes, or reopens the chunk 18 items the change answers, and removes the flags the change answers. If a BRD is newer than the SDD's register, the offer suggests updating the SDD first; that BRD's trace refresh waits. It never refreshes silently: a refresh run as a hop of the documents chain (below) is accepted by the decision that started the chain, and the handoff names that decision.
- **The documents chain runs both ways.** A change that another document of the chain states otherwise, or must state, is carried there in the same request, each hop through its owning skill, in chain order (BRD, Pre-SDD, SDD, LLD, tracker). Top-down, a BRD change goes to the Pre-SDD when the project has one, then the SDD, each child LLD it reaches, and the tracker (`sync`, and `plan` for new scope). Bottom-up, an LLD change that its SDD states otherwise goes up through `sdd-unifier`, and a change to a business rule, a use case's behaviour, or another BRD-owned fact goes on to `brd-unifier`; a change that needs a locked Pre-SDD item changed reaches `pre-sdd-unifier` as an open item and a request, never an edit. In the tracker, every doc point becomes a doc update (`KEY/DU-NNN`), and a question still waiting for its owner stays a gap until its owner decides it. A document that already holds the change only records the new upstream version. The handoff names each hop with the version it produced, or why a document needed no change; each hop keeps its own skill's stops, and an answer policy answers only the run it was set for. Every endpoint an LLD proposes, reads included, goes up to the owning SDD `13x` List of APIs (the "LLD <slug> changed contracts" request), and every bottom-up hop starts with the SDD's diff of the LLD's §9.1 and §9.6 against its Lists, §15.2, and §7.3; a "no SDD change" result cites that diff. The rules: `brd-unifier/SKILL.md` principle 17, `sdd-unifier/SKILL.md` principle 18 and step 9a, `lld-unifier/SKILL.md` principle 15 and step 7b, and `impl-unifier/SKILL.md` § Documents chain. The tracker reaches the chain only through its doc-update queue (`impl-unifier/doc-impact-rules.md`): each DU is triaged to the highest document it affects and applied top-down, then checked by a fresh verifier and synced. In `solo` run mode a background doc worker applies each DU through the owning skill's own row, so that skill's delta review, `Review:` stamp, and documents chain run inside the worker. In `team` run mode (another employee owns the doc folder) the tracker raises a board request instead: `Decided change <KEY>/CHG-NNN (DU-NNN): <summary>` for a DU decided by a CHG, which the BRD, Pre-SDD, SDD, or LLD skill takes with the CHG decider quote as its acceptance (nothing is asked again unless a record disagrees, and the request returns the version or `No change: <reason>`), or `Doc gap <KEY>/GAP-NNN (DU-NNN): <question>` for a DU waiting on an owner's decision, which the owning skill records and decides as an open question. Either way the tracker starts only the first hop: each next-hop request keeps the CHG and DU IDs, and the tracker reads every request carrying them to fill the CHG Follow-up and the DU state.
- **A change applied where the skill is not installed:** the SDD and the LLD each define a minimal delta-apply path (each skill's `SKILL.md` § Running outside Claude Code): read the skill's `SKILL.md` by its absolute path, apply the change as a targeted update, and still run its delta review and documents chain. Each Changes Log row carries a `Review:` stamp of the review that ran; a row stamped `Review: not run` is a review owed, which the next content-changing update replays.
- **A new BRD version:** `brd-unifier` carries a change to a use case, business rule, persona, integration, or screen down the chain in the same request. When the project has a Pre-SDD, the change goes to `pre-sdd-unifier` first ("BRD `KEY` has a new version"): one offer names the affected items and chunks, an approved update bumps the Pre-SDD once (and needs G3 again when it was signed and the change touches it), and it raises "Pre-SDD has a new version" to the Software Architect. Then `sdd-unifier` takes "BRD `KEY` has a new version". It updates the lineage, derives the delta, back-fills what the change makes wrong, reconciles contracts, and marks chunk 19 `Stale` if it exists. It settles or supersedes the items and markers the change answers, reopens choices left undecided, runs a delta review, and then checks the e2e gate again (a chunk 19 whose source claims did not change keeps its body and version; when it was marked `Stale`, a faithfulness check must first find no mismatch). Several BRDs named in one request are one update, with one version bump when content changes. Then `lld-unifier` refreshes each child LLD the change reaches, and that refresh also covers the required BRD trace changes.
- **BRD chunk 16 written later, or screens and mockups changed:** "refresh the trace" in the LLD updates the affected 04 lines, routes, e2e tags, the index, and 16 §19.1. It also settles, supersedes, or reopens affected chunk 18 items and removes the flags the change answers, then runs a delta review. A Figma link change alone needs no refresh: the LLD links the chunk 14 row, which carries the current link.
- **After a business review:** the panel changes content within each document's template and bumps each changed BRD or SDD once. It edits an SDD only where a decision targets it or makes its text wrong, and leaves deriving new BRD content into the SDD to the SDD hand-off. It never edits an LLD, a Pre-SDD, or gated content; it sets existing gated outputs `Stale` and repoints links after a file rename. The close lists the requests in chain order: `brd-unifier` "update the todo: decisions from the business review of [the tracker's Created date] ([tracker path])" for each changed BRD, including a BRD derived from a changed pre-BRD; then `pre-sdd-unifier` "the business review of [the tracker's Created date] decided points on this Pre-SDD ([tracker path])" for each Pre-SDD a decision changes, which takes them through its own update; then `sdd-unifier` "BRD [KEY] has a new version, after the business review of [the tracker's Created date] ([tracker path])", naming all changed source BRDs, or "the business review changed this SDD" when only the SDD changed; then `lld-unifier` "the SDD has a new version" for each child LLD. Each hand-off runs only when you ask, or under an answer policy that names the hand-offs, and once a row runs, that skill's documents chain carries the change on inside that request (`business-reviewer-unifier/apply-and-verify.md` § Hand-off); `brd-unifier` and `sdd-unifier` take a review's hand-off once, and a repeat changes nothing but its pending items. Owners close the items the decisions answer and raise the open remainders under their own rules (the SDD raises an open item only for a design choice a decision leaves to it; a fact, or a question for a BRD owner or a provider, stays a clarification marker); a pre-BRD remainder goes to its BRD. Owner runs bump again only for their own content changes.
- **Gated outputs after a change:** an SDD or LLD deck brief (SDD 20, LLD 19) is marked `Stale` in its status line and the master's Deck brief line when a chunk it cites changes or an open item is raised or reopened. Existing BRD 15-17 chunks are marked `Stale` when a change alters their source meaning, or when a new to-do item, open item, consistency finding, or clarification marker appears after they were written. The mark goes in their status lines, chunk 14's Downstream outputs, and the master's State cells (chunks mode). SDD 19 is marked on the master's E2E gate line, or the combined cover. The owners refresh these outputs only after checking their gates again; the review's close notes them separately from its hand-off rows.
- **A document change during the build:** after the owners update the BRD, SDD, or LLD, run `sync` in the tracker. Tasks whose own cited item changed become `Stale` (finished ones `Done-stale`) with a `doc-changed` gap that quotes the changelog line, and it asks once before moving its baseline to the new versions (a re-plan). A `sync` run as a hop of the documents chain instead moves the baseline and re-plans the citing tasks at once, since the decision that started the chain is the acceptance. A direction you decide in chat goes through `change` instead: it records a `CHG` row before any code follows the new direction, marks the affected tasks, creates the rework tasks, and runs the documents chain for every design point it decides.
