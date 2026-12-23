# Pre-BRD Unifier

Version 1.1 (2026-12-23).

The discovery and validation layer of the Product Documentation Skill Suite: it answers "is this worth building?", usually before any requirements are written (stage 1, Discovery), and sometimes later, from an existing BRD. It is optional: a BRD can start without it, from a SoW, a brief, or an old BRD. It acts as the Business development (Product Management & Business Development) employee. The chain runs pre-BRD, then BRD, then Pre-SDD, then SDD: a G3-signed Pre-SDD is required for every new SDD built from BRDs (`sdd-unifier` step 2a). See the repo-root `README.md` for the full lifecycle.

Guide documents (English Word and deck, two sample designs): [guides/](guides/).

---

## What

`pre-brd-unifier` generates, transforms, or reformats a pre-BRD: 22 analysis and market-study frameworks across five tiers, ending in a mechanical go/no-go Executive Summary Scoreboard (chunk 22) followed by an independent Investor Assessment (chunk 23) and a reviewer-authored Open Items and Assumptions Log (chunk 24). It performs the analysis (market sizing, competitor scan, macro, competitive, and internal factors) through multi-agent web research, rather than only templating it.

The five tiers:

| Tier | Chunks | Frameworks |
| ---- | ------ | ---------- |
| 1. Idea definition | 01-05 | Concept Sheet, Product Charter, Lean Canvas, Value Proposition Canvas, Empathy Map |
| 2. Market and competition | 06-12 | Market Comparison, Market Sizing, PESTLE, Porter's Five Forces, EFAS, IFAS, SWOT |
| 3. Prioritization | 13-15 | RICE, MoSCoW, OKRs |
| 4. Strategy and planning | 16-21 | BCG Matrix, Ansoff Matrix, VRIO, Product Strategy Canvas, Product Lifecycle, Roadmap, Project Plan and Go-To-Market |
| 5. Synthesis | 22 | Executive Summary Scoreboard with composite score and go/no-go thresholds |

Output is Markdown, either as a chunked folder (the default) or one combined file. A styled `.xlsx` export is produced only on explicit request, after the user approves the Markdown.

## Why

Most idea docs are static templates filled from intuition. This skill exists to make the discovery layer sourced, computed, and challenged:

- **Research is sourced, never guessed.** Six parallel research agents (one per chunk 06-11) gather market data, and every figure carries a source. Unverifiable values become `[NEEDS CLARIFICATION: <question>]`, never invented numbers. Competitor features use Available / Not available / Unverified with evidence or a live source-gap question; only confirmed capabilities support coverage counts.
- **Compute, do not hardcode.** RICE, TAM/SAM/SOM (with a top-down vs bottom-up cross-check), EFAS/IFAS weighted scores, Porter's averages, and the Tier-5 composite all come from stated formulas in `frameworks.md`. Scoreboard signals use decimal half-up to one decimal before weighting; the composite uses two decimals.
- **Two independent verdicts.** The mechanical Scoreboard (22) is checked by a skeptical investor agent (23) that scores seven aspects, computes a weighted composite, and must reconcile its Go/No-Go with the Scoreboard using each engine's own scale, thresholds and evidence. Enterprise and internal initiatives get a business-case lens instead of a venture lens.
- **Adversarial review built in.** A cleared-context reviewer reviews chunks 01-23, hunting unsourced numbers, cross-chunk figure inconsistencies, and weak go/no-go logic. Zero findings triggers up to two re-dispatches with stronger framing.
- **Coherent synthesis.** The Scoreboard scores its five signals from tier 2 only (07, 09, 10, 11), each affected signal retains its live source questions and a provisional composite names those signals once, chunks 22 and 23 never contradict chunks 01-21, and shared facts (UVP, revenue levers, target segment) are stated once in their home chunk and cross-referenced elsewhere, never restated.
- **Excel on approval only.** The export clones the embedded reference workbook (styling, sample columns, and its 77 formula cells) and writes Answer cells only, per a whitelisted cell map.

## How

### Usage

```text
pre-brd-unifier [chunks|combined] [light]
```

| Argument | Action |
| -------- | ------ |
| `chunks` | CHUNKS mode: `./pre-brd-[project-slug]/` with `00-pre-brd-master.md` as the index plus `NN-*.md` per framework. |
| `combined` | COMBINED mode: one `./PRE-BRD-[ProjectName]-v1.1.md` with a table of contents. |
| `light` | A light run: fewer frameworks and research agents, no Excel export, and questions it answers itself (`SKILL.md` § Light run). It combines with `chunks` or `combined` in any order; "light run" and "light-work" count too. |
| (empty) | Interactive prompt for the output format; chunks is the default. |

Excel is not a mode. Say "export to Excel" after approving the Markdown to run the on-demand export in `xlsx-export.md`.

A request can also set an answer policy (for example "answer policy: accept the recommended option"); what it may answer is in `SKILL.md` § Answer policy.

A light run fills frameworks 01, 02, 06, 07, 09, 10, 11, 12, 14, and 22 (plus 03 and 21 for a phase-based request), with research agents for 06, 07, 09, 10, and 11 only; the investor and reviewer passes still run. It does not ask the intake questions, and it answers the output-mode, intent, and lens questions itself: from a fact in the sources first, then an answer you gave earlier, then the recommended option or default. Clarification markers are answered the same way. A fact only you or a provider can give (a business figure, a legal basis, a brand color, a missing intake fact) is never invented: it stays a marker, and the final inventory lists it under "Facts only you can give". Each self-answer is recorded as `Light run: <source|earlier answer|recommended option> (<date>)`. The step 7 stop, and your decision on a Conditional or No-Go verdict, stay as in a full run. A later full run on a pre-BRD a light run built (its chunk 24 Assumptions Log has rows whose basis is a `Light run:` label) fills what light skipped, keeps light's answers, and lists them once for your review; each listed row is marked `listed in full run <date>`, so a later full run does not list it again. A pre-BRD built light before those rows existed has none, and full runs treat it as before.

Invocation prefix depends on the agent: `/pre-brd-unifier chunks` in Claude Code, `$pre-brd-unifier chunks` in Codex, `/skill:pre-brd-unifier chunks` in Kimi Code. Or describe the task in plain words ("validate this idea with a pre-BRD") and the agent picks the skill from its description.

### The workflow

1. **Resolve output mode and intent.** Chunks vs combined from the argument or prompt; generate vs transform per `transform-detection.md` (a source document, an existing BRD included, means transform; an idea alone means generate). A BRD maps to the frameworks per `pre-brd-and-brd-mapping.md` § BRD to pre-BRD, the row-for-row reverse of the table the BRD skill uses.
2. **Intake.** At most four questions, skipping anything already in context: product idea, target segment, geography and market footprint, currency and hard constraints.
3. **Research fan-out.** Six parallel research subagents, one per chunk 06-11, each returning structured sourced data for its chunk only, per `research-orchestration.md`. Tiers 1, 3, and 4 are authored from intake; SWOT (12) and the Scoreboard (22) are derived in synthesis.
4. **Fill the 22 frameworks.** Tier by tier from the research bundle, using `chunks/*.md` as authoritative skeletons. Answer cells only; guidance stays read-only; gaps are flagged with `[NEEDS CLARIFICATION: ...]`.
5. **Investor assessment pass.** A dedicated skeptical-investor agent reads chunks 01-22 and authors chunk 23: seven aspects scored out of 10 with cited rationales, a computed weighted composite, and a decisive Go/No-Go reconciled with the Scoreboard.
6. **Reviewer pass.** A cleared-context reviewer reviews chunks 01-23 and writes chunk 24: findings with Where, Type, Concern, Options, a concrete Recommended Answer, a mandatory Why, and the Assumptions Log.
   - **Step 6a. Check the traceability map.** When the project has `traceability-map.md`, the skill reads it before presenting. The pre-BRD owns no column, so a missing or wrong row it relies on becomes a handoff request to that column's owner.
7. **Present and stop.** The Markdown deliverable with an inventory: chunks, clarification count, open-items count, source count, and the investor verdict, plus, when they apply, a light run's skipped frameworks, a zero-finding review, and an answer policy's answers. Verify live uncertainty propagation and first-use markers for unanswered reserved intake values, including brand color; report live occurrences separately from unique questions and exclude examples/skip notes. It then names the next hop, BRD (Product manager), and raises the handoff request `Hand-off: pre-BRD <slug> is ready` on the status board (`SKILL.md` § Status board); on a Conditional or No-Go verdict it waits for the owner's decision first. A pre-BRD built from an existing BRD adds `(derived from BRD <KEY> v<X.Y>)` to that request and raises it on any verdict: `brd-unifier` then updates the BRD with the changes you accept, and never writes it again. No Excel yet. When the owner decides on a Conditional or No-Go verdict, the decision goes in chunk 23 and the files are frozen in `history/v<X.Y>/`. A later revisit answers open items and markers, re-scores 22 and 23, and makes the next version.
8. **Export on approval.** Only on explicit request, run the `.xlsx` export per `xlsx-export.md`.

### Outputs

- CHUNKS: `./pre-brd-[project-slug]/` containing `00-pre-brd-master.md` plus chunks `01-*.md` through `24-*.md`.
- COMBINED: `./PRE-BRD-[ProjectName]-v1.1.md` with a table of contents.
- On approval only: `./PRE-BRD-[ProjectName]-v1.1.xlsx`, cloned from the reference workbook.
- Status board: `unifier-status.md` in the project root, shared by every chain skill. This skill writes only its own row (Business development) and its handoff request (`SKILL.md` § Status board).
- Feeds into the BRD: a validated pre-BRD supplies the problem statement, target users, market context, and prioritized scope for `brd-unifier` (stage 2, Requirements).

### Reference files

| File | Contents |
| ---- | -------- |
| `SKILL.md` | The skill itself: arguments, the workflow steps (1 to 8), principles, light run, answer policy, the investor and reviewer passes, output conventions, and the Status board |
| `modes.md` | Chunks vs combined output modes and cross-mode conversion |
| `transform-detection.md` | Generate vs transform intent detection and transform procedure |
| `pre-brd-and-brd-mapping.md` | The map between a BRD and the frameworks in both directions: one table per direction, with the same rows. Shared byte for byte with `brd-unifier` |
| `frameworks.md` | Fill contract, framework classification, formula catalog, Tier-5 propagation |
| `research-orchestration.md` | Multi-agent research playbook: six per-chunk agents, source rules, reconciliation |
| `xlsx-export.md` | Payload schema and the on-demand Excel export procedure |
| `chunks/` | The 25 authoritative section skeletons (`00` master index, `01`-`24`) |
| `reference/` | `PRE-BRD-v1.1.xlsx` (styling and formula source) and `cell-map.json` (writable-cell whitelist) |
| `scripts/` | `export_xlsx.py` export engine, `discover_cells.py`, and tests |
