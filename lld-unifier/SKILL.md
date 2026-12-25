---
name: lld-unifier
description: >-
  Generate, transform, or reformat a Low-Level Design (LLD) into the user's standard template. Use
  when asked to create, draft, write, build, or unify an LLD, low-level design, implementation
  design, detailed design, or service design. Three directions, always asked first: from-sdd
  (design before code exists), from-code (reverse-engineer an LLD from a codebase), and hybrid
  (compare an SDD with the code and mark drift). Traces every BRD use case from the SDD's §7.3 to
  its workflow, routes and screens, UAT/BAT test cases, e2e specs, and runtime use_case attribute,
  with keyed IDs (REFUNDS/UC-04). Also owns the Specs section (Mission, Tech Stack, Roadmap,
  Project Type) used as input for speckit /constitution. Also use to write or refresh the LLD's
  implementation deck brief. Arguments: [chunks|combined] [parts|whole] [light], default chunks
  in three parts (with checkpoints). Output is Markdown only.
---

# LLD Unifier

Author, transform, and unify Low-Level Design Documents (LLDs) into the user's standardised template. This skill encapsulates the full LLD section structure and the per-service implementation chunk convention. It also holds the chunking model, the bidirectional input handling (from-code reverse engineering, from-sdd forward design, hybrid drift detection), the design-pattern rationale model, and the inline-Mermaid-first diagram policy.

You act as the Tech Lead (Software Development & Delivery).

The embedded templates in this skill folder are the authoritative source: `TEMPLATE-COMBINED.md` for the single-file layout and `chunks/*.md` for the chunked layout.

This skill is the **fifth stage** of the user's documentation chain:

```
SoW → BRD (brd-unifier) → Pre-SDD (pre-sdd-unifier) → SDD (sdd-unifier) → LLD (lld-unifier) → implementation
```

It is the bridge from architectural intent to executable code. An AI implementer (or human developer) is meant to use the LLD it produces directly to write the source code.

---

## Running outside Claude Code

This skill follows the Agent Skills format and also runs in Codex, Kimi Code, and other compatible agents. Where the text names a Claude Code tool or file, use the equivalent below. In Claude Code, follow the text as written.

| Written as | Outside Claude Code |
|---|---|
| `CLAUDE.md` defaults | The project instruction file (`AGENTS.md`, or `CLAUDE.md` if present). If neither states a default, use the defaults this skill states and flag the gap. A sub-agent honours only the rules in that named file and ignores other loaded instructions. |
| `Agent` tool with a `subagent_type` | Start a sub-agent with a fresh context if the runtime supports it. Otherwise run the step yourself as a separate pass: re-read the files from disk, set aside your drafting reasoning, and follow the same brief. For a named agent (for example `general-purpose` or a `plugin:agent` name), take on the role its brief describes. |
| `AskUserQuestion` (and `ToolSearch` to load it) | Ask in chat: numbered questions, each with options, tradeoffs, and your recommendation first. Wait for the answer before continuing. |
| Miro MCP | Use only if a Miro tool is available; otherwise follow this skill's rule for when Miro is unavailable. |
| Invoking this skill | Claude Code: `/<skill-name> <args>`. Codex: `$<skill-name> <args>`. Kimi Code: `/skill:<skill-name> <args>`. |

Paths in this file are relative to the skill folder.

**Delta apply (the skill is not installed).** A session where this skill is not installed can still apply an update to an existing LLD. It never edits the LLD "in its format" by hand. The minimal path:

1. Read this file by its absolute path (`<skills root>/lld-unifier/SKILL.md`), then only the files that the fitting step 9 row and the steps it runs name, from that same folder.
2. Read the LLD's master, chunk 00, chunk 18 and `decision-log.md`, then run the step 9 row that fits the request, as a targeted update.
3. Run the delta review (step 7, On an update), and the application check when answers were applied. Neither is optional. With no sub-agent, run each as a separate pass, as the `Agent` row above says.
4. Run the acceptance loop (step 7a), the documents chain (step 7b), and the handoff (step 8).

The update's Changes Log row carries the review stamp (chunk 00, Changes Log comment). When the delta review could not run, the row reads `Review: not run`, and the next update replays it (step 7, On an update).

---

## Argument parsing: do this first

The skill is invoked with up to three optional arguments, in any order: `lld-unifier [chunks|combined] [parts|whole] [light]`. Match each argument by its value:

- `chunks` / `combined` set the **output mode**.
- `parts` (with checkpoints) / `whole` set the **generation option** (§ Generation option).
- `light` asks for a light run (§ Light run).

Any of them can be left out.

| Argument received | Meaning | Action |
|---|---|---|
| `chunks` (or empty / Enter / `y` / `yes` / `default`) | Produce multi-file chunked output | Proceed with CHUNKS mode (the default). |
| `combined` (or `c` / `single` / `one file` / `merged`) | Produce a single consolidated `.md` file | Proceed with COMBINED mode. |
| `parts` (or nothing) | Parts (with checkpoints): write the LLD in three parts, with a stop after parts 1 and 2 | Proceed per § Generation option. It does not set the output mode. |
| `whole` | Write chunks 00-18 in one run | Proceed per § Generation option. It does not set the output mode. |
| `light` (the words "light run" or "light-work" in the request count as it) | Run the light set | Proceed per § Light run. It does not set the output mode. |
| Anything else (not `chunks`, `combined`, `parts`, `whole`, or `light`) | Unrecognised | Re-prompt once with the same question. If still unclear, default to CHUNKS and note the fallback in the handoff summary. |

**Important:** the arguments control only the *output mode* (chunks vs combined), the generation option (parts vs whole), and the light run. The *direction* (from-code / from-sdd / hybrid) is asked separately (see step 2 of the workflow below).

### Interactive mode prompt (when no arg passed)

**CHUNKS is the default.** Ask one question, accept Enter / empty / "y" as confirmation:

> **Output format?** [chunks / combined] - default `chunks` (press Enter to accept).
>
> - **`chunks`** (default): multi-file layout; one `.md` per template section grouping. Matches the embedded `chunks/*.md` skeleton.
> - **`combined`**: single monolithic `.md` file matching `TEMPLATE-COMBINED.md`.

Interpretation rules:

- Empty / Enter / `""` / `y` / `yes` / `chunks` / `default` → **CHUNKS mode**.
- `combined` / `c` / `single` / `one file` / `merged` → **COMBINED mode**.
- Anything else → re-prompt once; if still unclear, default to CHUNKS and note the fallback.

Under an answer policy, the policy answers this prompt with `chunks` (step 7a, Answer policy). A light run answers it the same way (§ Light run).

If the user has already implied a mode ("give me the full LLD as one file" → `combined`; "split it into chunks" → `chunks`), do NOT ask: proceed with the implied mode and confirm in one short line. An existing LLD implies its own mode. A request on an existing `lld-[project-slug]/` folder or `LLD-*.md` file (an update, a refresh, or a re-run) keeps that mode without asking and says so in the same short line. Only an explicit merge or split (step 9) changes it. A folder that holds only `decision-log.md` is not a chunked LLD (a combined LLD keeps its decision log there). For such a folder, the `LLD-*.md` file next to it sets the mode.

### Light run (`light`)

Without `light`, the run is a full run and nothing in this section applies, except the part headed "A later full run on a light-built LLD", only on an LLD a light run built, and the bullet on a light-built SDD, which step 3b repeats. A light run changes only this:

- **Operations and performance detail.** The implementation detail beyond the SDD is written as `> TODO: light-work run - detail before release`, indexed in chunk 15 (`confidence-rules.md` § Index-of-flags requirement). This applies to these sub-sections (the same sub-sections in combined mode):
  - `10-operations.md` § 13.6 Dashboards and § 13.8 Runbook Procedures;
  - `12-performance.md` § 15.2 Caching Strategy, § 15.4 Bulkhead & Concurrency, and § 15.5 Peak Scenarios.

  What the SDD states in these sub-sections is linked, not restated. In a light run this wins over the `sdd-to-lld.md` rules that carry SDD content into them (§ Field mapping table, § LLD-only sections).
- **Still written.** The derived views this skill mandates (principle 13): 10 § 13.1 Configuration, § 13.7 Alerts, and the 12 § 15.1 SLO rows. Also written in full: 03 § 6.2a, the 04 § 7.3 Outcomes tables, 05 § 8.6, 08 § 11.4, 09 § 12.6a, 10 § 13.1a, 12 § 15.4a to § 15.4c (they are not part of § 15.4 above), 13 § 16.9, and 14 § 17.3a to § 17.3c and § 17.10. The reviewer checks them in full.
- **Reviews.** Both review passes stay (step 7): the full or delta review, and the application check. The reviewer brief says the light-work flags are intentional, not coverage gaps.
- **Handoff.** The flag count (step 8) gives the light-work flags apart from the other `> TODO:` flags.
- **No chunk 19.** The implementation deck brief is not written or refreshed. A request for it gets one line: the deck brief is skipped in a light run. A request made while a light build is unfinished (between its parts) belongs to that light run. A request after the build is a new request and follows step 7c. Its state still follows step 7c item 5 (a `Stale` mark is a status mark, not a write).
- **Parts.** The three parts still exist, and the master records them. In `parts`, `light` given for a first build holds for all three parts. The master's **Generation:** line records it (`parts, light`; a light first build in `whole` writes `whole, light`), and a resume reads it there. A build whose Generation line holds `light` but whose decision log has no `Light run` entry was started before this section existed: a resume keeps its light cuts, and it asks and stops as before. A COMBINED-mode LLD has no master: its light build is read from the `Light run` entry of the decision log's Delegation history (below).
- **No stops.** A light run passes every stop of its own: the part checkpoints after parts 1 and 2 (the part summary is still shown, and the next part starts in the same turn, as if the user said continue), and the "Continue with part N?" question of a resume (`parts-mode.md` § The checkpoint, § Resuming).
- **Questions answer themselves.** Each question the run would ask takes, in this order: (a) a fact in the sources or the project files; (b) an answer already given (a record, principle 17: the decision log, the SDD and its decision log, an earlier run); (c) the question's recommended option or stated default. This covers:
  - the output-format prompt: `chunks` (an existing LLD keeps its own mode, as always);
  - the direction question (step 2): the default the prompt suggests, as the Project Type override in `transform-detection.md` § The mandatory prompt adjusts it, or on an existing LLD the recorded Direction. At the Brownfield friction prompt it takes the stated default and the handoff carries the friction;
  - the Project Type (step 3a), when a record or a source states it;
  - the stack approval (step 3a): Approve all, with the limits an answer policy has (step 7a, Answer policy): it never changes or overrides a row, never supplies a stack, and never adopts a reserved dependency or confirms a `Proposed in SDD §6` row. Those rows stay proposals, each with its route;
  - the refresh offer of step 3c: taken as accepted (the recommended option), as one update. It is not silent: the handoff names it, with what it refreshed;
  - the Roadmap grouping of step 6b, when it would be asked: the grouping the run recommends;
  - the acceptance loop (step 7a): an item a record decides closes as Records first says; any other item takes its Recommended Answer. The limits of the answer policy's "It never answers" list bind the light run too, with the exceptions in this section.

  The handoff's offers (step 8: the one-time offers and the next-hop offer) stay offers. A light run neither takes nor declines them, and records no decline.
- **What stays with the user.** A light run does not answer these. It goes on without them where it can, and lists each one in the handoff:
  - A fact only a person or a provider can give (an intake fact, a figure, a provider limit, a legal basis, a business number, a brand color), by the test of step 7a, Answer policy. Its flag or `Open` item stays as the skill already handles it, and the handoff lists it under **Facts only you can give**. An intake fact the run cannot start without (the project name, a source path that neither the request nor a record gives) is asked, as step 3 says.
  - A Recommended Answer that makes a decision the user's standing instructions reserve for the user (for example adopting a new dependency), or that sets a business rule a source rules out: the item stays `Open`.
  - A question that names a disagreement (principle 17): the direction prompt that names a record and the request is asked; a Project Type question that names two records, or one with no record and no source fact, is asked (step 3a); an item whose Recommended Answer differs from a record takes the record (b before c). A later run's stack question on an override whose SDD §6 row changed (step 3a, item 8) is not asked: the override stays as it is, and the handoff lists it for the user.
  - An item an application check raised, unless its Recommended Answer fixes a defect in the applied text and makes no new design choice (step 7a, Answer policy).
- **Records.** Each answer the run gives is recorded where that decision is recorded today (the stack approval record, the Clarification register, the Resolution Log row), with the decider written `Light run: <source|earlier answer|recommended option> (<date>)` (in a Resolution Log row, its Outcome ends with `Decided by Light run: <...> (<date>)`). A content chunk never carries the decider (principle 16). The first answer also writes one `Light run` entry in the decision log's Delegation history: the date, what the run answered for the user, and what it left to the user. The direction and the output mode the run chose are named in the handoff with the same label.
- **A light-built SDD.** The parent SDD may itself be light-built (its master's Generation line has `light`, or its E2E gate line reads `Light run - e2e gate not checked`). A light LLD builds on it. It does not stop a full LLD either, as today: like a `Locked` or `Stale` gate, its state is named in 16 § 19.1 and the handoff (step 3b).
- **Documents chain.** A hop of step 7b is a run of another skill. It keeps its own stops and asks, as today: a light LLD run does not make it light.
- **A later full run on a light-built LLD.** This part applies only when the decision log's Delegation history has a `Light run` entry (only a light run under this section writes one), that entry has no `Full rules restored` line, and the run is not light. An LLD with `light` on its Generation line but no `Light run` entry was built light before this section existed: a full run treats it exactly as before, and nothing below applies. The full rules return in the first such run that changes LLD content (not a pure merge or split):
  - The direction question is asked, as on every full run (principle 3). Its default is the recorded Direction.
  - The stack approval is not asked again: the rows the light run approved stay approved (principle 17), with the same limits as above. The first full run lists them once in its handoff for the user's review, with the offer to change them (step 9, "change the stack").
  - The light-work flags are detailed in that run's update: the sub-sections of the cuts above are written as a full run writes them, the flags leave chunk 15, and the Changes Log row lists the chunks (10, 12, 15). The reviewer brief no longer says the flags are intentional.
  - The answers the light run took stay. The first full run lists them once in its handoff, with their `Light run:` decider, for the user's review. It then adds `Full rules restored: <date>, LLD v<X.X>` to the `Light run` entry, so a later run neither lists them nor details anything again.

### Generation option: `parts` (with checkpoints, default) or `whole`

| Argument received | Meaning | Action |
|---|---|---|
| `parts` (with checkpoints), or nothing | Write the LLD in three parts and stop for the user's review after parts 1 and 2 (a light run passes the stops: § Light run) | **Default in CHUNKS mode, for a first build.** Part 1 = chunks 00 to 03a, part 2 = the `04-implementation/` files and 05 to 08, part 3 = 09 to 17 and the review (chunk 18). See `parts-mode.md`. |
| `whole` | Write chunks 00-18 in one run (one-shot) | Use when asked for, always in COMBINED mode, always for pure conversions (merge, re-chunk), and for every request on an existing LLD (an update, a refresh, a regeneration). |

- Never ask which one. In CHUNKS mode, with nothing said, use `parts` and say so in one line before starting: "Generation: parts (default). Say 'whole' to get everything in one go."
- Words count as the argument: "all at once", "in one go", "one shot" mean `whole`; "part by part", "step by step" mean `parts`.
- `combined parts` is not available. Say so in one line and continue in `whole`.
- Chunk 19 (the implementation deck brief) is outside both options: it is written only on request, once chunk 18 is cleared (step 7c).

---

## Core principles

1. **Templates are authoritative.** `TEMPLATE-COMBINED.md` and the files under `chunks/` define the section order, naming, and structure. Section headings are never silently renamed.
2. **Markdown only.** No `.docx`, `.pdf`, `.html` unless the user explicitly asks.
3. **Direction is always asked.** The direction (from-code / from-sdd / hybrid) is never silently inferred. The prompt is in step 2; `transform-detection.md` has the acceptable answers and the resolution rules (a resume of a `parts` build excepted: the build asked it when it started, step 1). A light run answers it itself and names the answer in the handoff (§ Light run).
4. **Bidirectional by design.** The same template fits whether the LLD is reverse-engineered from code (`from-code`), forward-designed from an SDD/BRD (`from-sdd`), or unified across both (`hybrid`).
5. **Implementation-ready.** The load-bearing chunk is `04-implementation/<service>.md`. Every per-service file must contain enough detail (class signatures, method-level pseudocode, design patterns with rationale, workflow steps) for an AI implementer to scaffold code without further questions.
6. **Design patterns are first-class.** Every applied pattern carries: name, triggering CLAUDE.md rule, roles played by classes/methods, one-line rationale, Mermaid class diagram, pseudocode skeleton. See `pattern-rules.md`.
7. **Diagrams are inline Mermaid by default.** Sequence, state, ERD, class, and pattern diagrams render inline, each followed by a 1-2 sentence prose **Summary** so the chunk reads without a renderer. Miro links are an optional `> Miro: <url>` slot for whiteboard-richer visuals. See `mermaid-diagrams.md`.
8. **Confidence is tiered, not binary.** High-confidence inference: emit clean. Medium: emit + `> Confirm:` flag. Low: emit + `> TODO: <best-guess> - verify`. All flags indexed in `15-open-questions.md`. See `confidence-rules.md`.
9. **Drift is a feature, not a flaw.** In hybrid direction, divergences between SDD intent and code reality are explicitly marked with `⚠ drift` and a `> Drift note:` block. See `hybrid-drift.md`.
10. **Apply the confirmed stack and rules; a default is a proposal.** A stack value or a design rule is final in any of these cases: SDD §6 (or the SDD section that sets it) confirms it, the project instruction file states it, or, for a stack row, the stack approval of step 3a approves it. The defaults below fill only what no source states, and each one is a proposal until then. A stack default joins the step 3a approval as a **Proposed** row. A design rule no source states is applied with its gap flagged (`pattern-rules.md` § How patterns appear in the LLD). The defaults: Java 21 / Spring Boot 3.5+, PostgreSQL 17+, UUIDv7, Kafka, Keycloak, microservices-first, Angular 17+ standalone, constructor injection, records for DTOs, `RestClient` for synchronous HTTP calls (`WebClient` for reactive or non-blocking ones, never `RestTemplate` in new code), idempotency on every write endpoint a client may retry and on every consumer, with money writes stricter (`pattern-rules.md` § Idempotency), outbox for side effects that must follow a state change, sagas for cross-service flows, Resilience4j, RFC 9457 errors. The SDD's architecture style, recorded in its ADR-01, wins over the microservices-first default: a modular monolith keeps its modules, in-process ports, and in-process events. These are the user's standing technical defaults.
11. **Chunks are semantic, not size-based.** Never split by line count.
12. **Flag gaps explicitly.** Where the input doesn't cover something the template requires, use `> Confirm:` (medium-confidence inference) or `> TODO: <best-guess> - verify` (low-confidence inference). Never paper over gaps with plausible-sounding invention.
   Keep provider facts and source proof flagged until evidence arrives. A `Proposed` source dependency remains Proposed in derived stack/configuration rows. A policy may accept its design proposal only within its stated scope. The policy must never imply reserved adoption or verified implementation.
13. **One fact, one home (no duplication).** The LLD references the SDD, never restates it: design-level content is cited by link (reference + delta, full rules in `sdd-to-lld.md` § One fact, one home). Contract *names* (topics, events, `API-NN` contracts and their URIs, roles, permission tokens) match the SDD character-for-character. Contract *bodies* (payload schemas, API contract bodies, role catalogues, SLO targets) are referenced, with only the implementation delta added. Restated content is a review defect (OI Type: Duplication). The exception is a derived view that names its source on every row:
   - §6.2 Deployment Topology;
   - §6.3 Runtime Stack;
   - §6.5 Libraries & Coding Conventions;
   - §8.2 Tables (and the §8.1 ERD of their keys and relationships);
   - the §9.2 endpoint and port blocks;
   - the §9.6 Idempotency and Transaction cells;
   - §12.3 Resilience instances;
   - §13.1 Configuration defaults;
   - §13.7 Alerts;
   - §15 SLO rows.

   An approved stack override is the one §6.3 or §6.5.1 value that differs from its SDD row by design. Its Source cell names its decision-log entry, and it is not drift (step 3a).
14. **Every BRD use case is traced end to end** (from-sdd and hybrid, and from-code when an SDD is given, whenever the SDD derives from brd-unifier BRDs). Each active use case in scope gets one `### KEY/UC-NN: Title` workflow block in its owner's file, with a traceability line citing its BRD heading, SDD §7.3, owner and entry points, UAT/BAT test cases, and the screens and routes that start it. Routes map to the BRD's screens (the ID of their chunk 14 Mockup coverage row, or a screen ID with no row that the BRD text carries). E2e specs are tagged with use case and test case IDs. Entry points carry a `use_case` span and log attribute. `16-references.md` § 19.9 consolidates it all for production-bug triage. Every BRD ID carries the key from the SDD's Source BRDs register. IDs belong to their document: never created, renumbered, or re-titled. Rules: `sdd-to-lld.md` § Use-case traceability.
15. **The documents chain runs in both directions.** A change this LLD makes that its parent SDD (or a source BRD) states otherwise, or must state (a contract, a port's behaviour, an error rule, a table the SDD lists), goes up the chain in the same request. It goes to sdd-unifier, which hands a change to a business rule, a use case's behaviour or another BRD-owned fact on to brd-unifier (step 7b). A change that starts in the SDD or a BRD reaches this LLD top-down through step 3c. This LLD hands it on to impl-unifier (`sync`, and `plan` for new scope) when an implementation tracker tracks it. An open question in 15 §18.4 is for a question still waiting for its owner, never for a decision already taken.
16. **Decision history lives in the decision log, not in the body.** The body states the settled design in plain present tense ("Refund events are published through the transactional outbox"), never the decision narrative ("The user selected option B on...", "OI-04 remains partial", "walked through the stack"). The body is the content chunks and the service files. The Changes Log and the chunk 18 Resolution Log and Reviewer Notes are records (step 7). The decision story (the stack approval and its overrides, the clarification answers, which option was chosen, who decided, when, what was delegated, what was superseded) goes into `decision-log.md`, the companion file in `./lld-[project-slug]/` (structure and rules: the `decision-log.md` reference in this skill folder). A rationale a chunk already has a place for (a pattern's rationale, a Source cell) stays in the chunk. The log links it and never restates it. Compact references to stable IDs (OI-NN, OQ-NN, and a use case as its keyed link) inside design text and table cells are allowed; storytelling is not.
17. **Read the records before asking.** Before any question, read the records that may already answer it: the SDD (§1 Project Type, §6, §8.1 and ADR-01, and its decision log), the project instruction file, this LLD's `decision-log.md`, and the existing LLD. When a decided change from the tracker brought the request (step 9), the records also include its CHG row in the tracker's `tracking/changes.md`. A record is a decision a person or a delegation made: an ADR, a decision log entry, a tracker CHG row's decider quote, or what an earlier run recorded (the Project Type in SDD §1 or in `17-specs.md`, the Direction in `00-metadata.md`). A proposal is not a record: a `Proposed` row, a `> Confirm:` or `> TODO:` flag, and a Recommended Answer nobody accepted set a default at most. A recorded answer is used and named in one short line; it is not asked again. A question is asked only in one of these cases: no record holds the answer, two records disagree, or a record and the request disagree. A question about a disagreement names both sources and what each says, for example: "SDD §1 records Greenfield, but `17-specs.md` § 4 records Brownfield. Which holds?" A record the project does not have is skipped, never requested. Confirmed stack rows are not re-asked. A row stays confirmed on every later run when the project instruction file states it, or when the stack approval record in `decision-log.md` shows it approved. (An Approve all approves every row its table showed, except the rows step 3a item 1 says no path confirms: those stay proposals.) Such a row is asked again only when its records now disagree (step 3a, Later runs). The direction is the one question asked even when a record answers it (principle 3, a resume of a `parts` build excepted): the records set its default. Steps 2, 3, 3a, 3b, 6b, and 7a apply this rule to their own questions. A light run answers its questions from the records first, then the recommended option (§ Light run).
18. **Parts (with checkpoints) by default, with a real stop; one-shot on request.** In CHUNKS mode a first build is written in three parts (00 to 03a, then the `04-implementation/` files and 05 to 08, then 09 to 17 and the review). After parts 1 and 2 the skill shows a short summary, says what to review, and **stops until the user says to continue** (or until an answer policy that names part checkpoints passes the stop: step 7a, Answer policy; a light run passes it too: § Light run). The frame, the stack, and the libraries are agreed before any service file is written; the service files and the contracts are agreed before the cross-cutting chunks and the review. `whole` writes everything in one run. Rules: `parts-mode.md`.
19. **Pre-SDD content reaches this LLD only through the SDD.** A value a Pre-SDD settled (a `PSDD/<ID>` value, a locked number, shape, or hosting target) is read from the SDD section that carries it. The LLD cites that SDD section (`../sdd-[sdd-slug]/NN-....md` § heading), never the `PSDD/<ID>` source. This skill never reads a `pre-sdd-*` folder and never writes into one. A Pre-SDD change reaches this LLD as a new SDD version (step 3c). A disagreement with a Pre-SDD value is an SDD matter raised through step 7b. A `PSDD/<ID>` citation or `pre-sdd-*` link that sits in an SDD cell this LLD restates is not copied: the LLD row's Source cell links the SDD section only.

---

## Workflow

### 1. Resolve output mode

Per the Argument parsing section above. Default is CHUNKS, in `parts`.

**Resume check.** If the target folder already holds a `[project-slug]-lld-master.md` whose Generation Progress shows a part that is `Pending` or `In progress`, this is a resume of a `parts` build. Do not start over, and do not rerun the direction question, the intake, or the stack approval. Say which part is next, then act on what the user asked (`parts-mode.md` § Resuming):

- Start that part only when the request says to go on ("continue", "next part", "part 3").
- If the request is empty, ask "Continue with part N?" and wait (an answer policy that names part checkpoints answers it: step 7a, Answer policy; an unfinished light build, its Generation line reading `parts, light` with a part pending and a `Light run` entry in its decision log, answers it too: § Light run).
- If the request is something else, do that and name the part that is still waiting.

A master with no Generation Progress section, or one that reads `whole` or shows all three parts `Complete`, is a finished LLD: no resume.

### 2. Resolve direction (always ask)

Ask exactly this question:

> **Direction?** [from-code / from-sdd / hybrid]
>
> - **`from-code`**: reverse-engineer an LLD from existing source code (point me at a path). Uses `feature-dev:code-explorer` + `code-documentation:docs-architect`.
> - **`from-sdd`**: forward-design an LLD from an SDD (and BRD if linked). Greenfield, before any code exists.
> - **`hybrid`**: both inputs available and the code is complete. Two-pass: generate the from-sdd view, generate the from-code view, then unify into a single LLD with inline drift markers.

Acceptable shorthands:
- `code` / `from-code` / `reverse` / `1` → from-code.
- `sdd` / `from-sdd` / `design` / `forward` / `greenfield` / `2` → from-sdd.
- `hybrid` / `both` / `drift` / `compare` / `3` → hybrid.

If the user provides only a code path → still ask, but default the prompt to from-code.
If the user provides only an SDD path → still ask, but default the prompt to from-sdd.
If the user provides both → still ask, but default the prompt to hybrid.
If the LLD already exists (an update) → still ask, but default the prompt to the Direction its `00-metadata.md` records (`Mode` in an older LLD, step 9; for `partial`, the default the inputs give).

Read the records for these defaults (principle 17). The question is still asked on every run (principle 3). When the request disagrees with a record, for example a code path given for an LLD whose `00-metadata.md` records `from-sdd`, the defaults above conflict. In that case, the prompt names both sources and asks which holds. Step 3 does not ask the direction a second time. A resume of a `parts` build does not ask it again either: the build asked it when it started (step 1, Resume check).

Under an answer policy, the policy answers this prompt with that default (step 7a, Answer policy), except a prompt that names a disagreement.

In a light run the question answers itself, with the same default and the same exception (§ Light run).

See `transform-detection.md` for the full direction resolution rules, including partial-code handling.

### 3. Intake (short, not a clarification storm)

Ask at most **three** questions before starting (principle 17):

- **Project / system name**: if neither the request nor a record states it (the SDD, or the existing LLD's `00-metadata.md`).
- **Source material**: code path? SDD path? both? Pull from arguments if provided, then from the existing LLD (its `00-metadata.md` names the Related SDD and the Source Code Path). With no SDD path, look in the working folder for an SDD folder or file (the signs are in `transform-detection.md` § Recognising input types). If exactly one match is found, name it in the question as the proposed answer, and never take it silently. With none or several, ask for the path.
- **Direction confirmation**: step 2's question, asked on every run, with a recorded Direction as its default.

For the name and the source material, if an answer is in the conversation or in a record, do not re-ask.

**Other inputs, read when the project has them** (never asked for when it does not):

- **Product sources:** the project's product map (for example a features map) and its UI constitution (`ui-ux-global-constitution.md`). They are compared with the SDD and BRD on every run, a first build included, and a disagreement is never adopted directly (step 3c, Product sources).
- **The tracker's slice plan:** when an implementation tracker has one, the slice order it records (impl-unifier's slice rules say where). It fills the 05 § 8.5 Build unit and 13 § 16.8 Runs from columns, in that order. With no slice plan, those columns link the 17 § 3 Roadmap phase (the comments of those two sections). The slice plan is reached through the path a tracker request's Link gives (a file in the tracker's `tracking/` folder), or a path the user gives. When neither is at hand, or the path cannot be reached, those columns link the Roadmap phase and the handoff says so.

### 3a. Resolve Specs inputs (Project Type + Tech Stack)

The Specs chunk is **owned by this skill** and written after the body (Step 6b). But two of its inputs steer generation and must be resolved NOW:

- **Project Type**: recorded in the SDD §1 at SDD intake, and in an existing LLD's `17-specs.md` § 4. Consulted by `transform-detection.md` to adjust the suggested direction (greenfield/brownfield steering). Use the record. If the two records differ, ask via AskUserQuestion with both named (principle 17). If neither records it, ask via AskUserQuestion. A light run also takes it from a source that states it. It asks only when two records disagree or nothing states it (§ Light run).
- **Tech Stack**: settled by the stack approval below, before any chunk is written. SDD §6 Ecosystem Overview holds the authoritative version pins, read with the architecture style in SDD §8.1 and ADR-01. It steers pattern selection in `pattern-rules.md`. A default never outranks SDD §6: it fills only a row neither SDD §6 nor the project rules pin (principle 10). SDD §6 is read in either table shape. A row whose Status is `Proposed`, or a legacy row whose Notes mark it Proposed in any form, is a proposal, not a confirmed value (`sdd-to-lld.md` field mapping, row 02). A stack row that is already confirmed is not asked again (principle 17).

**Stack approval** (from-sdd; in a hybrid or partial run, only the rows no dependency manifest pins: item 9). One table and one question settle the runtime stack before generation.

1. **The table.** Show it compactly: one row per layer, with its value, version, and label. Under it, name each layer that the project instruction file and SDD §6 state differently. That layer is asked on its own, with both sources named (principle 17).

   | Label | Rows | How the approval treats them |
   |---|---|---|
   | `SDD §6` | Group A: the runtime stack from SDD §6 | Offered as the default. |
   | `Proposed in SDD §6` | A Group A row that SDD §6 itself holds as a proposal | Offered as the default. Its confirmation belongs to SDD §6, so this approval cannot confirm it. The LLD row stays a proposal, and the handoff names it for confirmation in SDD §6 through sdd-unifier. |
   | **Proposed** | Group B: the LLD-level rows that neither SDD §6 nor the project rules pin, for example the build tool, a cache SDD §6 does not name, and the library rows of §6.5.1 Libraries by Concern (`chunks/03a-libraries-and-conventions.md`) where the LLD has that section. Before chunk 03a is written, those rows come from its seed rows, SDD §6, and the project instruction file | Offered with its basis in one line: a principle 10 default, the seed guidance of `chunks/03a-libraries-and-conventions.md` § 6.5.1, the chunk that uses the library (`09-cross-cutting.md`, `13-testing.md`, or `14-frontend.md`), or the SDD evidence behind a recommendation. |
   | `Project rule` | A row the project instruction file states | Shown and not asked. The user may still override it by naming it: an explicit decision, recorded like any override (item 6). For a layer SDD §6 does not state, its Source cell then reads `Customer decision, overrides Project rule <layer>`, and it does not go up the documents chain. |

   No path of this approval confirms a `Proposed in SDD §6` row (its row above says why), or a reserved dependency. A dependency is reserved when SDD §6 does not name it and the project's rules reserve new dependencies. A build tool is a reserved dependency only when the project's rules name build tools. A §6.5.1 library row is reserved more strictly. One that adds a dependency SDD §6 does not name is reserved in every project, whatever the project's rules say, unless SDD §6 or the project rules name the library (the `WebClient` row of a Spring MVC service is one, because it adds the WebFlux starter). A reserved dependency keeps the mark `proposed; needs approval when the project's rules reserve new dependencies`, plus the name of the person who decides it. A §6.5.1 row shows a reserved dependency as Status `Proposed - needs approval`. Each of the two has one route to confirmation:
   - A `Proposed in SDD §6` row is confirmed only through SDD §6 (sdd-unifier, with its ADR).
   - A reserved dependency is confirmed only by an explicit request that names the row and its decider: the person the project's rules name, or the user when they name none (step 9). Approve all never confirms it, whoever answers: the row stays proposed, and its mark names that person. The stack approval record then records the row, the decider, and the date, and the row's mark goes.

   The handoff names each row still waiting, with its route.

2. **One question**, via AskUserQuestion:

   > **Runtime stack: how do we settle it?**
   > - **Approve all** (Recommended): every row as shown (item 3).
   > - **Change one by one**: walk through the rows in grouped batches (item 4).
   > - **Replace all**: give a full stack, as a pasted list or a file in the `eco-system-template.md` format (item 5).

3. **Approve all** confirms every row as shown, except the rows item 1 says no path of this approval confirms: those stay proposals.
4. **Change one by one:** batch the rows through AskUserQuestion, grouped by concern, at most 4 questions per call (a concern with fewer rows shares a call with the next one, and a concern with more than 4 takes more than one call). The concerns are: runtime and build; data and cache; messaging; identity and security; observability; frontend; libraries, the Group B rows of §6.5.1. `Project rule` rows are not asked. Each question lists the current value first, labelled "(Recommended)", with one line on its source, then 2-3 alternatives with one-line tradeoffs. A Group A row changed from SDD §6 is an override (item 6; a BRD-mandated or ADR-locked row is not: item 6). A Group B row changed is a choice, listed in the stack approval record.
5. **Replace all:** ask for the stack: a pasted list, or the path of a file in the `eco-system-template.md` format. When the project root holds `[project-slug]-eco-system.md`, offer it by name. Never read a file silently. From a file, read Part A only. A row that lacks a field the template marks Required is listed before anything is applied, and is left out unless the user fixes the file. Parts B and C hold SDD content (ecosystem rules, integration specs). The handoff suggests importing the file through sdd-unifier. Compare the stack with the table. Show every difference in one table (layer, the value shown with its label, the supplied value). Ask once to confirm it. A row the stack leaves out keeps the value shown. When such rows are still **Proposed**, ask once: approve them as shown, or change them one by one (item 4). A supplied value that differs from a `Project rule` row is asked on its own. A supplied value that differs from a BRD-mandated or ADR-locked SDD §6 row is shown and confirmed like any other, but it is no override: item 6 applies. A supplied row for a layer this LLD's stack does not hold (one only SDD §6 states, such as CI/CD) is not applied. The handoff names it, with the suggestion to settle it in SDD §6 through sdd-unifier.
6. **Overrides are approved deviations, not drift.** An LLD never overrides an SDD §6 row in any of these cases: a BRD mandates it (Source `BRD-mandated (KEY)`), an ADR locks it (a row decided with its ADR, or `user override (ADR-NN)`), or a locked Pre-SDD item settles or constrains it (Source `Pre-SDD (PSDD/<ID>)`, or a `PSDD/<ID>` citation in its Notes). Such a request is not an override here. This LLD keeps the SDD value, and the request goes up through step 7b as an SDD change for the SDD owner. For each row whose approved value differs from SDD §6 and is not one of those:
   - Its §6.3 Runtime Stack Source cell (for a library row, its §6.5.1 Source cell) reads `Customer decision, overrides SDD §6 <layer>`, linked to its entry in `decision-log.md`.
   - The entry records the layer, the SDD value, the new value, the decider, the date, the reason, and the chunks affected (`decision-log.md` § Canonical structure).
   - The drift checks skip it: `sdd-to-lld.md` § One fact, one home, rule 3; the Tech Stack cross-check of step 6b; the reviewer's Specs-body check (step 7); and `hybrid-drift.md`, which compares the code with the override value.
   - `17-specs.md` § 2 Tech Stack states the approved value, and the bullet ends with `(override of SDD §6; see the decision log)`.
   - It goes up the documents chain in the same request (step 7b): sdd-unifier states it in SDD §6, this LLD records the SDD version the hop produced, and the override is then adopted (item 8). This LLD never writes the SDD itself.
7. **Records.** Every approval is recorded in the stack approval record of `decision-log.md`, Approve all included, so a later run finds the rows it confirmed (principle 17; the record on a first build: `decision-log.md` § Companion file rules). Under an answer policy, the policy takes Approve all (step 7a, Answer policy). A light run takes Approve all too, with the same limits, and its Outcome line names the decider `Light run: recommended option (<date>)` (§ Light run).
8. **Later runs** follow principle 17: a row the stack approval record shows approved is not asked again. A row approved as `SDD §6` follows SDD §6: a newer SDD value reaches it through the step 3c refresh, not through a new question. The approval asks only about:
   - a row the run is about to add to §6.3 or §6.5.1 (a layer SDD §6 added, a new Group B row);
   - an override whose SDD §6 row changed since it was approved;
   - a Group B choice the record holds that a newer SDD §6 now states differently.

   The last two are asked with both sources named and the same two options: keep the LLD value as an override (it then goes up through step 7b), or take the new SDD value. A light run does not ask them: the LLD value stays as it is, and the handoff lists the question for the user (§ Light run). When SDD §6 states an override's value and the row is Confirmed or Locked, the override is adopted:
   - its entry closes as `Adopted by SDD vX.X` (a row still `Proposed` reads `Raised in SDD vX.X (Proposed)`: step 7b);
   - its §6.3 (or §6.5.1) Source cell links the SDD §6 row again;
   - its `17-specs.md` note is removed (in the same request when the step 7b hop produced that version).

   An LLD with no stack approval record (no decision log, or a log without that record), written before the approval existed, keeps its §6.3 as it stands. The request does what was asked. A row the request adds is asked as on any LLD (the first case above). When the LLD's direction runs the approval (from-sdd, or a hybrid or partial LLD with rows no manifest pins: item 9), the handoff offers once to run it (step 9). A decline is recorded in the decision log's Clarification register, so the offer is not repeated (principle 17). Adding chunk 03a to an LLD that has none follows the LLD's direction (step 9), and that LLD's §6.3 rows stay as they stand. The direction rules:
   - In from-sdd, it runs the approval for its library rows only.
   - In from-code, hybrid, and partial, it fills §6.5.1 from the manifests and call sites (a Phase 1 dispatch limited to ask 17, when the LLD holds no ask 17 evidence). The approval runs only where item 9 runs it, for the rows no manifest pins.

9. **Direction scope.** In from-code and hybrid, the stack is read from the dependency manifests. In hybrid, a manifest value that differs from SDD §6 (a §6.3 row, or a §6.5.1 row whose Source is an SDD §6 row) is a `⚠ drift` row (`hybrid-drift.md`), unless the user records an override for that layer. That override is an explicit decision, recorded and carried up like any other (items 6 and 7). In a hybrid or partial run, the rows no manifest pins, the stack of the services not yet built, go through this approval.

**Legacy chains:** older SDDs carried a Specs chunk (`../sdd-[sdd-slug]/15-specs.md` / `# 19. Specs`), and pre-restructure BRDs at `../brd-[brd-slug]/12-specs.md`. If one exists, consume it as read-only input (its Tech Stack pins win over CLAUDE.md defaults; if it disagrees with SDD §6, flag the drift). This skill still authors the canonical `17-specs.md`.

See `sdd-to-lld.md` § Specs ownership & synthesis for the complete rules.

If no SDD is reachable (pure from-code), Tech Stack comes from the actual dependency manifests and Project Type is Brownfield.

### 3b. Resolve the use-case trace inputs (from-sdd, hybrid; from-code with an SDD)

No new question unless a record is missing or two records disagree (principle 17). Per `sdd-to-lld.md` § Use-case traceability › Upstream documents:

- **SDD finished?** If its master shows a part `Pending` or `In progress`, or §7.3 still reads `Pending (part 2)`, stop and name the missing part. A `Locked` or `Stale` E2E gate does not stop the LLD: name its state in 16 § 19.1 and the handoff. A light-built SDD (E2E gate `Light run - e2e gate not checked`) does not stop it either, in a light or a full run: name it the same way (§ Light run).
- **BRDs and keys.** Read the SDD's § Document Lineage: each source BRD, its key, and its location. No register (an older SDD): plain IDs, flagged, and an SDD upgrade suggested in the handoff. No BRD at all (§7.3 reads `Not applicable - no source BRD.`): the trace is not applicable.
- **BRD delivery state.** Chunk 16 `Up to date`, `Provisional`, `Stale`, or not written (`Pending (BRD 16 not written)`); chunk 14 Mockup coverage (its rows, keyed `MK-NN` or, in a BRD written before `MK-NN`, by a screen ID, are the screen references).
- **Scope.** The §13 services (and modules, Type `module`) this LLD covers; their §7.3 rows are this LLD's use cases.

### 3c. Check the SDD and BRD versions (an existing LLD, every run that reads an SDD)

Compare the SDD version recorded in 16 § 19.1 with the SDD's current version. If the SDD is newer, read its Changes Log rows newer than the recorded version and take the chunks each row lists after `Chunks:`. For a row without that list (an older SDD), or with sections after `Chunks:` (a combined SDD), map the sections to their chunks (the field mapping table names both). When present, use the anchors that the SDD's Changes Log rows (`Anchors:`) and its Child LLDs `Affected:` note name, to find the LLD sections each change reaches; mapping them to LLD sections is this skill's job. When two rows carry the recorded version (an older SDD), start from the first of them. Then, whether or not the SDD is newer, make two comparisons:

- The BRD versions and the state of BRD chunk 16 recorded in 16 § 19.1, against the SDD's Source BRDs register and each BRD master (for a combined BRD, its cover and `14-todo.md` § Downstream outputs).
- Each BRD's chunk 14 Mockup coverage rows, against the screens and use cases 14 § 17.3 cites.

Chunk 14 changes bump no BRD version, so only this row-by-row reading finds them. A change to a row's Figma link alone needs no refresh: the LLD links the chunk 14 row, which always carries the current link. A BRD newer than the SDD's register is named in the offer with the suggestion to update the SDD first through sdd-unifier (`BRD <KEY> has a new version`). That BRD's trace refresh waits for the SDD. Make one offer for everything that changed. The offer holds:

- A targeted regeneration of the LLD chunks mapped from the changed SDD chunks, listing each changed SDD chunk with every LLD chunk the field mapping sends it to (`sdd-to-lld.md` § Field mapping table; § Use-case traceability › Refresh triggers, "A new SDD version").
- The trace refresh each BRD change fires (the other rows of § Refresh triggers).

**Product sources.** When the project has a product map or a UI constitution (step 3), compare them too, against the SDD and BRD facts this LLD cites (on a first build, while the body is written). A disagreement is never applied to the LLD, whichever source is newer. It is an open question for the SDD owner (15 § 18.4), sent up through step 7b, and the LLD keeps the SDD's value until the SDD states the new one. A BRD-owned fact goes on from sdd-unifier to brd-unifier (principle 15).

**Slice order.** When the tracker's slice order (step 3) changed since the 05 § 8.5 Build unit and 13 § 16.8 Runs from cells were filled, the offer includes those cells. The 05 § 8.5 order rules apply.

Accepted, it is one update (step 9). Never refresh silently. The user accepts the refresh, or the LLD keeps its content and the handoff names the SDD and BRD versions it still reflects. A light run takes the offer as accepted and names the refresh in the handoff (§ Light run). A refresh run as a documents-chain hop (sdd-unifier step 9a, or a brd-unifier change passed down through the SDD) is accepted by the decision that started the chain. The handoff names that decision. In a `parts` build the master's **Upstream:** line stands in for 16 § 19.1 until chunk 16 is written, and each part's first step makes this check against it (`parts-mode.md` § What every part does, step 1).

### 4. Plan internally

Enumerate:

- which chunks (or sections, in combined mode) will exist;
- which workflows will be documented;
- which services (or modules) will get their own `04-implementation/<service>.md` chunk;
- which rules apply on the stack step 3a settled (the confirmed rules, and the defaults applied as proposals: principle 10);
- which sections need confidence flags.

The canonical chunk list is in `chunking.md`.

### 5. Dispatch agents (from-code and hybrid only)

For from-code or hybrid direction:

- **Phase 1: Discovery.** Dispatch `feature-dev:code-explorer` agent. Brief it with the target path and a request for:
  - entry points;
  - call graph;
  - dependencies;
  - data tables touched;
  - Kafka topics produced/consumed;
  - structural pattern detection (interface + multiple implementations + context class);
  - cross-cutting hooks (interceptors/aspects/filters/guards);
  - frontend routes with their route data;
  - e2e specs with their tags;
  - existing use-case markers;
  - the HTTP clients, DTO style, and libraries in use.

  Capture findings as structured notes with file:line citations.
- **Phase 2: Synthesis.** Dispatch `code-documentation:docs-architect` agent. Brief it with the Phase 1 findings + this skill's section schema (+ SDD §7.3 when an SDD is given). Request per-service narratives, sequence stories, design-pattern rationale (why this pattern, what it solves here), and workflow descriptions, headed `### KEY/UC-NN: Title` only for entry points matched to §7.3 and `### Workflow: [name]` otherwise.

See `agent-orchestration.md` for the dispatch templates and confidence-weighting rules. In `parts`, the dispatches run in each part, limited to what the part writes (`parts-mode.md` § Directions other than from-sdd).

For from-sdd direction: skip Phase 1 + 2. Read the SDD chunks and apply the field mapping in `sdd-to-lld.md` directly.

### 6. Generate / transform / derive output

**Parts or whole.** In `parts` (the default in CHUNKS mode, for a first build), steps 6 to 8 are spread over three parts, each ending as `parts-mode.md` says. Steps 2, 3, 3a, 3b, and 4 happen once, before part 1. A first build has no existing LLD, so step 3c does not run before part 1; its upstream version check runs at the start of parts 2 and 3, and on a resume (`parts-mode.md` § What every part does, step 1).

| Part | Writes | Then |
|---|---|---|
| 1 | Chunks 00, 01, 02, 03, 03a (an LLD with no 03a: 00 to 03), `[project-slug]-lld-master.md` with its Generation Progress section, and `decision-log.md` when a record exists | Exit checklist, part summary, **stop and wait** |
| 2 | Every `04-implementation/<service>.md`, then 05, 06, 07, 08; the checks of `sdd-to-lld.md` § API contract blocks; back-fill of 01 to 03a | Exit checklist, part summary, **stop and wait** |
| 3 | Chunks 09 to 14; back-fill of earlier parts; 16; step 6a; chunk 17 (step 6b); chunk 15; the Child LLDs row (step 6c); exit checklist; then steps 7, 7a, and 7b (chunk 18, the acceptance loop, the documents chain) | Final master and chunk 00, full handoff (step 8) |

Never start the next part in the same turn, and never without the user's go-ahead, unless an answer policy names part checkpoints (step 7a, Answer policy) or the run is light (§ Light run). In `whole`, run steps 6 to 8 straight through, as one run. Chunk 19 is in neither: step 7c writes it on request.

**CHUNKS mode (default):**

- Use `chunks/*.md` as the section skeleton.
- Write output to `./lld-[project-slug]/`, with the master index at `./lld-[project-slug]/[project-slug]-lld-master.md` (from `chunks/lld-master.md`). In `parts` it is written in part 1 and updated at the end of every part. In `parts`, a chunk not written yet is plain text followed by `Pending (part N)` until its part writes it (`parts-mode.md` § The progress record).
- Each chunk starts with the self-describing comment block (see `chunking.md`).
- For chunk 04, produce one file per service (or module, SDD §13 Type `module`): `04-implementation/[service-slug].md`. Cross-service sagas live with the orchestrator service's file.
- Chunk 19 (the implementation deck brief) is not part of a build: step 7c writes it, on request. Until then the master lists it as plain text, and its **Deck brief (chunk 19):** line reads `Locked - not written; <reason>`. The reason is the open items of chunk 18, or "not requested" when it is cleared.

**Body split across sub-agents.** The body (a build or a regeneration) may be written by several sub-agents, for example one per chunk or per service file. All of them get one naming sheet: the BRD keys and the use-case link form (§ Output conventions, Use case links), the target file names and heading anchors, and the service, topic, event, role, permission token, and `API-NN` names verbatim from SDD §13-§16. When they have all finished, one combined step 6a check runs over everything they wrote. It never runs as one check per sub-agent, and it also checks every name against the naming sheet. When the trace is not applicable (step 3b), the combined check still runs, on links and names only.

**COMBINED mode:**

- Use `TEMPLATE-COMBINED.md` as the structure.
- Write output to `./LLD-[ProjectName]-v[X.X].md`.

**FROM-CODE direction:**

- Phase 1 + 2 outputs are template-fitted into the chunks per `code-extraction.md`.
- Structural claims (call graph, schema, topic names) default to high confidence.
- Semantic claims (business rule narrative, pattern rationale) default to medium confidence unless cross-validated.
- Every applied pattern annotated per `pattern-rules.md`.
- Chunk 03a: §6.5.1 is filled from the detected dependencies and call sites. A use that breaks a §6.5 row is a `⚠ policy` finding, or in hybrid a `⚠ drift` one for a row sourced from SDD §6 (`code-extraction.md` § Libraries and conventions in use).
- Chunk 06: one § 9.2 block for every endpoint and port found (`chunks/06-api-contracts.md` § 9.2), each field read from Phase 1 ask 7 (the controller, its records, and its controller advice). A field the code does not show is flagged, never invented. With an SDD, each block links its contract. Run the checks of `sdd-to-lld.md` § API contract blocks after the body, before the Specs (check 5 only with an SDD). In `parts` they run at the end of part 2, before its stop, and ask no question.
- No use case ID is ever made up. With an SDD given:
  - Each entry point and route is matched to SDD §7.3 and the BRD screens (`code-extraction.md` § Tracing to BRD use cases).
  - An unmatched one gets the `No BRD use case - realises` line when the BRD or SDD asks for what it does, and `> Confirm:` otherwise.

  Without an SDD, workflows are headed `### Workflow: [name]` and the trace reads `Not applicable - no source SDD`.

**FROM-SDD direction:**

- Read the SDD chunks, and through the SDD the BRD parts the trace cites, per `sdd-to-lld.md`.
- Trace every BRD use case per `sdd-to-lld.md` § Use-case traceability: the workflow blocks and their traceability lines, 14 § 17.3 routes, 13 § 16.8 specs, the `use_case` attribute, and the 16 § 19.9 index.
- Apply the confirmed stack and rules: the stack as step 3a settled it, and every rule the project instruction file or the SDD states (constructor injection, records DTOs, idempotency on every write endpoint a client may retry and on every consumer, with money writes stricter (`pattern-rules.md` § Idempotency), outbox for side effects that must follow a state change, sagas for cross-service, Resilience4j, multi-tenant indexes, RFC 9457 errors, OpenAPI versioning, Flyway migrations, etc.). A default that no source states is applied as a proposal, with its gap flagged (principle 10).
- Write chunk 03a (§6.5 in combined mode):
  - §6.5.1 from the libraries that SDD §6 and the project instruction file name and the rows the stack approval confirmed, every other row being `Proposed - needs approval` by the Status rule of §6.5.1;
  - §6.5.2 from the rules the project instruction file or the SDD states;
  - §6.5.3 only where a source states a departure with its reason.

  A `04-implementation/<service>.md` file cites a §6.5 row and never restates it.
- Write the § 9.2 blocks (`chunks/06-api-contracts.md` § 9.2): one for every § 9.1 endpoint and § 9.6 port contract, each with every field of the list, restating the SDD contract its API ID links or, for API ID `-`, the owner's `13x` rows (`sdd-to-lld.md` § API contract blocks). A value no source gives is proposed and flagged. Run that section's checks after the body, before the Specs. Fix what is mechanical and flag the rest (step 6a, item 2). In `parts` they run at the end of part 2, before its stop, and ask no question.
- Modular monolith or hybrid core (SDD §13 rows of Type `module`, the style its ADR-01 records): one `04-implementation/<module>.md` per module. `Internal (in-process)` contracts go to 06 § 9.6 and the owner's 04 § 7.2 port and adapter, §14.10 events to 07 § 10.6. Broker, DLQ, and HTTP resilience rules apply to integration traffic only, never to port calls or in-process events (`sdd-to-lld.md` § Field mapping table). The outbox takes an in-process event only when the SDD §14.10 Delivery line is durable (`chunks/09-cross-cutting.md` § 12.4).
- Each pattern annotated with triggering CLAUDE.md rule + service-specific rationale + Mermaid class diagram + pseudocode skeleton.
- Sections that the SDD and CLAUDE.md cannot together fill (SLOs, threat notes, peak scenario multipliers) → `> TODO: <best-guess> - verify`.

**HYBRID direction:**

- Run from-sdd pass internally → "designed" view per section.
- Run from-code pass internally → "built" view per section.
- Section-by-section diff per `hybrid-drift.md`:
  - Match → no marker (✅ implicit).
  - Differ → emit reconciled content + `⚠ drift` marker + `> Drift note: SDD says X, code does Y.`
  - Code-only → `🆕 code-only` marker.
  - SDD-only → `⛔ sdd-only` marker.
- Emit single unified LLD (no separate `designed/` / `built/` folders).
- Use-case trace drift (a §7.3 entry point not built, code tagging a different use case, route data that disagrees with the BRD screen, spec tags naming unknown IDs) per `hybrid-drift.md` § Use-case trace drift.
- `15-open-questions.md` indexes every drift marker with location + severity.

**PARTIAL CODE + SDD:**

- Skill identifies which services have code (uses `code-explorer` to enumerate existing service modules).
- Run from-code pass on existing services.
- Missing services → the placeholder from `transform-detection.md` § Partial-code resolution (status, the use cases it owns as not built, the re-run TODO) in `04-implementation/<service>.md`.
- Note the partial-code choice in `15-open-questions.md`.

### 6a. Reconcile the use-case trace (from-sdd, hybrid; from-code with an SDD)

After the body, before the Specs chunk. Skip when the trace is not applicable (step 3b). In `parts` it runs in part 3, after chunk 16 and before chunk 17 (`parts-mode.md` § The three parts).

1. Run the checks in `sdd-to-lld.md` § Use-case traceability › Checks:
   - one keyed workflow block per active in-scope use case, and on each `### Workflow:` block for behaviour the BRD or SDD asks for the line that names what it realises;
   - each traceability line equal to SDD §7.3, BRD chunk 16, and 14 § 17.3;
   - every route with a screen and use cases;
   - the index equal to §7.3 row for row, both ways;
   - spec tags naming real IDs;
   - `@UseCase` on every traced entry point and on no `### Workflow:` entry point or LLD-proposed endpoint §7.3 does not list;
   - every link resolving (file and anchor);
   - every BRD ID keyed.
2. Fix what is mechanical (a wrong anchor, a missing key, a cell that disagrees with its home); flag the rest (`> Confirm:` / `> TODO:`). Never resolve an upstream disagreement in the LLD.
3. Record the upstream state in 16 § 19.1.
4. The reviewer writes chunk 18 after this step, so its key and link checks run again on chunk 18 after the request's last review pass (step 7, Key and link check after the last pass).

### 6b. Synthesise the Specs chunk (mandatory, AFTER the body is complete)

The body is now written (in `parts`: in part 3, after step 6a). Synthesise the `Specs` chunk (`17-specs.md` / `# 20. Specs` in combined mode), **derived synthesis, not new authoring**:

1. **Mission**: distil from the SDD §1 Executive Summary. 2-3 sentences: what the product is, who it's for, the single outcome. From-code direction with no SDD: distil from the discovered purpose + `> Confirm:`.
2. **Tech Stack**: the stack step 3a settled, verbatim with version pins, one bullet per tier (Backend, Frontend, Mobile, Data, Messaging). Cross-check that it equals this LLD's §6.3 Runtime Stack. A mismatch is drift to flag. An approved override is no mismatch: its bullet states the approved value and, while the override is `Active` or `Raised in SDD vX.X (Proposed)`, ends with `(override of SDD §6; see the decision log)` (step 3a). A tier whose SDD §6 row is a proposal keeps the label `(Proposed in SDD §6)`. A version pin missing from the settled stack is never asked for here: §6.3 carries one `> TODO:` that names each missing pin and SDD §6 as its home, the Tech Stack bullet points to that flag, and the handoff suggests pinning it in SDD §6 through sdd-unifier (step 8).
3. **Roadmap**: group the SDD §13 services (and the BRD UCs each owns) into 3-6 delivery phases. No natural breaks → **AskUserQuestion**, but not when the existing LLD's `17-specs.md` § 3 already records a grouping: keep it, and place the services the SDD added in it (principle 17). A light run takes the grouping it recommends instead of asking (§ Light run). When the source BRDs are phase-based (their Use Case Summary has a `Phase` column, with values `Phase 1`, `Phase 2`, ...; a column that writes `PN` instead is read the same way), use those phases and do not ask for a grouping. In that case, use one row per BRD phase that has services in scope, however many there are (the 3-6 guidance does not apply), labelled `PN - <label>` with the BRD's phase number (`Phase N` in the BRD is `PN` here). `<label>` is a short name for what the phase delivers, taken from the BRD's scope items for that phase (chunk 04). Each row lists only its own phase's use cases, so a service whose use cases span phases is listed in its earliest phase's row and named again in each later-phase row with only that phase's use cases. From-code direction with no SDD: "Not applicable - reverse-engineered LLD."
4. **Project Type**: from Step 3a, verbatim, with the justification line + the LLD direction taken.

Tone: short, precise, declarative (constitution voice). Speckit `/constitution` reads this chunk verbatim. The reviewer in Step 7 reads it too and flags any Specs-body mismatch.

### 6c. Register in the parent SDD (every run that reads an SDD)

When the SDD has a Child LLDs table, add or update this LLD's row with this run's direction as Direction and the SDD version its content reflects as SDD version. That version is the one in 16 § 19.1: the current one after a build or an accepted refresh, the older one when the user declined step 3c's offer (`sdd-to-lld.md` § SDD lineage). This runs whether or not the use-case trace applies: an SDD with no source BRD still lists its child LLDs. It is the only write into another skill's document. For a change the SDD must state, see step 7b. In `parts` it runs once, in part 3, after chunk 15.

### 7. Post-generation review (mandatory, cleared-context)

After the body of the LLD AND the Specs chunk are written but **before** presenting to the user (in `parts`: once, in part 3, after chunk 15), run an adversarial review pass that produces the `Open Items & Clarifications` chunk (`18-open-items-and-clarifications.md` / `# 21. Open Items & Clarifications` section in combined mode). The acceptance loop (step 7a) then walks the user through its items.

**On an update.** The full review runs once, on the first build. A later update that changes LLD content (a step 9 row, or a `transform-detection.md` § Edge cases path such as adding a service) runs a delta review before the handoff. It is a fresh dispatch of the same reviewer and brief, limited to the chunks the update's Changes Log row lists when the review starts (chunk 18 aside) and to the SDD or BRD change behind it. In a legacy § 9.2 (the brief, below), the scope inside chunk 06 is the block headings the main agent passes: the blocks the update wrote or changed. The reviewer:
- reads chunk 18 first;
- never raises an existing item again;
- gives new items the next free OI IDs;
- checks the items the refresh marked settled, superseded, or reopened (`sdd-to-lld.md` § Refresh triggers).

In the Reviewer Notes coverage table it adds one dated row per changed chunk, with the surfaces it checked there. Earlier rows stay, and item 4's re-dispatch applies to the new rows only. The row's Service cell reads:
- `[YYYY-MM-DD] delta: chunk NN (vX.X)`;
- `[YYYY-MM-DD] delta: 04-implementation/<service>.md (vX.X)` for a per-service file (its name, with no `chunk` before it);
- `[YYYY-MM-DD] delta: section N (vX.X)` in combined mode.

Here vX.X is the LLD version when the review runs. The row's Risk surface cell names the surfaces checked. A `global` surface checked gets a `[YYYY-MM-DD] delta: global (vX.X)` row. The brackets are part of the label: `[2026-10-07] delta: chunk 13 (v1.4)`, `[2026-10-07] delta: 04-implementation/refund-service.md (v1.4)`. Earlier rows keep their labels.

**Review stamp.** The update's Changes Log row records which reviews ran, in its review stamp (chunk 00, Changes Log comment). A row stamped `Review: not run` (an update applied where no review could run) is replayed: the next update that changes LLD content also runs its delta review over that row's chunks and the change behind it. Its stamp adds `replays v[X.X]`. A row with no stamp below a stamped row is replayed the same way.

**Answers in the same update.** When open items are accepted before the handoff (the acceptance loop, step 7a), apply the accepted options in the same update and Changes Log row, each with its Resolution Log row. Each is applied as plain implementation text that reads correctly in place, with no option letter, date stamp, or progress note (the Resolution Log row carries that), and a `> TODO:` or `> Confirm:` it answers is removed. That rule is for the body. The Changes Log and the chunk 18 Resolution Log and Reviewer Notes are records: an applied answer that corrects one of their earlier entries adds a new entry in this update and leaves the old one as it is. Other text that the applied option makes wrong, inside or outside the item's Where, is brought in line in the same step when one wording is clearly right (the same fact stated again, a count, a cross-reference; search the LLD for the words the option replaces). Name the OI ID with that text in the Changes Log row. Text that needs a choice is left for the application check to raise. Then run one scoped application check. It is a fresh cleared-context reviewer with the same brief (How to run it, below), not the delta reviewer continued. It is limited to the passages the applied items changed and the passages that depend on them, with no new hunt. It adds one dated row per applied item. The row's Service cell reads `[YYYY-MM-DD] application check: OI-NN (vX.X)`, with the LLD version when the check runs, brackets included (`[2026-10-07] application check: OI-14 (v1.4)`). Its What was checked cell names each chunk and section the item changed. A gap it finds becomes a new `Open` item. An answer policy answers it only when its Recommended Answer fixes a defect in the applied text and makes no new design choice (step 7a). Such an item, once accepted, is repaired in this request (the paragraph on the review limit, below). Any other item waits for a later request:
- an answer accepted for it before the handoff waits as `Decided - pending application` (step 7a);
- the handoff names the check's items with the offer to apply them in a new request (step 8);
- the next request that changes LLD content presents each one still `Open` again in its acceptance loop (step 7a).

One request has at most two review passes: the full or delta review, and the application check. Item 4's re-dispatch (of an unchecked row, or on a finding the author holds wrong) is not a new pass. A defect the author finds after the application check in the same request (text that is corrupt or broken without a design choice, such as a corrupt file or a broken link) is repaired in that request, not left to the next one. So is an item the application check raised, once it is accepted, when its Recommended Answer fixes a defect in the applied text and makes no new design choice (no choice between designs, no new dependency, contract, or scope). The check's reviewer then confirms the repaired passage only (a re-dispatch, not a new pass). What it still finds there waits as an `Open` item. Each repair is listed in the Changes Log row as "Defect repaired after the application check". A design change still waits.

**Key and link check after the last pass.** Step 6a runs before the reviewer writes chunk 18, so it never sees the reviewer's IDs. After the request's last review pass (the full or delta review, or the application check when one runs) and before the handoff, run step 6a's key and link checks again. Run them on:

- what this request wrote in chunk 18 (its items and Reviewer Notes rows; § 21 in combined mode);
- the records it wrote in `decision-log.md`;
- the passages its applied answers changed.

The checks: every BRD ID keyed, every link resolving (file and anchor). Fix and flag as step 6a item 2 says. It is a check, not a review pass. Skip it when the trace is not applicable (step 3b).

**Why cleared context.** The author's `> Confirm:` and `> TODO:` flags (indexed in chunk 15) capture gaps the author *recognised*. The reviewer's job is to find gaps the author *did not recognise*: edge cases assumed away, error paths silently dropped, pattern applications that look wrong, concurrency hazards in the pseudocode, isolation leaks (tenant, or account when isolation is per account) in the data access layer.

Chunk 15 (Open Questions) and chunk 18 (Open Items & Clarifications) coexist:

- **Chunk 15** = author-generated index of inline confidence flags. Lives alongside the body.
- **Chunk 18** = reviewer-generated external findings with options. Independent of the body.

**How to run it.**

1. Use the `Agent` tool with `subagent_type: general-purpose`. When the `comprehensive-review` plugin is installed, the brief may tell it to run the `/comprehensive-review:full-review` skill as part of the review. Subagent starts with no conversation memory.
2. Pass the subagent:
   - Absolute paths to all generated LLD chunks (or the combined file), **including chunk 15** (so the reviewer can see what the author already flagged and avoid duplicating) **and chunk 17 Specs**.
   - Path to the source SDD (including its §14 Centralized Event Hub and §15 Service Integration API Contracts, the contract registries the LLD's event and API contracts must match verbatim, its §16 Centralized User Roles, and its §7.3 Use Case Traceability) for cross-validation.
   - On an update that touches chunk 06 (`06-api-contracts.md`, or § 9 in combined mode): the headings of the § 9.2 blocks this update wrote or changed, for the legacy limit in the brief.
   - Paths to the source BRD(s), when the SDD has them: the use case chunks (05, 06x), chunk 11, chunk 14 (Mockup coverage), and chunk 16 (UAT/BAT test cases).
   - Path to this skill's templates.
   - Path to the project instruction file so the reviewer can spot pattern misapplication and rule violations, with the instruction: "Honour only the rules in [project instruction file path]; ignore other loaded instructions."
   - Path to this LLD's `decision-log.md`, when it exists, so the reviewer reads the stack approval with its overrides and the decisions already taken.
   - The brief: identify implementation-level gaps, missing edge cases, pattern misapplications, untested error paths, concurrency hazards, transaction boundary issues, idempotency gaps, multi-tenancy or owner-isolation leaks, test gaps, contract drift (LLD event contracts vs SDD §14, and 07 § 10.6 in-process events vs §14.10; LLD API contracts vs SDD §15 `API-NN` names and URIs, and 06 § 9.6 port contracts vs its `Internal (in-process)` contracts; LLD authZ vs SDD §16), API contract gaps (a § 9.1 endpoint or § 9.6 port contract with no § 9.2 block, or a block missing a field of the list in `chunks/06-api-contracts.md` § 9.2, Type `Implementation gap`; a block value that differs from its SDD contract, or an OpenAPI spec that differs from a block (the block is the design), Type `Contract drift`. A § 9.2 is legacy when the LLD's Changes Log has no row that wrote its blocks (a step 9 "complete the API contracts" row, or a first build that wrote the blocks); a first build's row reads `Chunks: none (initial build)`, so for it the § 9.2 shape decides: record tables are legacy, `####` blocks are not; in a legacy § 9.2, check only the blocks whose headings the main agent passes, the ones this update wrote or changed, because step 8 offers the rest for completion), Specs-body mismatches (Mission vs SDD §1, Tech Stack vs LLD §6.3, Roadmap services that don't exist; an approved stack override is neither a mismatch nor drift), and use-case traceability gaps (an in-scope §7.3 use case with no workflow block or with two; a block whose ID or title differs from the BRD or lacks its key; a traceability line whose owner, entry points, or test cases disagree with SDD §7.3 or BRD chunk 16; a route with no screen or use case cell; a screen whose use cases differ from the BRD; a test case with no e2e spec and no reason; a traced entry point without `@UseCase`; a link whose file or anchor does not resolve; an ID its document does not have; behaviour that no BRD use case covers and no BRD or SDD section asks for, Type `Missing scenario`). For hybrid direction, also flag drift between the from-sdd and from-code views that wasn't already captured. For each finding, propose 2-3 concrete options with one-line tradeoffs, a **Recommended Answer** (always pick one, even for close calls: the concrete resolution text, written so it can be pasted into the LLD as-is, and implementable on the LLD's stated stack (§6.3 Runtime Stack) and the SDD's decisions; a resolution that is not is a finding, never a Recommended Answer), and a **Why** (REQUIRED: the reason that option wins: the CLAUDE.md rule, SDD contract, code fact, or risk avoided, plus the tradeoff accepted; never empty). Output goes into the chunk/section using the schema in `chunks/18-open-items-and-clarifications.md`. For a rule this LLD decides differently from the SDD, or that the SDD does not state, the Recommended Answer is the SDD change itself, applied through sdd-unifier in the same request (step 7b), not an open question for later. A `⚠ drift` row reconciled in code is not such a rule (step 7b). A decision the decision log records (an approved stack override, an answered item, a delegation) is not raised again as a finding. A gap or defect it causes elsewhere is a finding.
   - Constraint: External findings only. Do not duplicate items already in chunk 15.
   - In a light run (§ Light run): the `> TODO: light-work run - detail before release` flags mark detail left out on purpose. They are not coverage gaps and not findings.
3. The subagent writes directly to `18-open-items-and-clarifications.md` (chunks mode) or the `# 21. Open Items & Clarifications` section (combined mode). When it cannot write files, it returns the text and the main agent inserts it unchanged.
4. Verify coverage. The reviewer records one line for each check of the Risk surfaces list below: per service for a per-service check, and one `global` line for a global check. The lines go in the Reviewer Notes coverage table, each as `checked: N findings (OI IDs)`, `checked: no issue found`, or `Not applicable - <reason>`, with what was checked. Zero findings is a valid result for a checked surface. A check that does not fit the style reads `Not applicable - <reason>`, never `checked: no issue found`. Re-dispatch only when a surface is unchecked, a finding lacks evidence, or the author holds a finding wrong. A re-dispatch never changes an item's status. When the author holds, with evidence, that a finding is wrong, it re-dispatches the reviewer on that finding. The reviewer keeps the item, or rewrites it as a full item (Where, Type, Concern, Options, a Recommended Answer that reads `No change: <evidence>`, and Why) with Status `Open`, and the acceptance loop decides it like any other item. Taking that Recommended Answer marks the item `Rejected`.

**Risk surfaces (the one list).** The reviewer covers these checks, and the chunk 18 coverage table records each one under its bold label. The sets follow the architecture style and the isolation model that SDD ADR-01 and §8.1 record (from code with no SDD: 03 § 6.4 and 05 § 8.4). Per-service checks run per module in a modular monolith or hybrid core.

- **Standing, every LLD** (per service unless marked `global`):
  - **Error envelope (RFC 9457):** the envelope and every endpoint's error rows are complete.
  - **Transactions:** propagation and transaction boundaries are correct.
  - **Idempotency:** every write endpoint a client may retry, and every consumer, has its key or dedup store and the end-to-end rows (`pattern-rules.md` § Idempotency, 09 § 12.2).
  - **Outbox:** every side effect in the 09 § 12.4 scope (a broker event, a provider write, a durable 07 § 10.6 event) has an atomic aggregate-and-outbox write, a separate publisher, rows marked processed only after the target acknowledges, and duplicates deduped by receivers; a service with no such side effect reads `Not applicable - <reason>`.
  - **Retry and backoff:** every outbound call has the timeout, retry with backoff and jitter, and circuit breaker that 09 § 12.3 sets.
  - **Observability:** instrumentation is complete.
  - **Test coverage:** contract, integration and e2e tests cover the service.
  - **API versioning:** OpenAPI and URI-prefix versioning; a breaking change takes a new version.
  - **Duplication:** no SDD content restated outside principle 13's sourced derived views instead of referenced with an implementation delta.
  - **Jobs vs state producers:** for each recurring job's predicate, list every operation that writes rows it matches (08 § 11.4 State × Producer × Job Matrix). A producer the predicate was not designed for is a finding.
  - **SQL validity:** pseudo-SQL in 04 and 05 meets `lld-quality.md` § Data access on the database and version of § 6.3.
  - **Silent branches:** every load-bearing operation has its 04 § 7.3 Outcomes table, with a result and error code for every input class (for example missing, expired, replay, replay after the TTL, oversize, unknown type, timeout, provider down), or `Not applicable - <reason>` for a class that cannot occur. A class with no row is a finding.
  - **Data lifecycle:** every store that holds personal data, tables and object or file stores alike, names its deletion participant, presence answer, retention and orphan sweep (05 § 8.6 Personal-data inventory).
  - **Stack conformance:** every library or UI component named in 04 or 14 is in § 6.3, the project manifest or the design system, or has a § 6.5.1 row (a new one reads `Proposed - needs approval` with its `Instead of`). A version stays in § 6.3 and the manifest only; a version written anywhere else is a finding (Duplication).
  - **Client mirrors** (`global`): a UI that shows or acts on a server-enforced time limit (a timer, an idle limit, an expiry) states, in 14, the absolute server deadline, the anchor event, multi-tab behaviour, the grace window, which requests count as user activity, and how stale answers are dropped.
  - **Full catalogues** (`global`): every value list meets `lld-quality.md` § Value lists.
  - **Intra-LLD consistency** (`global`): every column or table that 04 pseudocode reads or writes is in 05 § 8.2; every 04 § 7.2 class sits in the package or module map of 03; the events a workflow publishes match 07 in name and count; pseudocode step order respects foreign keys and unique constraints; every component that 04, 09 or 10 names has its 03 § 6.2a row.
  - **Unit homes** (`global`): every buildable unit the LLD names has one home section with a heading or row a link can reach. Units are classes, filters, guards, limiters, masking components, probes, jobs, migrations, and interim components ([the LLD's Interim components table](chunks/04-implementation-template.md#interim-components)). A unit named only in prose, pseudocode or another unit's row is a finding.
  - **Contract drift** (`global`): SDD §14 with §14.10 in-process events, §15 with `Internal (in-process)` ports and the completeness of the § 9.2 blocks, and §16.
  - **Specs-body** (`global`): chunk 17 agrees with the body (the brief, item 2).
  - **Use-case traceability** (`global`): the trace is complete and every link resolves (the brief, item 2).
- **Microservices** (ADR-01 records microservices; in a hybrid, its separate deployables and integration traffic):
  - **Saga compensation:** every saga step that can fail has its compensation path.
  - **Event-schema versioning:** every broker event schema changes additively only, through the schema registry.
- **Modular monolith or hybrid core** (ADR-01 records one; in a hybrid, its core):
  - **Process wiring** (`global`): every filter, scheduled job, runner, listener and adapter that 04, 09 or 10 names is in 03 § 6.2a Process and Profile Wiring, in exactly the roles intended; 03 and 09 never disagree; a demo or stub set never loads with a real one.
  - **Migration order** (`global`): 05 § 8.5 versions go up per migration location in apply order, with no holes, and only go up when sorted by Build unit; a later migration takes the next free number; `Built` rows are frozen; the tool's out-of-order setting is stated.
  - **Module boundaries:** no module reads another module's tables or internal classes; module scanning and repository packages follow 03 § 6.4 Shared Code and Wiring; every port adapter calls the one port guard written there and adds no check of its own.
  - **In-process events:** for each 07 § 10.6 event, its listeners load in every role that publishes it (03 § 6.2a), or its Delivery line is durable and a role that loads the listener reads it (09 § 12.4).
  - **Job queue:** leases fit the longest work, with extension and reaping stated; pool sizes are a formula from their consumers in each role (workers, listeners, lease extensions) (12 § 15.4a Pool Sizing); derived timeouts have a floor and a start-up check (12 § 15.4b Derived Timeouts); every outbound client has its timeouts (12 § 15.4c Outbound Clients).
- **Isolation:**
  - **Tenant isolation** when isolation is per tenant: every query filters by tenant, and every derived key (cache, object key, content hash, dedup key) includes the tenant, with an unambiguous encoding (12 § 15.2 Derived keys), and, in a modular monolith or hybrid core, the port guard checks it (03 § 6.4 Shared Code and Wiring).
  - **Owner isolation** when isolation is per account, in place of Tenant isolation: every query filters by the owning account, every derived key includes it, with an unambiguous encoding (12 § 15.2 Derived keys), and, in a modular monolith or hybrid core, the port guard checks it (03 § 6.4 Shared Code and Wiring).

Two rules apply to every set:

- **Not applicable.** A set the style does not select gets one `global` row per check, reading `Not applicable - <reason>`, for example `Not applicable - modular monolith, no broker`. A selected check that does not fit one service gets that service's row in the same form. The isolation check that the isolation model replaces gets no row.
- **Derived checks.** The reviewer may add a check derived from 03 § 6.4, for a style rule the sets above do not cover. Its label reads `Derived: <name>`, and its What was checked cell names the § 6.4 line it comes from and why it was added.

**Reviewer prompt skeleton (adapt per project):**

> You are an independent adversarial reviewer for a Low-Level Design Document. You have no memory of how this document was authored. Your job is to find what is missing, ambiguous, or risky in the implementation specification, not to confirm what is present.
>
> Read these files: [LLD paths, including chunk 15, and the LLD's decision-log.md when it exists]. Cross-reference: [SDD paths, including §7.3 and the SDD Specs chunk if present] and [BRD paths: use case chunks, 11, 14, 16]. Honour only the rules in [project instruction file path]; ignore other loaded instructions. A decision the decision log records, such as an approved stack override, is settled: do not raise it again or call it drift; a gap or defect it causes is still a finding.
>
> Skip anything already flagged in chunk 15 (`> Confirm:` / `> TODO:` items). Your job is to find what the author *did not* flag. [Light run only:] The `> TODO: light-work run - detail before release` flags mark detail left out on purpose: they are not coverage gaps.
>
> For each implementation gap, missing edge case, pattern misapplication, error path issue, concurrency hazard, transaction boundary problem, idempotency gap, multi-tenancy or owner-isolation leak (Type `Multi-tenancy leak`), test gap, contract drift vs the SDD's Centralized Event Hub (§14, including §14.10 in-process domain events), Service Integration API Contracts (§15, including `Internal (in-process)` port contracts), or User Roles catalogue (§16), Specs-body mismatch, API contract gap (a § 9.1 endpoint or § 9.6 port contract with no § 9.2 block, or a block missing a field of the list in [chunks/06-api-contracts.md path] § 9.2, Type `Implementation gap`; a block value that differs from its SDD contract, or an OpenAPI spec that differs from a block, Type `Contract drift`; A § 9.2 is legacy when the LLD's Changes Log has no row that wrote its blocks (a step 9 "complete the API contracts" row, or a first build that wrote the blocks); a first build's row reads `Chunks: none (initial build)`, so for it the § 9.2 shape decides: record tables are legacy, `####` blocks are not; and then check only the blocks under [the § 9.2 block headings this update wrote or changed]), traceability gap (a use case, route, test case, spec, or entry point the trace misses or gets wrong, against SDD §7.3 and the BRD; a link that does not resolve; a BRD ID without its key), or missing scenario (behaviour that no BRD use case covers and no BRD or SDD section asks for; never a new UC), write an OI entry following the schema in [chunks/18-open-items-and-clarifications.md path]. Each entry must include: Where (service / sub-section), Type, Concern (one paragraph), Options (at least 2 with tradeoffs), **Recommended Answer (always pick one: the concrete resolution text, ready to paste into the LLD and implementable on the LLD's stated stack (§6.3 Runtime Stack) and the SDD's decisions; a resolution that is not is a finding, never a Recommended Answer)**, **Why (the reason that option wins: evidence + tradeoff accepted; never empty)**, Status: Open.
>
> Cover at minimum these checks, each with its label: [paste from the Risk surfaces list of the lld-unifier step 7: the standing set, the set that SDD ADR-01 and §8.1 select for this LLD, and the isolation check that fits; name the sets not selected]. A set not selected gets one `global` row per check reading `Not applicable - <reason>`; a selected check that does not fit one service reads the same in that service's row. Never write `checked: no issue found` for a check that does not fit the style. You may add checks derived from [03 § 6.4 path], each labelled `Derived: <name>`, recording the § 6.4 line it comes from and why. For hybrid direction also flag undocumented drift. Record coverage in the Reviewer Notes table: one row per service for each per-service check, and one `global` row for each global check, each `checked: N findings`, `checked: no issue found` or `Not applicable - <reason>`, with what you checked. Never invent a finding to fill a surface.
>
> Do not echo what the document says. Do not confirm. Find what is missing. Write directly to [output path].

### 7a. Open Items acceptance loop (mandatory, before the handoff)

Use chunk 18's literal Status values. Store the application or Resolution Log pointer on a separate `Resolution` line, including when the update keeps the same version. A document application check verifies the described text; it does not establish that code was implemented, tests executed, a provider fact supplied, or an owner gate cleared.

The open items are not left for the user to discover. Walk the user through each item and get a decision. Each item means every item still `Open` in chunk 18 when the loop runs:
- the ones this request raised (on a first build, every item) or reopened (`sdd-to-lld.md` § Refresh triggers);
- the ones an earlier request left `Open` (a "later", item 5; a question an answer policy left for the user; an application check's item).

`Deferred`, `Decided - pending application`, and closed items are not asked again. A status outside the chunk 18 legend counts as `Open`: a refresh and the handoff treat the item as not closed, and the next acceptance loop presents it.

**Records first (principle 17).** Before an item is presented, read what bears on it: this LLD's `decision-log.md` (an earlier decision on the same point), the SDD and its decision log, the project instruction file, and the LLD text. An item a record already decides is not asked. It closes as `Adjusted - applied`, with the design text stating the record's answer, as a refresh closes an item an upstream change answers (`sdd-to-lld.md` § Use-case traceability › Refresh triggers). When the text does not yet state the answer, it is applied with the answers of item 3 (an item the application check raises waits as `Decided - pending application` instead, item 6). It closes as `Rejected` (item 4) only when the record makes the item moot. When the record answers it only in part, the item stays `Open` and its Resolution Log row names the settled part (`sdd-to-lld.md` § Use-case traceability › Refresh triggers). On a closed item, the Resolution Log row names the record, says who decided it, and links it. On a closed item, the handoff lists the item (step 8). It gets no decision log entry (item 7): the decision already stands in its record (the decision log, an SDD ADR, or the project instruction file). An item whose Recommended Answer differs from a record, or whose record the LLD text contradicts, is asked, and its question names both sources. An answer policy leaves that question to the user (Answer policy, below).

1. Present the items compactly: ID, title, one-line concern, the Recommended Answer and its Why.
2. Ask in batches with **AskUserQuestion**, up to 4 items per call. The recommended option's description carries its Why, so the user decides with the reason in view. Options per item: **Accept recommendation** (listed first) / **Choose option [B/C]** / **Defer** / **Other** (the user's own answer, or a rejection typed through Other).
3. When every item is decided, or the user has left the undecided ones for later (item 5), apply the accepted ones together and run the scoped application check (step 7, Answers in the same update). An item applied as its Recommended Answer becomes `Accepted - applied`, with the Resolution Log outcome `Accepted recommendation`. An item applied as another option, or as the user's own answer typed through Other, becomes `Adjusted - applied`, with `Adjusted: <short note>`. An Other that rejects the item without a replacement makes it `Rejected` (item 4), and so does taking a Recommended Answer that reads `No change: <evidence>` (item 4 of How to run it, step 7), which changes no text.
4. **Deferred** and **Rejected** items keep their entry, with the new status and its rationale, and get a Resolution Log row (`Deferred` / `Rejected`). They are not applied.
5. "later" or "I'll review offline" leaves every item that has no decision yet `Open`, and the handoff says the acceptance loop is pending. The next request that runs this loop presents those items again. A decision already given in the loop, the user's or an answer policy's, stands and is applied (item 3). Nothing is applied without an explicit decision.
6. **Decided - pending application.** The application check's items go through the loop too, but the request has no review pass left to check them (step 7: at most two). An answer accepted after the check has run, the user's or an answer policy's, for its items or any other item, is not applied in this request. The item's Status reads `Decided - pending application`, followed by the decision, its decider, and the date. The next request that changes LLD content (not a pure merge or split) applies it first, as step 7 (Answers in the same update) says, sets its applied status, and adds its Resolution Log row. That request's delta review covers it (step 7, On an update). Two kinds of defect are the exception: text that is corrupt or broken without a design choice (such as a corrupt file or a broken link), which the author finds after the check, and an accepted item of the check whose Recommended Answer fixes a defect in the applied text and makes no new design choice. Each is repaired in the same request and logged in the Changes Log row as "Defect repaired after the application check" (step 7, Answers in the same update).
7. **Record the decision.** Each item the loop settles by an applied answer (item 3) gets an entry in the decision log's Clarification register (`decision-log.md` § Canonical structure): the question, the option chosen, who decided, the date, the reason, and a `Rule home:` link to the section that now states the design. A `Decided - pending application` item gets its entry when the next request applies it (item 6), not when it is decided. An item made `Rejected` by a `No change: <evidence>` Recommended Answer gets one too. A `Deferred` item, and an item rejected without that Recommended Answer, keep only their chunk 18 entry and its rationale (item 4), and so does an item a record already decides (step 7a, Records first): its Resolution Log row names the record. A decision that replaces an earlier one keeps both entries, and the newer one says it supersedes the earlier. The entry follows the chunks' ID rules: every BRD ID keyed, every use case a link (`sdd-to-lld.md` § Use-case traceability › The link).

**Answer policy.** An answer policy the user set for the run (a standing instruction in the request or a run brief, for example "answer policy: accept the recommended option") answers four kinds of question for the user, each by taking its recommended option or stated default, and no others:

A policy answer follows an actual current prompt or OI, with its recommendation/default and Why. Keep the author's recommendation separate from the recorded decider and answer; settled-text inspection creates no new acceptance, provider fact, reserved adoption, or implementation evidence.

- **This loop.** It answers an item only by accepting its Recommended Answer. It never chooses Defer, another option, a rejection, or an own answer: that answer stays with the user, and the item stays `Open`. One exception: it takes a Recommended Answer that reads `No change: <evidence>` (a finding the reviewer kept after the author showed it wrong), which changes no document. The item becomes `Rejected` with the policy as decider, and the handoff lists it. The item's Resolution Log Outcome ends with `Decided by Policy: <policy> (set by <name>, <date>)` (the Resolution Log has no decider column). An item it leaves `Open` goes to the user, and its own decisions are applied with the user's answers, or after a "later" (items 3 and 5).
- **The output-format prompt** (§ Interactive mode prompt). It takes `chunks`. An existing LLD still keeps its own mode, with no prompt.
- **The direction prompt** (step 2). It takes the default the prompt suggests: the one the inputs give, as the Project Type override in `transform-detection.md` § The mandatory prompt adjusts it, or on an existing LLD the recorded Direction. The prompt is still asked and answered, never silently inferred. The handoff names the direction and says the answer policy chose it, with `Policy: <policy> (set by <name>, <date>)`. The handoff does the same for an output mode the policy chose (step 8).
- **The stack approval** (step 3a). It takes Approve all, the recommended path, and confirms only what that path may confirm (step 3a, item 3). It never changes or overrides a row, never supplies a stack (Replace all needs one only a person can give), and never adopts a reserved dependency (step 3a, item 1): that row stays a proposal. The handoff says the policy answered it (step 8). A later run's question that names a disagreement, such as an override against a changed SDD row, stays with the user (below).

A policy that names part checkpoints (for example "continue at part checkpoints") also passes the stops of a `parts` build and answers the "Continue with part N?" question of a resume (`parts-mode.md` § The checkpoint, § Resuming). A policy that does not name them leaves every part stop to the user.

It never answers:

- A fact only a person or a provider can give (an intake fact such as a source path, a figure, a provider document, a legal basis, a business number, a brand color), nor a Recommended Answer that supplies one: the question or item stays open, and its flags stay as the skill already handles them. A Recommended Answer that depends on such a fact but leaves it as a flagged `> TODO:` with its owner supplies none, and the policy may accept it. A target the business sets (a time limit, an NFR measure, a milestone) that a Recommended Answer proposes with its Why is a choice, not such a fact. A figure that already exists somewhere (a volume, a contract term, a provider's limit) is a fact. The test: when the documents' evidence can build the options, each with its tradeoff, the question is a choice. A value that no offered option sets, or one that a named source not attached to the run would settle, is a fact. For example, a daily reminder once a refund request passes its 2-day approval target, recommended over a weekly digest, is a choice. By contrast, whether goods must be returned before a refund, when the store's returns policy decides it and that policy is not attached, is a fact. A Recommended Answer that adds behaviour no source states but offers options with tradeoffs is also a choice the policy may take. The handoff lists such a choice under the policy choices without a source (step 8). For example: how branches start using the portal, recommended as a pilot at two branches over all branches at once.
- A Recommended Answer that makes a decision the user's standing instructions for the project reserve for the user (for example adopting a new dependency; proposing one, as a `Proposed` decision with its alternative, is not reserved), or that sets a business rule a source document rules out: the item stays `Open`.
- The Brownfield friction prompt (the Project Type override in `transform-detection.md` § The mandatory prompt), the direction question while that prompt is open, or a Project Type question with no default (step 3a): they stay with the user.
- A question that names a disagreement (principle 17): the direction prompt that names a record and the request, a Project Type question that names two records, or an item whose Recommended Answer differs from a record. It stays with the user, and the item stays `Open`.
- An item an application check raised (an OI ID in the Findings cell of an `application check` row in Reviewer Notes), in that request or any later one, unless its Recommended Answer fixes a defect in the applied text and makes no new design choice (no choice between designs, no new dependency, contract, or scope). Such items verify answers already applied, the policy's own included. Any other such item waits for the user. An item the policy answers this way is repaired in the same request (item 6).

With no answer policy, every question waits for the user. A light run is the exception: it answers this loop and the questions above as § Light run says, with its own decider label. A policy may also cover less than this, for example "accept the recommended option except on multi-tenancy items": a question or item its wording leaves out waits for the user, and the item stays `Open` (items 3 and 5). A hop of the documents chain keeps its own skill's stops and asks (step 7b).

**Records.** The policy itself is recorded once, as a delegation, in the decision log's Delegation history (`decision-log.md` § Canonical structure), the first time it answers: `Policy: <policy> (set by <name>, <date>)`, with what it covers and what it leaves to the user. That record creates the log if it does not exist yet. Each answer the policy gives is recorded where that decision is recorded (item 7, and the Resolution Log row; a stack approval in the stack approval record), with the decider written `Policy: <policy> (set by <name>, <date>)`. A content chunk never carries the decider (principle 16).

### 7b. Documents chain (after the acceptance loop, before the handoff)

List each change of this update that the parent SDD, or a source BRD, states otherwise, or that the SDD must state (a contract, a port's behaviour, an error rule, a table the SDD lists). A `⚠ drift` row of a hybrid LLD whose recommendation is "Reconcile in code" changes no document, so it is not on that list. An approved stack override (step 3a) is on it. Its request reads `Update SDD §6 rows <layers> per the overrides in LLD <slug> decision log <links>`. sdd-unifier states each overridden row in SDD §6 with Source `LLD decision ([lld-slug])`, its Notes linking the override entry, and an ADR when its own rules need one. Run that hop now, in the same request, through sdd-unifier. It is a targeted update, which hands a change to a business rule, a use case's behaviour or another BRD-owned fact on to brd-unifier. Then record the SDD version it produced in 16 § 19.1 and in this LLD's Child LLDs row. That record is part of this update. A document that already holds a change only records the new upstream version. This LLD holds the change it sent up, so it only records the versions the hop produced (the SDD's as above, and the BRD's in 16 § 19.1 when the change went on to brd-unifier). So step 3c finds nothing newer to refresh from. Recording the BRD version still re-checks the `BR-n` and `AC-n` labels this LLD cites from the use cases the change touched (`sdd-to-lld.md` § Use-case traceability › The link, item 5): a moved label gets its new position, and a label the reworded rule no longer fits gets new words. That is part of recording the version, not a refresh: no other chunk is regenerated, no step 6a rerun, no second version bump. Recording the version of a hop that carried an approved stack override also adopts the override, when the SDD §6 row now carries this LLD's slug and value and is Confirmed or Locked. In that case, in this update:
- its entry closes as `Adopted by SDD vX.X`;
- its §6.3 (or §6.5.1) Source cell links the SDD §6 row again;
- its `17-specs.md` note is removed (step 3a, item 8).

While that SDD §6 row is still `Proposed` (a reserved dependency the SDD has not confirmed):
- the entry reads `Raised in SDD vX.X (Proposed)`;
- the override stays in force with its Source cell and its `17-specs.md` note as they are;
- it closes as `Adopted by SDD vX.X` only when a later SDD version confirms the row.

A request to override a BRD-mandated or ADR-locked SDD §6 row (step 3a, item 6) is not an LLD override: the hop request reads `Change SDD §6 row <layer> to <value>, asked in LLD <slug>`, it is an SDD change for the SDD owner, the LLD row keeps the SDD value until the SDD states the new one, and the request is recorded in the Clarification register. Until the SDD states it (the hop waits for the SDD owner, or the owner declines it), the override stays `Active`, and the handoff says why. An open item whose Recommended Answer parks a rule the user already decided as an open question for the SDD is applied as this upstream change instead (`Adjusted - applied`). The SDD owner is sdd-unifier run for the person who owns the SDD (the user, unless the SDD names another approver). A question only the SDD or BRD owner can decide is asked now, never parked as a decided rule. It stays a 15 §18.4 row only while it waits for that owner. A change that reaches no upstream document is named in the handoff as `SDD and BRD: no change` with the reason.

**Every proposed endpoint goes up.** Every endpoint this LLD proposes, reads included, is on the list: a § 9.1 endpoint that its owner's SDD `13x` List of APIs does not name, and a § 9.6 port contract that no SDD §15.2 row names. Its request reads `LLD <slug> changed contracts`, listing each one with its 06 anchor. The hop registers it through sdd-unifier's row of that name, in the owner's `13x` List of APIs (a port in §15.2). A 04 § 7.2 Interim Components row added or removed is on the list too: sdd-unifier names it in the owner's `13x` Boundaries. An LLD endpoint that the SDD does not list is never a settled state (`sdd-to-lld.md` § API contract blocks, check 7).

**A change from a CHG.** When this update applies a tracker decided change (step 9), each hop request it raises for that change reads `Decided change <KEY>/CHG-NNN[ (DU-NNN)]: <summary>`, with the same IDs and Link (the CHG row in the tracker's `tracking/changes.md`), in place of the request texts above. sdd-unifier's `Decided change` row runs its bottom-up diff, so an endpoint change needs no second request. A hop run in the same session carries the same CHG and DU IDs.

An answer policy set for an LLD run answers only this LLD's questions: each hop keeps its own skill's stops and asks, unless the policy names that document. When an implementation tracker cites this LLD, its next hop is impl-unifier (`sync`, and `plan` for new scope).

### 7c. Implementation deck brief, chunk 19 (gated, on request)

Chunk 19 (`19-for-ppt.md`, skeleton `chunks/19-for-ppt.md`) is a presentation brief of the implementation design, for a deck-generating agent. It is derived from the finished LLD and adds no requirement and no design. Its layout, states, slide rules, and checks are in `deck-brief-rules.md`. This step holds what is specific to the LLD.

**Guardrail. Chunk 19 cannot be written or refreshed until chunk 18 is cleared. There is no override, even when the user asks for it directly.** Chunk 18 is cleared when it exists and every one of its items has Status `Accepted - applied`, `Adjusted - applied`, or `Rejected`. `Open`, `Deferred`, `Decided - pending application`, and any status outside the chunk 18 legend count as open.

Triggered when the user asks for the deck brief, the implementation deck, or a presentation brief of the LLD, or for a refresh of it (step 9). It is not part of a build or an update: a first build ends without it. In a light run, a request gets the one line of § Light run instead.

1. **Verify the gate against the files.** Read the Status field of every item of chunk 18 (`18-open-items-and-clarifications.md`, or § 21 in a combined LLD) as the file writes it. The master, the handoff of an earlier request, and the Resolution Log do not decide it. A closed value followed only by a parenthesised link (the form of the line before the Resolution line existed, as `_e2e_gate.py` reads it) is closed. Any other text after it, a note in parentheses included, a missing Status field, or a field that cannot be read makes the item open. A chunk 18 that does not exist leaves the gate shut.
2. **Gate shut:** write nothing of chunk 19: no draft, preview, or outline, in a file or in the chat. Set the master's **Deck brief (chunk 19):** line:
   - to `Locked - not written; <reason naming the open items>` when chunk 19 does not exist;
   - to `Stale` there and on the status line of chunk 19, in the same run, when it does (a status mark; in COMBINED mode there is no master: item 6).

   After `Stale` the master's line gives a short reason, separated by ` - `. List each item that is not closed, with:
   - its ID and title;
   - its Status;
   - what is open behind it;
   - its decider (the user, unless the item or the decision log names another);
   - the next action: decide it in the acceptance loop (step 7a), apply a `Decided - pending application` item with the next request that changes LLD content, or settle a `Deferred` item.

   For a missing chunk 18 the next action is the post-generation review (step 7). A user's "just do it" does not open the gate: explain the rule and repeat the list.
3. **Gate open:** read `deck-brief-rules.md`, the skeleton, and the project files (the project instruction file, and `ui-ux-global-constitution.md` when the project has one; never ask for a file the project does not have), then write chunk 19 from the skeleton.
   - Deck settings and the design standard follow `deck-brief-rules.md` § Deck settings and design standard. The fallback source after the constitution is the Primary Color (and the Language & Locale) of each source BRD's chunk 11, the BRDs that chunk 00 lists as Related BRD(s); the default Tone is technical and plain. Two sources that disagree (the constitution against chunk 11, or two source BRDs against each other) are not picked between: raise an `OI-NN` as the last bullet of this item says, and label the row `Provisional (OI-NN)`. Record what was used on the Design standard line.
   - The API statistics are computed from the LLD when the brief is written, as the comment above SL-07 in the skeleton says, and each slide names its source table. An SDD read that a statistic needs (the exposure, Type, and Status of a contract, and the Fallback of an integration) is cited by link. An LLD with no SDD shows no figure that needs one, and the slide says so. An LLD written before chunk 03a or before the § 9.2 blocks gets its slides from what exists: the slide says in plain words which section the LLD lacks, the sections are not added silently, and the handoff makes the one-time offers of step 8.
   - A slide that rests on a value the LLD flags as unconfirmed (a `> Confirm:` or `> TODO:` flag in the cited section; chunk 15 indexes the flags), or on another open point, states it as open, in plain words, with its source section linked (`deck-brief-rules.md` § Faithfulness), and stays `Confirmed`. `Provisional` means only what `deck-brief-rules.md` § States says: a gap found while writing the deck (the next bullet). The flag line itself is never copied into chunk 19.
   - A gap found while writing that the flags do not cover becomes an open item in chunk 18: the next free OI ID, the chunk's schema, Type `Implementation gap`, Status `Open`, a Where that names the LLD section the slide cites (`global` for a Deck settings row), and a Concern that names chunk 19 and the slide or row. The affected slide or Deck settings row is labelled `Provisional (OI-NN)`, chunk 19 is finished, and its state is `Provisional (OI-NN)`. The item is a content change of chunk 18 (§ Output conventions, Versions). It bumps the version and opens a Changes Log row that lists `18` and never `19`. No review pass runs for it. The next acceptance loop presents it (step 7a). It leaves chunk 18 not cleared, so the next request meets a shut gate. A problem that the writing exposes in a source chunk, such as a count that disagrees with its table, is never fixed inside chunk 19: the slide shows what the cited table shows and says that the other source differs, and the item is raised.
4. **Verify, then update the master last.** Run `deck-brief-rules.md` § Verification before presenting, and recount every API statistic against its source table. Then write the master's **Deck brief (chunk 19):** line, turn the chunk 19 row of its chunk table into a link (when the master's dependency graph or reading-order table has no chunk 19 entry, an LLD written before chunk 19 was in the template, this request adds it, as `chunks/lld-master.md` has it), and write the same state on the status line of chunk 19, in the same run. The Basis is the LLD version after any bump of item 3, and Gate verified is the date.
5. **Refresh rule.** An existing chunk 19 is marked `Stale`, on its status line and on the master's line in the same run, when one of these happens after it was written:
   - A content change reaches a chunk its Sources cite (an editorial change is not one: § Output conventions, Versions). A flag added, removed, or reworded in a cited section is one.
   - An item of chunk 18 is raised or reopened, so that chunk 18 is no longer cleared, except the one this chunk's own writing raised, which leaves it `Provisional (OI-NN)`.
   - A section that a slide says the LLD lacks is added.
   - `ui-ux-global-constitution.md` changes.

   A chunk that is both `Provisional` and `Stale` shows `Stale`. A `Stale` mark is a status mark, not a write: a shut gate allows it, and nothing else in the chunk changes. The common rule of step 9 applies it for every update that does one of these. The chunk is refreshed only through this step, gate included:
   - rewrite the slides whose sources changed and the counts that moved;
   - add a slide for new material;
   - leave a slide whose cited sections did not change;
   - keep every ID (a slide taken out stays, marked `(Retired)` with the reason).

   Then set `Up to date` (or `Provisional (...)`), the Basis to the current LLD version, and Gate verified to the date. A logo that is provided or replaced is a write to the Logo row only: it needs the gate, marks nothing `Stale`, and bumps nothing.
6. **COMBINED mode.** Chunk 19 is a separate file, `./lld-[project-slug]/19-for-ppt.md` (create the folder if it does not exist; the decision log lives there too), and is never inside the combined file. Its links target `../LLD-[ProjectName]-v[X.X].md`, with each anchor recomputed from the heading as it stands in the combined file (`chunking.md` § Heading map, Links), and the section name in the link text. There is no master: the status line of chunk 19 is the only record of the state, and `Locked` means the file does not exist. Its footer is `<!-- LLD: ../LLD-[ProjectName]-v[X.X].md | PREV: none | NEXT: none -->`. The combined file's name carries its version, so after every version bump the links of chunk 19 are repointed. Like a `Stale` mark, a repoint is not a write, so a shut gate allows it.
7. **What chunk 19 stays outside.** Writing, refreshing, or marking chunk 19 `Stale` is not a content change of the LLD (§ Output conventions, Versions). It bumps no version, adds no Changes Log row, is named in no `Chunks:` list, and is not in the Table of Contents of a combined LLD. It is never merged (`chunking.md` § Merge handling), and no document reads it as a source. Its `VERSION:` header and its Basis read the LLD version it was last written or verified against. An open item that its writing raises is a separate change (item 3).

### 7d. Update `traceability-map.md` (before the handoff)

Every run that writes or changes the LLD (part 3 of `parts`, a `whole` run, or a step 9 update) updates `<project root>/traceability-map.md` before the step 8 handoff. The file sits beside the hop folders and links each use case to its screens, design, contracts, code and tests. `traceability-map-template.md` holds its layout, its Conventions, and the value format of every column. This skill owns one column, each cell from its source by its rule, never free text:

- **LLD:** every `### <KEY>/UC-NN: <title>` and `### Participates in <KEY>/UC-NN: <title>` heading in the implementation chunks (`04-implementation/<module>.md` § 7.8), the owner blocks first; `GAP` for an active use case (Status `Active` in SDD §7.3) with no block, `NA` for one that is not Active.
- **Header:** the Snapshot (UTC) and the LLD entry of the Sources line.

In COMBINED mode the source is § 7.8 of the combined file.

1. **Own cells only:** rewrite only these cells and header lines. Rows are the brd-unifier's.
2. **Other columns:** a missing or wrong cell this skill does not own, a missing row included, goes to its owner as a handoff request on the board (§ Status board): Request `Traceability: <column> of <KEY>/UC-NN[, ...]: <what is missing or wrong>`, Link the file's absolute path. Never edit it.
3. **Changed rows:** the handoff, and each request it raises, names the use case rows whose cells this run changed, so the next unifier knows which rows to revisit.
4. **No file yet:** write nothing; raise a handoff request to the Product manager (brd-unifier) to create it, and name it in the handoff.
5. **Links:** before the handoff, check that every relative link written resolves to an existing file and heading.

### 8. Present

In `parts`, parts 1 and 2 end with the short part summary of `parts-mode.md` § The checkpoint, not with this handoff. This full handoff closes part 3, or a `whole` run.

After writing the body, the Specs chunk, and the Open Items chunk, and running the acceptance loop (step 7a), surface to the user:

- Generation option used (`parts` or `whole`), and for `parts` the date each part was completed.
- Project name, version, output mode (chunks / combined), direction (from-code / from-sdd / hybrid / partial), and file paths. Also:
  - when the answer policy chose the output mode, the direction, or the stack approval, that it did (step 7a);
  - when a refresh reached most chunks, say in the report and the Changes Log row that it ran as a regeneration under the delta-review rules.
- Number of chunks (if chunks mode) or section count (if combined). Chunk 19 is not counted; the Deck brief item below reports it.
- Number of services covered + names.
- Count of inline Mermaid diagrams generated.
- Count of `⚠ drift` / `🆕 code-only` / `⛔ sdd-only` markers (hybrid only).
- Count of `⚠ policy` findings by severity (every direction that reads code), indexed in `15-open-questions.md` § 18.6.
- Count of `> Confirm:` and `> TODO:` flags (flag count = `> Confirm:` or `> TODO:` at line start or inside a table cell, outside code fences, excluding legend rows, markers quoted in backticks and chunks 15 and 18), indexed in `15-open-questions.md` (author-flagged); in a light run, the light-work flags counted apart (§ Light run).
- Count of Open Items (OI-NN) in `18-open-items-and-clarifications.md` (reviewer-flagged), by status. Also report:
  - when answers were applied, the items applied, the application check's result, the defects repaired after it, and the items it raised that wait for a new request (a `Decided - pending application` item is applied first by the next request that changes LLD content, and that request's loop presents each one still `Open` again, step 7a);
  - each item an answer policy made `Rejected` by taking a `No change: <evidence>` Recommended Answer (step 7a);
  - each item a record settled, with the record and the status it closed with (step 7a, Records first);
  - when the user said "later", that the acceptance loop is pending.
- When an answer policy was set, the policy choices without a source: each Recommended Answer it took that adds behaviour no source states (step 7a, Answer policy), by ID with the behaviour it adds, for the owner's review; `None` when it took none.
- In a light run (§ Light run):
  - the output mode, the direction (with any Brownfield friction), the stack approval, the step 3c refresh, and the Roadmap grouping the run answered, each with its `Light run:` decider;
  - the light run's choices without a source: each recommended option it took that adds behaviour no source states, by ID with the behaviour it adds; `None` when it took none;
  - **Facts only you can give:** every fact only a person or a provider can give that the run left open, with its flag or OI ID and its location; `None` when there is none;
  - the questions and items left to the user (§ Light run, What stays with the user), each with the reason;
  - a light-built parent SDD, with its E2E gate state (step 3b).
- On the first full run after a light build, when the decision log has a `Light run` entry with no `Full rules restored` line (§ Light run, A later full run): the answers the light run took, with their deciders, the stack rows it approved, and the light-work flags this run detailed.
- Stack approval (step 3a):
  - the path taken and who answered (the user, or the answer policy);
  - the rows changed;
  - each override (layer, SDD value, new value) with its state after the documents chain: adopted in SDD vX.X, raised in SDD vX.X (Proposed) while that SDD row is unconfirmed, the version the step 7b hop produced, or `Active` with the reason;
  - each row left a proposal, with its one route to confirmation (step 3a, item 1): a `Proposed in SDD §6` row through SDD §6 (sdd-unifier, with its ADR), and a reserved dependency (a §6.5.1 row that adds a dependency SDD §6 does not name included) by an explicit request that names the row and its decider (step 9);
  - each reserved dependency such a request confirmed, with its decider;
  - the supplied rows Replace all did not apply, and a supplied file's Parts B and C, with the suggestion for sdd-unifier;
  - on an LLD with no stack approval record whose direction runs the approval, the one-time offer to run it (step 3a, item 8).
- Libraries and conventions (`03a-libraries-and-conventions.md`):
  - each §6.5.1 row still `Proposed - needs approval`, with the route that confirms it (the stack approval bullet above);
  - each §6.5.3 departure with its reason;
  - the `⚠ policy` findings that break a §6.5 row, counted in the policy line above;
  - on an LLD with no chunk 03a (combined: no §6.5), after a targeted update, the one-time offer to add it (step 9).
- Data model (`05-data-model.md` § 8.2): on an LLD whose § 8.2 uses the old layout, after a targeted update, the one-time offer to move it to the table format (step 9).
- API contracts (`06-api-contracts.md` § 9.2): on an LLD with any of the three cases below, after a targeted update, the one-time offer to complete them (step 9).
  - a § 9.1 endpoint or § 9.6 port contract that has no block;
  - a block missing a field of the list;
  - a Changes Log that has no row that wrote its blocks (the rows that end the legacy state are a step 9 "complete the API contracts" row, or a first build that wrote the blocks; a first build's row reads `Chunks: none (initial build)`, so its § 9.2 is judged from its shape, record tables or `####` blocks).
- Specs chunk status (`17-specs.md`): Mission ✓ / Tech Stack ✓ / Roadmap ✓ / Project Type ✓ (or flag any that fell back to placeholders, and name each version pin missing from the settled stack with the suggestion to pin it in SDD §6 through sdd-unifier; note if a legacy SDD/BRD Specs was consumed as input).
- Use-case traceability (when the trace applies), one line per source BRD, with these parts:
  - active use cases in scope and how many have a workflow block;
  - merged or removed ones;
  - routes mapped to a screen vs platform pages;
  - test cases cited (automated / not automated / `Pending (BRD 16 not written)`);
  - the flags (missing screens: no `MK-NN` row and no screen ID; BRD chunk 16 `Stale`);
  - then the link count and whether all resolve.

  Example: `REFUNDS v1.0: 4 active (4 traced), 1 merged; 5 routes (4 screens, 1 platform); 9 TCs (8 automated, 1 not) | LOYALTY v1.0: 2 active (2 traced); TCs Pending (BRD 16 not written) | 71 links, all resolve`. An older SDD (no Source BRDs register or no §7.3) is named here, with the suggestion to upgrade it through sdd-unifier.
- Documents chain (step 7b): each hop this update ran, with the version it produced (SDD vX.X through sdd-unifier, BRD vX.X through brd-unifier), the tracker hop when one applies, or `no change` with the reason.
- Decision log (`decision-log.md`): its path and record count when it exists, the records this request added, and, when this request created it on an LLD that had none, that it did (`decision-log.md` § Companion file rules).
- **Implementation deck brief (chunk 19):** its state (`Locked`, `Up to date`, `Provisional (...)`, or `Stale`: step 7c) and, when the chunk exists, its slide count (retired slides excluded) and its Basis. When it is `Stale`, the change that made it so; when it is `Locked` or `Stale` because chunk 18 is not cleared, the items that are open (the list of step 7c item 2). Also report:
  - the design standard it used (the constitution, `[KEY] chunk 11`, or `Recommendation:`);
  - each `Recommendation:` the user must confirm (audience, purpose, length, color palette, typography, language and locale);
  - the slides marked `Provisional` with their OI references;
  - the open values the slides state as open;
  - each OI raised while writing it, by ID.

  A request that only makes or refreshes the deck ends with this item.
- Parent SDD lineage (every run that reads an SDD, step 6c):
  - this LLD's Child LLDs row added or updated, with its Direction and SDD version;
  - on an existing LLD, the step 3c result (SDD and BRDs unchanged, or the newer versions and which chunks were refreshed or left);
  - for an SDD without that table, the suggestion to upgrade it through sdd-unifier.
- Chain handoff check:
  - every `../sdd-[sdd-slug]/...` reference resolves;
  - topic, event and role names and `API-NN` contract names and URIs match SDD §14/§15/§16 character-for-character;
  - SDD content is referenced with an implementation delta, or restated in principle 13's derived views with a source per row;
  - every BRD ID carries a key from the SDD's Source BRDs register.
- **Next hop (Developer, `impl-unifier`):** name it and raise the request. Reuse this skill's own pending request for this LLD when one exists (Status board section, one request per blocker). Otherwise add a row to the board's Handoff requests table (From `Tech Lead`, To `Developer / software engineer`, Request `Start or sync the implementation tracker for LLD <slug> vX.X` (`plan` for new scope, `sync` for a tracked LLD), or, for a change with a change ID, `Decided change <KEY>/CHG-NNN[ (DU-NNN)]: <summary>` in its place (step 7b, A change from a CHG), Why the LLD version and the open items it carries, State `Open`) and set this skill's own row to `Ready for handoff`, Next step pointing to the master. In `solo` mode offer "Next hop: Developer (impl-unifier). Start now, or later?" and follow the Status board section ("now" starts it in the same session where the runtime can; "later" sets the request State to `Later`). In `team` mode raise the request and stop without starting the tracker. When the handoff is made with the acceptance loop pending, the request says so.
- One-line offer: "Want me to switch the output mode?" / "Want me to merge?" / "Want me to fill in section X now that you have decisions?" / "Want me to re-run from-code now that the missing services are scaffolded?" / "Want me to write the implementation deck brief?" (only when chunk 18 is cleared and chunk 19 does not exist; a decline is recorded in the decision log's Clarification register, so the offer is not repeated: principle 17)

### 9. Cross-mode conversion (on explicit request)

One request is one update (§ Output conventions, Versions). The parts of a first build are the exception, as they are one update at 1.0 (`parts-mode.md` § The progress record). When it fires several rows below, as when step 3c finds a new SDD version and a BRD change together, they run as one: one regeneration, one step 6a, one bump. A refresh that reaches most chunks runs as a regeneration under the same delta-review rules. A row that changes LLD content first applies any `Decided - pending application` item (step 7a), and ends with the delta review of step 7 (On an update), the acceptance loop (step 7a), and the application check when answers were applied. It also marks an existing chunk 19 `Stale` when step 7c item 5 says so (a status mark, not a content change).

| User says | Action |
|---|---|
| "merge", "consolidate", "single file", "full doc" (after chunks exist) | Concatenate per `chunking.md` § Merge handling. Write to `./lld-[project-slug]/LLD-[ProjectName]-v[X.X]-MERGED.md`, next to the chunks. Keep originals. **Never merge `decision-log.md` or `19-for-ppt.md`.** |
| "split into chunks", "re-chunk this" (when a combined file exists) | Split per `chunking.md` § Re-chunk handling (the heading map applied backwards). Keep the original combined file. |
| "continue", "next part", "part 2", "part 3" (a part is `Pending` or `In progress` in `[project-slug]-lld-master.md`) | Resume with the next pending part, in order (`parts-mode.md` § Resuming). Read every chunk already written and `decision-log.md` first. |
| "redo part N" | Follow `parts-mode.md` § Resuming (redo a completed part). Decisions taken since are kept, not lost. |
| "just finish it", "do the rest in one go" | Switch to `whole` for the remaining parts; no more checkpoints. |
| "regenerate chunk N", "update section X", "fill in service Y" | Targeted regeneration, leaving the rest untouched. Bump the version (§ Output conventions, Versions). |
| "re-run from-code" (after partial → full) | Re-dispatch agents on the now-complete code; re-fit; bump version. |
| "refresh the trace", or an upstream change the user names or step 3c finds (BRD chunk 16 written, screens or mockups changed, SDD §7.3 changed, a new BRD or BRD version) | Targeted regeneration per `sdd-to-lld.md` § Use-case traceability › Refresh triggers, then step 6a; bump version. |
| "the SDD has a new version", or step 3c finds one | Targeted regeneration per `sdd-to-lld.md` § Use-case traceability › Refresh triggers ("A new SDD version"): the LLD chunks mapped from the changed SDD chunks, 16 § 19.1, this LLD's Child LLDs row (its SDD version), and the chunk 18 items and flags the change answers; then step 6a when the trace applies, and step 6b when a changed SDD chunk feeds the Specs (§1, §6, §13); bump version. |
| "Doc gap <KEY>/GAP-NNN[ (DU-NNN)]: <question>" (a handoff request from the tracker, its doc worker, or sdd-unifier) | Take it (State `Accepted`). When a record already decides the question (a CHG with its decider quote, `decision-log.md`, or a signed upstream document), apply that decision directly as a targeted update that cites it, with no new open item. Otherwise record the question as an open item in chunk 18, with the gap ID and the request ID as Source. The owner decides it through the acceptance loop (step 7a). A changed answer is a targeted update (step 6a when the trace applies; bump version) that runs the documents chain (step 7b, principle 15) and sets the request `Done`, with Closed (UTC), the handoff naming the version that records the answer. When the LLD already states it, set `Done` and write `No change: <evidence>` (the section). When the point belongs to another skill, set `Declined`, naming the owner. An optional ` (DU-NNN)` after the ID is the tracker's doc update; every hop request this change raises keeps it. |
| "Decided change <KEY>/CHG-NNN[ (DU-NNN)]: <summary>" (a handoff request from the tracker, its doc worker, or sdd-unifier carrying it down, its Link the CHG row in the tracker's `tracking/changes.md`), or the same change run by the tracker's doc worker or by sdd-unifier as a documents-chain hop in the same session | Take it (State `Accepted`). Read the CHG row: the decision, its decider quote, and the anchors it names. The decider quote is the acceptance: nothing is asked again unless a record disagrees (principle 17). Apply it as a targeted update (step 6a when the trace applies; bump version), with its delta review (step 7, On an update) and the documents chain (step 7b). Its hop requests follow step 7b, A change from a CHG. Record it in `decision-log.md` as a Direct design instruction with the CHG ID as its Source. Set a board request `Done`, with Closed (UTC). The handoff names the version that records the change, for the CHG Follow-up. When the LLD already states it, set `Done` and write `No change: <reason>` (the section). When the point belongs to another skill, set `Declined`, naming the owner. |
| "change the stack", "override [layer]", "run the stack approval" (also the one-time offer on an LLD with no stack approval record, step 3a, item 8), or "approve [row]" (a reserved dependency, a §6.5.1 row that adds a dependency included: step 3a, item 1) | For "approve [row]", no approval question is asked (the three-path question of step 3a does not run): the request is checked for the row and its named decider (the person the project's rules name, or the user when they name none), and a `Proposed in SDD §6` row is pointed at SDD §6, not confirmed here. For the other requests, step 3a's stack approval for the rows named, or for every row on the offer, recorded in the stack approval record; an override goes up through step 7b. A reserved dependency is confirmed only when the request names the row and its decider: the stack approval record then holds the row, the decider, and the date, and the row's mark goes. When the request does not name the decider, ask for the name; Approve all never confirms such a row. Then a targeted regeneration of the chunks that state a changed row (03 § 6.3, 03a § 6.5.1 for a library row, 17 § 2, and every chunk the change reaches); bump version. A decline of the offer is recorded in the decision log's Clarification register, so the offer is not repeated (principle 17). |
| "add the libraries and conventions", "add chunk 03a", or the one-time offer on an LLD with no `03a-libraries-and-conventions.md` (combined: no § 6.5; step 8) | Write chunk 03a (combined: § 6.5 after § 6.4) as step 6 says for the LLD's direction, from the settled stack and the rules the LLD already follows. In from-sdd, its library rows go through the Group B approval (step 3a, item 8), recorded in the stack approval record. In from-code, hybrid, and partial, §6.5.1 is filled from the manifests and call sites (step 5: a Phase 1 dispatch limited to ask 17, when the LLD holds no ask 17 evidence), and the approval runs only for the rows no manifest pins (step 3a, item 9). Link it from the master, set the NEXT footer of 03 and the PREV footer of the 04 files (footers change no version), and leave the text of the existing service files as it is until they are next regenerated. Bump the version; the Changes Log row lists `03a` after `Chunks:`. A decline is recorded in the decision log's Clarification register, so the offer is not repeated (principle 17). |
| "complete the API contracts", "fill in the § 9.2 blocks", or the one-time offer on an LLD with a § 9.1 endpoint or § 9.6 port contract that has no block, or a block missing a field of the list (step 8) | Write each missing block and complete each incomplete one as `chunks/06-api-contracts.md` § 9.2 says, from the SDD contract its API ID links, the owner's `13x` rows, and the code, by `sdd-to-lld.md` § API contract blocks; a value no source gives is proposed and flagged. A block that is already complete, and the rest of the LLD, stay as they are. Run that section's checks. Bump the version; the Changes Log row lists `06` (and `15` when a flag changed). That row is what ends the legacy state of the § 9.2 for the reviewer (step 7). A decline is recorded in the decision log's Clarification register, so the offer is not repeated (principle 17). |
| "make the deck brief", "the implementation deck", "a presentation brief of the LLD", "refresh the deck", "update the deck brief" | Step 7c (gated): verify chunk 18 against the file first. Gate shut means nothing is written, the Deck brief state reads `Locked` (`Stale` when chunk 19 exists), and the user gets the list of the items that are open. Gate open means chunk 19 is written, or, when it exists, refreshed through the gate. The deck itself changes no LLD content (no version bump, no Changes Log row, no step 6a rerun, no review pass); an open item its writing raises is a separate content change of the LLD (step 7c item 3). In a light run it is skipped with one line (§ Light run). |
| Any targeted update of an LLD whose § 8.2 (`05-data-model.md`) uses the old layout (one table per service of the columns `Table`, `Column`, `Type`, `Constraints`, `Notes`, `Source`; written before the table format) | Do what was asked, reading the layout as it is: its Constraints cell gives the keys and whether a column is NOT NULL, and it has no Table purpose to check. A table the update adds follows the layout that service's § 8.2 already uses. Then offer once to move that service's § 8.2 to the table format of `chunks/05-data-model.md`: each table gets its Table name, a Table purpose, and Column details, where Column becomes Column name, Type becomes Data type, an old row that lists several columns becomes one row per column, Notes moves into Description (a Notes cell shared by several columns is repeated in each column's Description where it applies to each, split where it names columns, and otherwise left as a `[NEEDS CLARIFICATION: <what the note covers>]` marker), and what the Constraints cell states beyond nullability stays in Constraints (an `indexed` mark is checked against § 8.3, which stays the home of every index, and a missing index is added there). Nullability is carried only where the old row states it. A PK column and a column whose Constraints state NOT NULL read Required. A column stated NULL, or "NULL until ...", reads Optional, with the condition in its Description. A column whose nullability the old row never states gets `[NEEDS CLARIFICATION: is <column> required]` in its Required or optional cell, never a guess. A Table purpose is carried over from the SDD table it derives from, before any marker is written. One that nothing states is a `[NEEDS CLARIFICATION: why <table> exists]`, never invented. Never rewrite the tables without asking. If the user accepts, it is a content change of that update (§ Output conventions, Versions), and the Changes Log row lists `05`. A decline is recorded in the decision log's Clarification register, so the offer is not repeated (principle 17). |
| Any run on an LLD whose master is still `lld-master.md` (written before the `[project-slug]-lld-master.md` name) | Rename it to `[project-slug]-lld-master.md`, update the chunk footers and this LLD's Child LLDs row in the SDD, and name the rename in the handoff. |
| Any run on an LLD whose metadata or master still says `Mode` (the field in `00-metadata.md` or the combined cover, the `Mode Summary` heading, the Changes Log column, and the master's `Mode:` line and Document Metadata row) | Read `Mode` as `Direction` and rename it in place (`Mode Summary` becomes `Direction Summary`). The rename bumps no version and is named in the handoff. |
| Any request that changes LLD content, on an LLD whose chunk 18 (or §21) still has `Recommendation` fields or `Resolved` statuses | Migrate it first. Rename each `Recommendation` to `Recommended Answer`. A `Resolved (link)` item becomes `Accepted - applied`, or `Adjusted - applied` when its Resolution Log Outcome names an option other than the one its Recommendation picked, and moves its link to a separate Resolution line. The How to read table takes the current field and status rows. The migration alone changes no content (it adds nothing after `Chunks:`) and is named in the handoff. |

---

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

## Reference files (read these when the situation calls for them)

- `TEMPLATE-COMBINED.md`: the single-file template. Read at the start of any COMBINED-mode generation.
- `chunks/*.md`: the per-chunk template skeletons. Read at the start of any CHUNKS-mode generation.
- `chunks/lld-master.md`: the master index template; written per project as `[project-slug]-lld-master.md`.
- `chunking.md`: canonical chunk map, naming convention, merge rules, per-service split.
- `decision-log.md`: the reference for the decision log, the companion file the skill writes to `./lld-[project-slug]/decision-log.md` (this file is the structure and the rules, not the output). What belongs in the log (the stack approval record, the clarification register, the delegation history, superseded choices), its canonical structure, how it relates to the chunks and to design rationale, and the companion-file rules (created on first use, linked from `[project-slug]-lld-master.md`, never merged). Read whenever a decision is raised, taken, or applied.
- `eco-system-template.md`: the format of a full-stack file the user supplies on the Replace all path of step 3a. Read when the user takes that path.
- `deck-brief-rules.md`: the rules for the deck brief, chunk 19: chunk layout, states, deck settings and design standard, the instructions for the deck-generating agent, slides, faithfulness, gate and refresh, exclusions, and the checks before presenting. Read before chunk 19 is written or refreshed.
- `modes.md`: chunks vs combined behavioural details.
- `parts-mode.md`: the generation option. The three parts, what each settles and what the user reviews, the checkpoint (stop and wait), the exit checklists, the back-fill of earlier parts, ID stability, the progress record in `[project-slug]-lld-master.md`, and resuming. Read at the start of every CHUNKS-mode first build and every resume.
- `transform-detection.md`: rules for asking the direction question and resolving partial-code cases.
- `sdd-to-lld.md`: explicit SDD→LLD field mapping, the use-case traceability rules (keys, links, anchors, homes, gaps, checks, Child LLDs row, refresh), the API contract block rules, and Specs ownership & synthesis rules (read in from-sdd and hybrid, and in from-code when an SDD is given; in from-code without an SDD, only its § API contract blocks checks).
- `code-extraction.md`: how to drive `code-explorer` + `docs-architect` to populate the LLD (read in from-code direction).
- `hybrid-drift.md`: two-pass orchestration + section-by-section diff rules (read in hybrid direction).
- `pattern-rules.md`: CLAUDE.md design rules → triggering conditions for from-sdd; pattern-detection heuristics for from-code.
- `confidence-rules.md`: high/medium/low tiering + structural-vs-semantic weighting.
- `lld-quality.md`: what makes a substantive section vs a thin one (analogous to `sdd-quality.md` in sdd-unifier).
- `mermaid-diagrams.md`: diagram conventions, which diagrams default to inline Mermaid vs Miro link.
- `mermaid-syntax.md`: the Mermaid syntax cheatsheet for the five dialects; a shared file (line 1 names its copies).
- `agent-orchestration.md`: dispatch templates for `feature-dev:code-explorer` and `code-documentation:docs-architect`.

---

## Output conventions

- **Project slug**: kebab-case, lowercased, derived from project name.
- **Chunked output folder**: `./lld-[project-slug]/`.
- **Master index**: `./lld-[project-slug]/[project-slug]-lld-master.md`. Its Related SDD line links to the SDD master. It also holds the Generation Progress section (a `parts` build adds the Part table; a whole build keeps only the Generation line; `parts-mode.md` § The progress record).
- **Per-service implementation files**: `./lld-[project-slug]/04-implementation/[service-slug].md`, one per service. The folder is created even if there is only one service.
- **Chunked filenames**: `NN-short-title.md` (two-digit prefix; a chunk added between two others takes a letter suffix, as in `03a-libraries-and-conventions.md`). See `chunking.md`.
- **Combined output filename**: `LLD-[ProjectName]-v[X.X].md` (PascalCase project name). A request that writes the combined file under a new version name re-points the decision log's `Rule home:` links to it (a link change, bumps nothing).
- **Merged-from-chunks filename**: `LLD-[ProjectName]-v[X.X]-MERGED.md`, written inside `./lld-[project-slug]/` next to the chunks (`chunking.md` § Merge handling).
- **Decision log**: `./lld-[project-slug]/decision-log.md`, the companion file next to the master (in COMBINED mode the folder is created for it, and the file still lives there, outside the combined file). It is an output of the run; the `decision-log.md` in the skill folder is only its reference. Created on first use, linked from the master, never merged into merged or combined output. It is not a chunk: it has no chunk number and is never listed after `Chunks:`.
- **Implementation deck brief**: `19-for-ppt.md`, in `./lld-[project-slug]/` (in COMBINED mode the folder is created for it), written only on request once chunk 18 is cleared (step 7c). Never merged into merged or combined output, and no document reads it as a source. Rules: `deck-brief-rules.md`.
- **Encoding**: UTF-8, LF line endings.
- **Tables**: pipe-table format, no hard line wrap.
- **Punctuation**: no em dash characters in generated documents; use a comma, a colon, or a short hyphen with spaces.
- **Use case links**: `[KEY/UC-NN](<relative path from this file to the BRD file holding the heading>#<anchor of that heading>)`, e.g. `[REFUNDS/UC-04](../../brd-refunds-portal/06b-use-cases-branch-manager.md#uc-04-approve--reject-refund)` from a `04-implementation/` file. Parts follow the link: `step 5`, `A1`, `E1`, and `BR-n` / `AC-n`, which are positions and always carry a short label, as brd-unifier writes them (`[REFUNDS/UC-04](...) AC-3: customer is notified`). Test cases, screens, and `MK-NN` follow the same keyed form. Rules: `sdd-to-lld.md` § Use-case traceability.
- **Versions**: one update, one version. An update is one request, from its first change to its handoff. The first build (the body, the Specs, the review, and any answers applied before the handoff with their check) is one update, at 1.0. In `parts` it spans up to three requests and is still one update, at 1.0 (`parts-mode.md` § The progress record). The update's first content change bumps the version one minor step (1.2 to 1.3, 1.9 to 1.10; a major step only when the user asks for one) and opens one Changes Log row. Every later change in the update goes into that row, also after a pause. The row ends with its review stamp (chunk 00, Changes Log comment) and then `Chunks:` with every chunk whose content changed, by its number (a per-service file by its name, `04-implementation/<service>.md`; a combined LLD lists sections; the first build's row ends with `Chunks: none (initial build)`). The master and `00-metadata.md` carry the current version. Every other chunk keeps the version in which its content last changed. These are not content changes and bump nothing:
  - links (adding a missing BRD key to a citation, or setting an upstream version in a link label to the one 16 § 19.1 records, included);
  - footers;
  - the master's index rows;
  - a chunk 15 location that only follows its flag;
  - the legacy renames and the chunk 18 migration of step 9;
  - the records of `decision-log.md`;
  - chunk 19 written, refreshed, or marked `Stale` and the master's Deck brief line (step 7c item 7);
  - the master's Generation Progress section;
  - this LLD's own row in the SDD's Child LLDs table.

  A flag added, removed, or reworded changes its chunk 15 rows and counts. An accepted refresh changes the upstream state in 16 § 19.1. Both are content changes, so chunk 15 is listed when a flag changed, and chunk 16 when § 19.1 changed. No two rows share a version.

- **Version bookkeeping:** date an update's row by the request's first content change. Date the first build's initial row when the first build completes (in `parts`, when part 3 completes). Exclude routine cover/version/footer synchronization and the master's index rows from the semantic Chunks list. Include substantive metadata (16 § 19.1 included) or review-content changes (a new coverage row included) in it.

---

## Things this skill never does

- Never emits `.docx`, `.pdf`, `.xlsx`, or any non-Markdown output unless the user explicitly asks.
- Never silently picks a direction (from-code / from-sdd / hybrid). Always asks per step 2. A light run answers it itself, by § Light run, and names the answer in the handoff.
- Never invents class names, method signatures, table columns, topic names, or version pins to fill a section. Missing detail → confidence flag.
- Never creates, renumbers, or re-titles a use case, test case, screen ID, or `MK-NN`: they belong to the BRD. Behaviour no BRD use case covers is never a new UC: it gets a `### Workflow:` block when the BRD or SDD asks for it, and is an open question otherwise (`sdd-to-lld.md` § Use-case traceability).
- Never writes into the SDD, except this LLD's own row in the SDD's Child LLDs table. A change the SDD must state goes through sdd-unifier (step 7b).
- Never produces a "here's a summary, let me know if you want the full version" preview. Generates the actual deliverable.
- Never silently drops template sections. Empty sections keep their heading and write `Not applicable for this service.` (with a flag if surprising).
- Never modifies the embedded templates (`TEMPLATE-COMBINED.md` or `chunks/*.md`) during a generation run: they are read-only references.
- Never writes the conditional `14-frontend.md` chunk when the target has no UI surface. The chunk is omitted, not stubbed.
- Never blocks low-confidence sections from emitting. Per `confidence-rules.md`, low confidence emits with a `> TODO:` flag plus best-guess content. The reviewer decides what to keep.
- Never treats a default as a decision. A rule the project instruction file or the SDD states is applied with attribution. A default no source states is a proposal until it is confirmed: by the stack approval (step 3a), or, for a reserved dependency, only by its decider (step 3a, item 1; principle 10).
- Never settles the runtime stack silently: the stack approval (step 3a) settles every row in the scope of step 3a, item 9. A light run takes Approve all, records it, and names it in the handoff.
- Never lets a light run answer a fact only a person or a provider can give. It stays open and is listed under **Facts only you can give** (§ Light run).
- Never marks an approved stack override as drift. It is an approved deviation, recorded in `decision-log.md` and carried up to SDD §6 through sdd-unifier (step 7b).
- Never writes or refreshes chunk 19 (the implementation deck brief), not even as a draft, preview, or outline, in a file or in the chat, while chunk 18 is not cleared, and never in a light run. There is no override.
- Never merges `19-for-ppt.md` into the merged or combined LLD.
- Never starts the next part in `parts` without the user's go-ahead (or an answer policy that names part checkpoints: step 7a, Answer policy; or a light run: § Light run), never skips a part or changes their order, and never rewrites a completed part on a resume (only the back-fill touches it).
