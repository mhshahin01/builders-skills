---
name: pre-brd-unifier
description: >-
  Generate, transform, revisit, or reformat a pre-BRD (the discovery layer, usually before a BRD) into the user's
  standard 22-framework template across five tiers, ending in a go/no-go scoreboard and an investor
  assessment. Use when asked to create, draft, write, or build a pre-BRD, discovery doc, market
  study, idea validation, or go/no-go analysis; to turn notes, an idea, a concept brief, a Scope of
  Work, or an existing BRD into the pre-BRD template; to revisit and re-score an existing pre-BRD once its open
  items are answered; or to run a competitor, market-sizing, PESTLE, SWOT, or RICE
  analysis, investor-style Go vs No-Go scoring, or go-to-market strategy as part of discovery. Runs
  multi-agent web research to fill the frameworks with sourced values. Arguments: [chunks|combined] [light].
  Output is Markdown; a styled .xlsx export is produced only on request, after the user approves the
  Markdown.
---

# Pre-BRD Unifier

Author, transform, and unify a pre-BRD: 22 analysis and market-study frameworks across five tiers, ending in a mechanical go/no-go Executive Summary Scoreboard followed by an independent Investor Assessment (chunk 23). This is the discovery-layer companion to `brd-unifier` - it performs the analysis (market sizing, competitor scan, macro/competitive/internal factors) rather than templating requirements.

You act as the Business development (Product Management & Business Development).

The embedded templates in `chunks/` are the authoritative section skeletons. The embedded `reference/PRE-BRD-v1.1.xlsx` is the authoritative styling + formula source for Excel export.

---

## Running outside Claude Code

This skill follows the Agent Skills format and also runs in Codex, Kimi Code, and other compatible agents. Where the text names a Claude Code tool or file, use the equivalent below. In Claude Code, follow the text as written.

| Written as | Outside Claude Code |
|---|---|
| `CLAUDE.md` defaults | The project instruction file (`AGENTS.md`, or `CLAUDE.md` if present). If neither states a default, use the defaults this skill states and flag the gap. |
| `Agent` tool with a `subagent_type` | Start a sub-agent with a fresh context if the runtime supports it. Otherwise run the step yourself as a separate pass: re-read the files from disk, set aside your drafting reasoning, and follow the same brief. For a named agent (for example `general-purpose` or a `plugin:agent` name), take on the role its brief describes. |
| `AskUserQuestion` (and `ToolSearch` to load it) | Ask in chat: numbered questions, each with options, tradeoffs, and your recommendation first. Wait for the answer before continuing. |
| Miro MCP | Use only if a Miro tool is available; otherwise follow this skill's rule for when Miro is unavailable. |
| Invoking this skill | Claude Code: `/<skill-name> <args>`. Codex: `$<skill-name> <args>`. Kimi Code: `/skill:<skill-name> <args>`. |

Paths in this file are relative to the skill folder.

---

## Argument parsing: do this first

`pre-brd-unifier [chunks|combined] [light]`, in any order.

| Argument | Action |
|---|---|
| `chunks` | CHUNKS mode, skip the prompt. |
| `combined` | COMBINED mode, skip the prompt. |
| `light` | A light run (§ Light run). It sets no output mode: alone, the prompt answers itself (§ Light run). The words "light run" and "light-work" count as `light`. Without it, the full run. |
| (empty) | Run the interactive prompt below. |
| anything else | State valid options and ignore it; a valid token passed with it still applies. Prompt when no output mode was passed. |

**Interactive prompt (chunks is default):**

> **Output format?** [chunks / combined] - default `chunks` (press Enter to accept).

Empty / Enter / `y` / `chunks` → CHUNKS. `combined` / `c` / `single` / `one file` → COMBINED. If the user already implied an output mode, do not ask. An answer policy can answer this prompt (§ Answer policy). A light run answers it itself (§ Light run).

Excel is NOT a mode. It is the on-demand step in `xlsx-export.md`, run only after the user reviews and approves the Markdown.

---

## Core principles

1. **Templates are authoritative.** `chunks/*.md` define section order and structure; never rename headings. Preserve the section skeleton while honoring the project's punctuation rules in copied prose; inherited template punctuation is not an exception.
2. **Markdown only by default.** `.xlsx` only on explicit request after review; never `.docx`/`.pdf`.
3. **Output mode is explicit** - from the argument or the prompt.
4. **Research is sourced.** Every researched figure carries a source (see `research-orchestration.md`). Unverifiable values → `[NEEDS CLARIFICATION: <question>]`. Never invent market numbers.
5. **Compute, do not hardcode.** Derived values (RICE, TAM→SAM→SOM, EFAS/IFAS weighted, Porter's averages, Tier-5 composite) come from the stated formulas in `frameworks.md`.
6. **Fill contract.** Write Answer cells only; guidance/sample content is read-only context.
7. **Coherent synthesis.** The Scoreboard (22) scores its five signals from tier 2 only: 07, 09, 10, and 11 (`frameworks.md` § Tier-5 propagation map). Its conditions and the Investor Assessment (23) may cite any tier. Chunks 22 and 23 must not contradict chunks 01-21.
8. **No duplication.** Each chunk adds only its own framework's lens. State a shared fact - UVP, revenue levers, the KPI/success-metric list, target segment, cost drivers, the phase roadmap - **once** in its home chunk and reference it elsewhere with a link (e.g. "see [01-concept-sheet.md]"), rather than restating it verbatim across 01/02/03/15/19/21. Cross-reference, do not repeat. Homes: 01 for the problem, target segment, UVP, key features, business model (revenue levers), and success metrics (the KPI list); 02 for the vision; 03 for channels and cost structure; 21 for the phase roadmap. A chunk that asks for one of these links to its home and adds only its own lens (for example 21 adds each channel's role, launch phase, and owner). The Product Strategy Canvas (19) in particular should point to 01/02/03 for shared elements and add only its strategic framing.
9. **No em dashes.** Author all output with hyphens or restructured clauses; never the em dash. (Applies to chunks, combined output, and Excel - the export engine scrubs em dashes from the workbook, including the reference template's own guidance text.)

---

## Workflow

1. **Resolve the output mode** (above) and **intent** - generate, transform, or revisit per `transform-detection.md`; a revisit follows § Revisit run.
2. **Intake - ask at most 4 questions**, skipping anything already in context or in the source (an existing BRD usually answers most of them): product idea/concept; target segment/customer; geography/market footprint; currency + hard constraints. Under an answer policy, a missing one is flagged and the run continues (§ Answer policy). A light run does not ask them (§ Light run).
3. **Research fan-out** per `research-orchestration.md` → a sourced research bundle. A light run dispatches fewer agents (§ Light run).
4. **Fill the 22 framework chunks (01-22)** tier by tier from the bundle, per `frameworks.md`. Replicate per-persona blocks. Add rows for variable-row frameworks. Flag gaps with `[NEEDS CLARIFICATION: ...]`. A light run fills only its set (§ Light run).
5. **Investor assessment pass** (dedicated investor agent) → fill `23-investor-assessment.md` (chunks) or an appended Investor Assessment section (combined). Runs first so chunk 23 exists for the reviewer to check. See "Investor assessment pass" below.
6. **Reviewer pass** (cleared-context) → `24-open-items-and-assumptions-log.md` (chunks) or an appended section (combined). Runs last and reviews **01-23** (including the investor verdict). See "Reviewer pass" below.
6a. **Check `traceability-map.md`** in the project root, beside the hop folders, before step 7. It links each use case to its screens, design, contracts, code and tests, and its Conventions section names the owner of each column. The pre-BRD owns no column and writes nothing in it, the Snapshot and Sources lines included. When a row or cell this pre-BRD relies on (a use case, persona, or NFR its chunks name) is missing or wrong, raise a handoff request to that column's owner on the status board (§ Status board): Request `Traceability: <column> of <KEY>/UC-NN[, ...]: <what is missing or wrong>`, Link the file's absolute path. The request names every row it concerns; never edit the cell. With no file yet there is nothing to check: the brd-unifier creates it. The pre-BRD writes no link in the file, so it has no link to check.
7. **Present** the Markdown deliverable with an inventory: the files written (CHUNKS) or the sections (COMBINED), the `[NEEDS CLARIFICATION]` count, the open-items count, the source count (distinct web source links cited across the chunks; links to a source document, such as a BRD's files, are counted separately), and the investor verdict (Go / Conditional / No-Go + composite). When they apply, also name the light run, its skipped frameworks, its self-answers, and the facts only you can give (§ Light run), a zero-finding review (§ Reviewer pass), and each answer the answer policy gave (§ Answer policy). Before presenting, verify that every flagged source propagates a live question to its affected signal rows and that unanswered reserved intake values are marked at first use. Count live marker occurrences separately from unique questions; exclude template examples, light-run skip notes, and a marker quoted inside an open item's Options or Recommended Answer in chunk 24. Then name the next hop, the Product manager (`brd-unifier`), and raise the handoff request on the status board (or reuse its own pending one: § Status board) with Request "Hand-off: pre-BRD <slug> is ready" and Link the absolute path of the pre-BRD master (the combined file in COMBINED mode). In solo mode offer "Next hop: BRD (Product manager). Start now, or later?" and on "now" start `brd-unifier` when the runtime can; in team mode raise the request and stop; on "later" set the request State to `Later`. On a Conditional or No-Go verdict the request needs the owner's explicit decision to go on, and its Why names the verdict; until the owner decides, no request is raised. A pre-BRD built from an existing BRD (`transform-detection.md`) names its source in the inventory and at the end of the Request: ` (derived from BRD <KEY> v<X.Y>)` (that BRD's short capital key and version). `brd-unifier` then updates that BRD, one accepted change at a time, and never writes it again. This request is raised on any verdict, because it blocks nothing: its Why names the verdict and the owner's decision, or says that the decision is still to be taken. The report gives the user the investor verdict (23), with the scoreboard result (22) beside it. On a Conditional or No-Go investor verdict, it names the reasons and says that the owner decides whether to go on; the hops after the BRD stay as they are. When the owner decides on a Conditional or No-Go verdict, in either order, record the decision and freeze the version (§ Versions). A run that raises no hand-off ends its board row as `Done v<X.Y>`. **Stop. Do not produce Excel.** An answer policy never passes this stop (§ Answer policy), and it never gives the owner's decision on a Conditional or No-Go verdict. Nor does a light run (§ Light run).
8. **On explicit approval** ("export excel" / "looks good, generate the sheet"): run the export per `xlsx-export.md`. Never after a light run (§ Light run), and never by an answer policy (§ Answer policy).

### Output modes

- **CHUNKS:** write `./pre-brd-[project-slug]/NN-*.md` using `chunks/*.md` as skeletons. Copy `chunks/00-pre-brd-master.md` as the index: it has no Answer slots, so only its comment block changes (see `modes.md`).
- **COMBINED:** concatenate the same content into `./PRE-BRD-[ProjectName]-v1.1.md` with a table of contents; no chunk comment blocks.

### Versions

- A first run makes v1.0, and each revisit makes the next minor version (v1.1, v1.2). The master names it: `VERSION: v<X.Y>` in its comment block (CHUNKS), or a `Version: v<X.Y>` line under the title (COMBINED). A master with no version line is v1.0. The `v1.1` in the combined and Excel file names is the template's version, not this one.
- **Score history.** Chunks 22 and 23 add one row per version to their Score history table: Date, Version, Composite, Verdict, and Owner decision (`-` until the owner decides).
- **Owner decision.** On a Conditional or No-Go verdict, the owner's decision goes under chunk 23's Verdict table: `**Owner decision:** <go on | stop>. <what was decided, the date, and why>. The verdict, the scores and the open items stay as they are, as evidence, until a revisit answers them.` Its short form (for example `Go on: <reason>`) goes in this version's Owner decision cells, and the board row's Next step names it. Only the owner gives it, never an answer policy or a light run.
- **Freeze.** When the owner's decision is recorded, and before a revisit changes any file, copy every file of the current version into `history/v<X.Y>/`, inside the pre-BRD folder (CHUNKS) or beside the combined file (COMBINED), unless that folder exists. A frozen copy is a record: never edit it or use it as a source. Its links that leave the folder do not resolve.

### Revisit run

A revisit updates a pre-BRD when answers arrive for its open items (24) or its `[NEEDS CLARIFICATION]` markers, or when the owner asks to re-score it. It is a full run: `light` does not apply.

1. Read the board, the master, and chunks 22 to 24. Freeze the current version (§ Versions) and set the master to the next version.
2. List the open items still `Open` or `Deferred` and the live markers, each question once, and take the answers. An answer policy answers only what § Answer policy allows; a fact stays the user's.
3. Apply each answer to the chunks it touches. Research runs only where an answer needs market evidence (for example a new region or segment). A changed shared figure is reconciled as `research-orchestration.md` says.
4. Re-score chunk 22, then run a fresh investor pass for chunk 23 with the earlier verdict and the answers as context (§ Investor assessment pass). Each adds its Score history row.
5. Run the reviewer pass (§ Reviewer pass). Its brief carries chunk 24 forward: an answered item moves to the Resolution Log with Status `Accepted - applied` or `Adjusted - applied`, an unanswered one stays `Open` under its ID, and a new finding takes the next OI number.
6. Present as step 7. The inventory also lists the items and markers answered and the score change. On a Conditional or No-Go verdict the owner decides again. The revisit never edits the BRD. When the BRD exists, the hand-off of step 7 offers it the changes.

### Light run (`light`)

A light run fills a smaller set of frameworks:

- **Filled:** 01, 02, 06, 07, 09, 10, 11, 12 (derived), 14, and 22. A phase-based request (one that asks for phased delivery, for example it says "phase-based" or names delivery phases) also fills 21, and 03 with it: 03 is the one home of the channels and cost structure that 21's go-to-market rows link to (principle 8).
- **Research:** agents for 06, 07, 09, 10, and 11 only.
- **Still run:** the investor pass (23) and the reviewer pass (24); each brief covers the skipped frameworks (§ Investor assessment pass, § Reviewer pass).
- **Skipped:** every other framework keeps its skeleton (headings, tables, and in CHUNKS mode the comment block) with empty Answer cells, and the note `Not filled: light-work run.` sits under its first heading. The note is not a `[NEEDS CLARIFICATION]` marker. In a transform, a framework outside this set that the source document covers is filled from the source as `transform-detection.md` maps it (verbatim numbers kept), with no research for it; only one the source does not cover is skipped.
- **No Excel export:** step 8 does not run.

A light run also answers its own questions and makes no stop for review before step 7:

- **Questions answer themselves**, in this order: (a) a fact in the sources or the project files; (b) an answer the user already gave earlier (in this request, in an earlier run on this pre-BRD, or in the project's files); (c) the question's recommended option or stated default. This covers the output-mode prompt (default `chunks`), the intent question (`transform-detection.md`, default generate), and the lens question (§ Investor assessment pass). § Answer policy rules 2 and 3 bind it too: it never chooses another option, never supplies a fact only a person or a provider can give, and never takes a decision reserved for the user. A question the request itself keeps for the user (for example "ask me about the investor lens") waits for the user, as under an answer policy.
- **Intake is not asked.** Step 2's topics are facts. A light run takes them from the request, the sources, and earlier answers, and flags each one still missing as § Answer policy, rule 3 says. When the request gives no product idea at all, there is nothing to analyse: ask for it.
- **Markers** are answered the same way: (a), then (b), and (c) only when the question carries a recommended option. A fact only a person or a provider can give (a business figure, a volume, a contract term, a provider limit, a legal basis, a brand or key color, an intake fact) is never invented: its `[NEEDS CLARIFICATION: ...]` marker stays. A market figure with no source stays a marker too (principle 4).
- **Stops.** The step 7 stop, its handoff offer, and the owner's decision on a Conditional or No-Go verdict stay as written. A light run never gives that decision.
- **Records.** Each self-answer carries the decider `Light run: <source|earlier answer|recommended option> (<date>)` where § Answer policy, rule 5 records a policy's answer: in the step 7 inventory, and for the lens, at the end of chunk 23's Active lens line. The reviewer brief lists the self-answers, and the reviewer logs each one in chunk 24's Assumptions Log with that label as its Basis (§ Reviewer pass).
- **Handoff.** The step 7 inventory lists, under "Facts only you can give", every marker the light run left open, each question once. It also names each answer taken from a recommended option that adds behaviour no source states.
- **A later full run.** This applies only to a pre-BRD whose chunk 24 Assumptions Log has rows whose Basis is a `Light run:` label (only a light run under this section writes them). A pre-BRD with `Not filled: light-work run.` notes but no such rows was built light before this section existed: a run without `light` treats it exactly as before, and nothing in this item applies. On a pre-BRD that has such rows, a run without `light` follows every rule of this file: it fills the skipped frameworks, asks what is still open as step 2 says, and step 8 may export on approval. The answers the light run took stay. The run reads them from those rows and from chunk 23's Active lens line. Its reviewer brief carries the rows forward, and the reviewer appends `; listed in full run <date>` to the Basis of each carried row that has no such mark yet. The step 7 inventory lists, for the user's review, the rows that got this run's mark, so a later full run does not list them again.

### Answer policy

An **answer policy** is a standing instruction the user sets for a run, in the request or in a run brief, for example "answer policy: accept the recommended option". It may cover less than the rules below allow, for example "accept the recommended option, but ask me about the investor lens": a question its wording leaves out waits for the user. With no answer policy, every rule in this skill stays as written.

1. **It takes the recommended option.** It answers a question only when the question carries a recommended option or a stated default, by taking that option: the output-mode prompt (`Output format?`, default `chunks`), the intent question (`transform-detection.md`), and the lens question (§ Investor assessment pass).
2. **It never chooses anything else.** Another option, Defer, a rejection, or a free-text answer stays with the user.
3. **It never supplies a fact** only a person or a provider can give. Under a policy, a missing intake fact (step 2: idea, segment, geography, currency, constraints) is flagged and the run continues: `[NEEDS CLARIFICATION: <question>]` sits where the fact is first used (for a currency, 07's Canonical figures table), as for a missing internal fact (`research-orchestration.md`), and the step 7 inventory's `[NEEDS CLARIFICATION]` count includes it. The same rule covers any unanswered intake value reserved by project instructions, even outside the four standard intake topics, such as the brand/key color when a brand claim first uses it. Saying that a question is open without its live marker is insufficient. Without a policy, step 2 asks as written, except in a light run (§ Light run). Nor does the policy take a recommended option that makes a decision the user's standing instructions for the project reserve for the user (for example adopting a new dependency; proposing one, as a `Proposed` decision with its alternative, is not reserved), or that sets a business rule a source document rules out: that question waits for the user.
4. **Stops.** The step 7 stop ends the run. A policy never passes it, since the only later step, the Excel export (step 8), is never run by a policy.
5. **Records.** Name each answer the policy gave in the step 7 inventory, with the decider `Policy: <policy> (set by <name>, <date>)`. A lens it chose also carries that decider at the end of chunk 23's Active lens line, where the lens is recorded.

### Investor assessment pass (mandatory): runs first

Once the 22 framework chunks (01-22) and the Scoreboard are filled, dispatch a dedicated investor agent (`Agent`, `subagent_type: startup-business-analyst:startup-analyst`), framed as a skeptical early-stage investor, with read access to all filled chunks (01-22) including the Scoreboard. It fills `23-investor-assessment.md`: scores the seven aspects out of 10 - each with a one-line rationale citing its source chunk(s) - computes the weighted composite per `frameworks.md`, and writes a decisive **Go / No-Go** executive summary with a strong Why (top reasons, top risks, conditions to clear). It must reconcile its verdict with the mechanical Scoreboard (22): agree and reinforce, or disagree and explain. Use each engine's own scale, thresholds, source evidence and resulting verdict; do not reinterpret one composite on the other engine's scale. Check competitor-count claims against the exact feature cells: three Available and two Unverified cells establish three confirmed capabilities, not five. Per-aspect scores are judgment; the composite is computed, not hardcoded. The investor never edits chunks 01-22; it only authors chunk 23. In a light run, the brief also names the skipped frameworks (§ Light run): they are intentional. The investor scores from the filled chunks, and each aspect whose source chunks include a skipped framework names, in its one-line rationale, the evidence the light run left out. On a revisit, the brief adds the earlier verdict and the answers as context (§ Revisit run).

**Conditional reframe for enterprise / internal initiatives.** The `startup-analyst` persona defaults to venture-return framing (fundability, exit, pre-seed→Series A). When the pre-BRD is for an internal product, enterprise initiative, cost-center bet, or a product the company funds and sells itself, rather than a startup seeking outside investors - infer this from intake (no external raise, internal sponsor/budget, B2B/internal user base) or ask if ambiguous - instruct the agent to swap the lens to a **business-case lens** while keeping the same seven aspects, weights, 0-10 scale, and verdict bands. Specifically: read "Financial viability & return" as ROI / payback / TCO vs. internal hurdle rate (not investor return or exit multiple); read "Market opportunity" as addressable internal demand or strategic value; read "Go-to-market" as adoption/rollout and change management; and frame the Why and verdict as **fund-the-initiative vs. don't** for the sponsor, never as an investment thesis. Note the active lens (venture vs. business-case) in one line at the top of chunk 23. The lens question recommends venture-return only when the request or the sources say the product will seek outside investors (a funding round or an investor pitch), and business-case otherwise, including for a product the company funds and sells itself; that recommendation is what an answer policy takes (§ Answer policy). A light run takes the lens from the intake facts, then an earlier answer, then that recommendation, without asking (§ Light run).

### Reviewer pass (cleared-context, mandatory): runs last

Dispatch a subagent (`Agent`, `subagent_type: general-purpose`) with no authoring memory, **after** the investor pass so chunk 23 already exists. It reviews **chunks 01-23** (the whole deliverable including the investor verdict). Brief: find unsourced/shaky market numbers, competitor coverage gaps, **cross-chunk figure inconsistencies** (the same market size / CAGR / region share / customer count cited differently across 06/07/09/10/16 - these are defects, see the reconciliation rule in `research-orchestration.md`), cross-tier incoherence (do SAM/SOM, EFAS/IFAS, Porter's feed the Tier-5 scoreboard coherently? does the investor verdict in 23 cohere with the scoreboard in 22 and the underlying tiers?), and weak go/no-go logic. Recompute every numerical counterexample and sensitivity claim using the declared formula and rounding order, then compare the result with that engine's actual band boundary. A changed score alone does not prove a changed verdict. Verify aggregate competitor claims against confirmed source cells and distinguish missing evidence from absence. In a light run, the brief also names the skipped frameworks (§ Light run): they are intentional, not coverage gaps. It also lists the light run's self-answers, each with its decider label, for the Assumptions Log. When chunk 24's Assumptions Log has rows whose Basis is a `Light run:` label, a later full run's brief carries those rows forward, and the reviewer appends `; listed in full run <date>` to the Basis of each one with no such mark yet (§ Light run, A later full run). With no such rows, the brief is as before. On a revisit, the brief carries chunk 24 forward (§ Revisit run, step 5). For each finding, follow the schema in `chunks/24-open-items-and-assumptions-log.md`: Where, Type, Concern, Options (≥2 with tradeoffs), **Recommended Answer** (the concrete resolution, ready to apply), **Why** (REQUIRED - the reason that option wins: the evidence behind it and the tradeoff accepted; never empty), Status: Open. Also fill the chunk's Assumptions Log (every material assumption with its basis and the risk if wrong). The reviewer has no authoring memory, so the brief lists the material assumptions the authoring pass made, each with its chunk and basis; the reviewer logs them and adds the implicit ones it finds. Write to the Open Items log (`24-…`, which is the reviewer's own output - do not flag 23 or 24 as "missing"). If it returns zero findings, re-dispatch with stronger adversarial framing, at most twice. Brief every pass to name the areas it checked if it finds nothing, and tell the third pass it is the last: if it also finds nothing, it writes `None: three reviewer passes found no issue` as its Open Items section. After that third zero-finding pass, the main context records the three passes and the areas each checked in chunk 24's Reviewer Notes (the only text the main context adds to chunk 24), and the step 7 inventory names the zero-finding result.

---

## Output conventions

- Project slug: kebab-case from the project name.
- Chunked folder: `./pre-brd-[project-slug]/`; filenames `NN-short-title.md`.
- Combined: `./PRE-BRD-[ProjectName]-v1.1.md`. Excel: `./PRE-BRD-[ProjectName]-v1.1.xlsx`. The `v1.1` is the template's version (§ Versions).
- Encoding UTF-8, LF. Tables are pipe-tables, no hard wrap.
- No em dashes in any output; use hyphens or restructure (see principle 9).
- No duplicated content across chunks; cross-reference shared facts with a link (see principle 8).

## Things this skill never does

- Never emits Excel from the argument or before the user approves the Markdown, and never after a light run or by an answer policy (§ Light run, § Answer policy).
- Never overwrites guidance or READ-ONLY sample cells, or hardcodes a value where the workbook has a formula.
- Never invents market figures without a source - unverifiable → `[NEEDS CLARIFICATION]`.
- Never modifies the embedded `chunks/*.md` or `reference/PRE-BRD-v1.1.xlsx` during a run.
- Never silently drops a framework; an empty framework keeps its heading with a flagged note (a light run's skipped framework follows § Light run).
- Never edits a frozen copy in `history/`, or uses one as a source (§ Versions).

## Status board

The chain skills hand work to each other through one shared file, the status board, and `tutorialize-unifier` reads it for context. Every skill that carries this section follows the same rules below, word for word.

- **File:** `unifier-status.md` in the project root, the folder that holds the hop folders (`./pre-brd-*`, `./brd-*`, `./pre-sdd-*`, `./sdd-*`, `./lld-*`). The first chain skill that runs creates it from the template below. Nobody deletes it.
- **Template:**

```markdown
# Unifier status board

Run mode: solo

## Employees

| Employee | Team | Skill | Folder | State | Version | Updated (UTC) | Next step | Waiting on |
|---|---|---|---|---|---|---|---|---|
| Business development | Product Management & Business Development | pre-brd-unifier | - | Not started | - | - | - | - |
| Product manager | Product Management & Business Development | brd-unifier | - | Not started | - | - | - | - |
| Business owner | CoE (Center of Excellence) | business-reviewer-unifier | - | Not started | - | - | - | - |
| E2E Architect | Software Development & Delivery | pre-sdd-unifier | - | Not started | - | - | - | - |
| Software Architect | Software Development & Delivery | sdd-unifier | - | Not started | - | - | - | - |
| Tech Lead | Software Development & Delivery | lld-unifier | - | Not started | - | - | - | - |
| Developer / software engineer | Software Development & Delivery | impl-unifier | - | Not started | - | - | - | - |

## Handoff requests

| ID | From | To | Request | Why | Raised (UTC) | State | Closed (UTC) | Link |
|---|---|---|---|---|---|---|---|---|
```

- **Times and text:** every time on the board is UTC. `Updated (UTC)`, `Raised (UTC)`, and `Closed (UTC)` use `YYYY-MM-DD HH:MM`. A cell with no value holds `-`. The board uses no em dash and no en dash.
- **Run mode:** the header line reads `Run mode: solo` or `Run mode: team`.
  - The skill that creates the board writes `solo`, unless its instructions say the project is run by a team.
  - Only the user changes it.
  - In `team` mode a hop never starts another skill. At a handoff it raises the request and stops, which keeps one owner per folder. The request waits for that employee.
  - In `solo` mode a hop offers to start the next skill in the same session. When the user accepts "now" and the runtime can start it (Claude Code can), the next skill starts in the same session. When the runtime cannot, the request waits for that employee. On "later", the raiser sets the request State to `Later` (Handoff requests table, below).
- **Employees table:** one row per employee, with the columns Employee, Team, Skill, Folder, State, Version, Updated (UTC), Next step, and Waiting on.
  - The board starts with a row for every current employee, marked `Not started`. A future employee adds its own row.
  - A skill writes only its own row, the one whose Skill cell names it.
  - The State cell holds one of: `Not started`; `In progress: <step>`; `Waiting on: <employee> (<request ID>)`; `Ready for handoff`; `Done v<X.Y>`; `Stale: <reason>`.
  - The Folder cell holds the path of the skill's output folder once that folder exists, and `-` until then.
  - The Waiting on cell holds `<employee> (HR-NNN)` for each pending request (`Open`, `Later`, or `Accepted`) whose answer this skill waits on to go on, separated by `; `, or `-` when it waits on none.
- **Handoff requests table:** one row per request, with the columns ID (`HR-NNN`), From, To, Request, Why, Raised (UTC), State, Closed (UTC), and Link.
  - The State cell holds one of: `Open`, `Later`, `Accepted`, `Done`, `Declined`.
  - The skill that raises a request writes its row, with State `Open`, or `Later` when the user chose later at the handoff offer, and owns every cell of it but State and Closed (UTC). On State, the raiser sets only `Open` or `Later`, and only on its own request while it reads `Open` or `Later`. The receiving skill alone sets `Accepted` when it takes the request (still pending: taken, not finished), then `Done`, or `Declined` when it declines it, with Closed (UTC), at the stop where it finishes it.
  - One request per blocker: before raising a request, the raiser looks for its own request to the same receiver about the same thing that is still `Open`, `Later`, or `Accepted`. When one exists, it raises no new request: it updates that request's Why, its Request wording when the blocker changed, and its own row's Waiting on cell, and uses that request at this stop.
  - When the user answers "later" at a handoff offer, the raiser itself sets State `Later` on the request it raised or reused at that stop; an `Accepted` request stays `Accepted`. A later run that offers again may move its own request from `Later` back to `Open`, for example when the user answers "now".
  - A new request takes the next number after the highest ID on the board. IDs are never reused or renumbered.
- **When a skill uses the board:**
  - At the start of every run it reads the board: its own row, the pending requests (`Open`, `Later`, or `Accepted`) addressed to it and the ones it raised, and the upstream states.
  - At every stop (a part checkpoint, a gate stop, a handoff, or a wait) it updates its own row.
  - At its handoff points it raises requests, or reuses its own pending one (Handoff requests table).
- **Concurrency:** there is no lock. Re-read the board just before writing, change only the cells you own, and keep the line structure (one table row per line, the column order) and the file's line endings. The accepted risk is two agents writing at the same instant.
- **Resuming inside a hop** still uses the skill's own master. The board's Next step points to it.
- **Writers outside the project root:**
  - `impl-unifier` runs in the code repo. It writes its row through the docs root its `tracking/config.md` records. When that path is unreachable, it skips the board update and says so in a note.
  - `tutorialize-unifier` only reads the board and has no row.

## Reference files

- `modes.md` - chunks vs combined + conversion.
- `transform-detection.md` - generate vs transform.
- `pre-brd-and-brd-mapping.md` - the map between a BRD and the frameworks, in both directions; shared with `brd-unifier`. A pre-BRD built from a BRD uses § BRD to pre-BRD.
- `frameworks.md` - fill contract, classification, formula catalog, Tier-5 propagation.
- `research-orchestration.md` - multi-agent research playbook.
- `xlsx-export.md` - payload schema and the on-demand export procedure.
