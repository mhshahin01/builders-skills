# BRD Unifier

Version 1.3 (2026-12-23).

The requirements stage of the suite: it converts ideas, SoWs, and existing documents into the house-template Business Requirements Document (stage 2, Requirements). It acts as the Product manager (Product Management & Business Development). The chain runs pre-BRD, then BRD, then Pre-SDD, then SDD: a G3-signed Pre-SDD is required for every new SDD built from BRDs (`sdd-unifier` step 2a). Part of the Product Documentation Skill Suite (see the repo-root `README.md` for the full lifecycle).

Guide documents (English Word and deck, two sample designs): [guides/](guides/).

---

## What

`brd-unifier` generates, transforms, or reformats a Business Requirements Document (BRD or BRD-HLD) into the user's standardised template. It can build a fresh BRD from a conversation, topic seed, or raw notes, and it can re-shape an existing document (a SoW, project brief, product spec, or RFP scope, a pre-BRD from `pre-brd-unifier`, a proposal from `proposal-unifier`, an old-format BRD, a flat scope doc, a single-file BRD that needs chunking, or a chunked BRD that needs combining) into the template.

The BRD is business language only: the WHAT, never the HOW. No technology names, protocols, or implementation terminology in the body. Technical mandates found in source material are parked verbatim in Appendix § Technical Inputs for the SDD, and the technical design itself belongs to `sdd-unifier`.

The embedded templates are the authoritative source: `TEMPLATE-COMBINED.md` for the single-file layout and `chunks/*.md` for the chunked layout.

**Chunk map:**

| Chunks | Content |
| ------ | ------- |
| 00-04 | Cover and changelog, executive summary, glossary and assumptions, domain concepts, scope and personas |
| 05, 06a..., 07 | User journeys with use-case diagrams, one detailed UC-NN use-case chunk per persona, Users & Use Cases Matrix |
| 08-12 | Business-level integrations, reporting, NFRs as business expectations, summary and UI/UX, appendix and wishlist |
| 13 | Open Items and Clarifications (reviewer output) |
| 14 | Product-manager to-do: resolve open items, consistency check, grill-me session, Figma mockups, use-case diagrams and flowcharts |
| 15-17 | Implementation plan, UAT/BAT test cases, presentation and video brief |

## Why

- **Business language only, enforced.** The BRD states the WHAT in plain language. Technical content is never spread into the body; it is parked verbatim in the appendix for the SDD, so nothing is lost and nothing leaks.
- **User-journey first.** Requirements are per-persona use cases (UC-NN) with numbered steps, alternate and exception flows, business rules, and acceptance criteria, not abstract feature statements. Every persona gets a journey, a use-case chunk, and a column in the matrix. Every use case carries a Phase, a Priority, and a Complexity; chunk 05 opens with UC Stats that count them.
- **A real review, not a confirmation.** Every full generation ends with a cleared-context adversarial reviewer subagent that writes chunk 13 (Open Items and Clarifications). Each item carries options with tradeoffs, a paste-ready Recommended Answer, and the Why. The skill then walks the user through accept, adjust, defer, or reject, and applies accepted answers to the body. The reviewer also returns a coverage record, one row per risk area: a review with no findings is valid when every area was checked, and it is re-dispatched only when an area is unchecked, a finding lacks evidence, or the author holds a finding wrong. A re-dispatch never changes an item's status: a finding the reviewer keeps after the author showed it wrong carries a `No change: <evidence>` Recommended Answer that the acceptance loop decides.
- **Parts by default, with a real stop.** In chunks mode the BRD is written in three parts, stopping after parts 1 and 2 so scope, personas, and the use-case list are agreed before the detail is written. A light run passes these stops.
- **The matrix is derived, never authored.** The Users & Use Cases Matrix is built from the completed use cases and cross-checked both directions; a contradiction means the use case is fixed first, never the matrix.
- **Gaps are flagged, never papered over.** Anything the source does not cover becomes `**[NEEDS CLARIFICATION: ...]**`; nothing is invented to fill a table.
- **Delivery chunks are earned.** Chunks 15-17 (implementation plan, UAT/BAT test cases, presentation brief) are locked behind a delivery gate (conditions G1-G5): every to-do step in chunk 14 complete with evidence and every item resolved. `Deferred` does not count, and there is no override. A light run reads a smaller gate, G1 and G2 (SKILL.md § Light run).
- **Answer policy and stand-ins.** The user can set an answer policy for a run, for example to accept the recommended option. It answers only questions that carry a recommended option or a stated default, and never supplies a fact only a person or a provider can give. It can also name stand-ins for the Product Owner, Mockup and Approver tasks. The rules are in SKILL.md step 8 (Answer policy, Stand-ins).
- **The chain runs both ways.** A change to a use case, rule, persona, integration or screen goes down the chain in the same request (the Pre-SDD when the project has one, the SDD, each child LLD, and the implementation tracker when one exists). A decision taken downstream that changes a BRD-owned fact comes back up through this skill. See SKILL.md core principle 17.
- **One fact, one home.** UC IDs, persona names, and integration partner names stay stable across revisions so the downstream SDD and LLD can reference them (`INT-NN` IDs belong to the SDD, not the BRD); nothing is restated across chunks. Decision history lives in `decision-log.md`, the companion register, never in the body.

## How

### Usage

```text
brd-unifier [chunks|combined] [parts|whole] [light]
```

| Argument | Action |
| -------- | ------ |
| `chunks` | Multi-file chunked output, one `.md` per template section grouping, in `./brd-[project-slug]/`. Default. |
| `combined` | Single consolidated file `BRD-[ProjectName]-v[X.X].md`. |
| `parts` | Parts (with checkpoints): write the BRD in three parts (00-05, then `06*` and 07, then 08-14), stopping for the user's review after parts 1 and 2. Default in chunks mode. |
| `whole` | Write chunks 00-14 in one run. Always used in combined mode and for pure conversions and targeted updates. |
| `light` | A light run with no stops: the part checkpoints are passed, and each question answers itself from a source fact, then an earlier answer, then its recommended option. A fact only a person or a provider can give stays open and is listed under "Facts only you can give". No grill-me, no Figma (an offline HTML prototype instead, built but not approved), no use-case diagrams or flowcharts, no Miro board, no chunk 17, and only the consistency reruns the delivery gate needs (the third run's corrections are applied in the same run, with one last check of only the lines they changed). The gate is G1 and G2, and chunks 15 and 16 follow in the same run. The reviewer and plain-language passes still run. A later run without `light` restores the full rules (SKILL.md § Light run). |
| (empty) | Resume check first: if `[project-slug]-brd-master.md` shows a part Pending or In progress, continue it; a finished BRD is updated in its own mode without the prompt; otherwise prompt for the mode (chunks is the default). |

Invocation prefix depends on the agent: `/brd-unifier chunks parts` in Claude Code, `$brd-unifier chunks parts` in Codex, `/skill:brd-unifier chunks parts` in Kimi Code. Or describe the task in plain words ("turn this SoW into a BRD") and the agent picks the skill from its description. Words count as arguments too: "in one go" means `whole`, "part by part" means `parts` (with checkpoints), and "light run" means `light`. `phase=N` is retired: every use case of every phase is detailed and carries its own Phase (SKILL.md § Use-case attributes).

### The workflow

- **Step 1. Resolve mode and generation option.** From the arguments or the interactive prompt (chunks is the default; never guessed silently). A resume check on `[project-slug]-brd-master.md` runs first, so an interrupted parts run continues instead of restarting.
- **Step 2. Resolve intent.** Generate (fresh BRD from a conversation, raw notes, or a seed) or transform (re-shape an existing document, such as a SoW, a pre-BRD, a proposal, or an old BRD, into the template), per `transform-detection.md`. Both end in the same output mode. When a pre-BRD or a proposal arrives and the BRD already exists, that BRD is updated instead: you see every difference in one list, then decide each one, and the accepted changes make one new version.
- **Step 3. Intake.** At most three questions: project name, source material, personas. Answers already in the conversation are not re-asked.
- **Steps 4 to 6. Plan, diagram policy, and generate.** Enumerate the chunks (one use-case chunk per persona, plus `14-todo.md`) and write them from the embedded skeletons. Diagrams are inline Mermaid with a prose summary; Miro only on explicit request. Transforms preserve verbatim numbers, dates, and commitments.
- **Step 6a. Build the matrix.** The Users & Use Cases Matrix (chunk 07) is derived from the completed use cases, cross-checked in both directions, with conditional access footnoted.
- **Step 6b. Plain-language pass.** Mandatory reread of every chunk against `writing-style.md`: short sentences, common words, no number, rule, or exception dropped.
- **Step 7. Adversarial review.** A cleared-context reviewer subagent hunts gaps, ambiguities, risks, matrix inconsistencies, and technical leaks, and writes chunk 13 with a Recommended Answer and Why per item.
- **Step 8. Acceptance loop.** The user decides each Open Item (accept, choose another option, defer, or reject), or an answer policy the user set for the run accepts the recommended answers; accepted answers are applied to the body and recorded in `decision-log.md`. Every item still `Open`, including one left for later, is presented again by the next request's loop.
- **Steps 8a and 9. Write the to-do, then present and hand off.** `14-todo.md`: the open-items register, consistency check (C1-C10), grill-me inputs, mockup coverage (each row lists the links in its frames and the URLs sent in emails or notifications, in their exact form, for the LLD's routes), gated-diagram tracking, and the delivery gate block. At the hand-off it offers the next hop, Pre-SDD (E2E Architect), now or later, and raises `Hand-off: BRD <KEY> v<version> is ready` on the status board (`unifier-status.md`; see SKILL.md § Status board). A Pre-SDD signed at G3 is required before any new SDD built from BRDs.
- **Steps 8b, 8c, and 10. Gated follow-ons and later requests, on later invocations.** Step 8b adds use-case diagrams and flowcharts once to-do steps 1-3 are confirmed (in parallel with the to-do step 4 mockups). Step 8c writes chunks 15, 16, 17 in order, only once the delivery gate (G1-G5) verifies open against the files. Step 10 handles cross-mode conversion (merge, re-chunk, regenerate one chunk, refresh the to-do) on explicit request, and takes the board requests addressed to the Product manager: a pre-BRD hand-off, a "Create the BRD" request from `sdd-unifier`, follow-up questions from `pre-sdd-unifier` or `sdd-unifier`, and the implementation tracker's (or its doc worker's) two forms: `Doc gap <KEY>/GAP-NNN[ (DU-NNN)]: <question>` for a question nobody has decided, and `Decided change <KEY>/CHG-NNN[ (DU-NNN)]: <summary>` for a change already decided, whose CHG decider quote is the acceptance (SKILL.md step 10).
- **Step 8d. Traceability map.** Before the handoff, every run that writes or changes the BRD updates `traceability-map.md` in the project root: its rows, the UC, Persona, Screens, and TC (UAT/BAT) columns, the cross-cutting NFR and UI/UX rows, and the Design file line. It creates the file from `traceability-map-template.md` when it does not exist, and raises a handoff request for a wrong cell it does not own.

### Outputs

- Chunked: `./brd-[project-slug]/` with `NN-short-title.md` chunks (`06a`, `06b`, ... per persona), `[project-slug]-brd-master.md` with its Generation Progress table, and `decision-log.md`, the companion decision register.
- Combined: `./BRD-[ProjectName]-v[X.X].md`, with `14-todo.md`, `17-for-ppt.md`, and `decision-log.md` kept as separate files in `./brd-[project-slug]/`.
- Merged (on request): `./brd-[project-slug]/BRD-[ProjectName]-v[X.X]-MERGED.md`, next to the chunks, which are kept.
- Delivery chunks, once the gate opens: `15-implementation.md`, `16-uat-bat-test-cases.md`, `17-for-ppt.md` (in combined mode, 15 and 16 are appended as the last two sections).
- Light run only: `./brd-[project-slug]/prototype/[project-slug]-prototype.html`, the offline HTML prototype of to-do step 4 (built, not approved).
- Status board: `unifier-status.md` in the project root, shared by every chain skill. This skill keeps its own row (Product manager), raises its handoff requests, and takes the requests addressed to it (SKILL.md § Status board).
- Traceability map: `traceability-map.md` in the project root, shared by every chain skill. This skill creates it and owns its rows and the BRD columns (SKILL.md step 8d).
- Markdown only, UTF-8, pipe tables, no hard line wrap. No `.docx` or `.pdf` unless explicitly requested. A light run adds its one HTML prototype.

### Reference files

| File | Contents |
| ---- | -------- |
| `SKILL.md` | The skill itself: arguments, the workflow steps (1 to 10, with 6a, 6b, 8a, 8b, 8c, 8d), principles, the Status board, and output conventions |
| `TEMPLATE-COMBINED.md` | The single-file template, read at the start of any combined-mode generation |
| `chunks/*.md` | The per-chunk template skeletons, read at the start of any chunks-mode generation |
| `chunking.md` | Canonical chunk map, naming convention, heading map, merge and re-chunk rules |
| `modes.md` | Chunks vs combined behavioural details |
| `parts-mode.md` | The three parts, the checkpoint stop, exit checklists, back-fill, progress record, resuming |
| `transform-detection.md` | Rules for deciding generate vs transform |
| `sow-transformation.md` | Mapping SoW or existing-BRD content into the template |
| `pre-brd-and-brd-mapping.md` | Mapping a pre-BRD into the template (§ pre-BRD to BRD), beside the reverse table `pre-brd-unifier` uses, row for row. Shared byte for byte with `pre-brd-unifier` |
| `proposal-and-brd-mapping.md` | Mapping a proposal into the template (§ Proposal to BRD), beside the reverse table `proposal-unifier` uses. Shared byte for byte with `proposal-unifier` |
| `mermaid-diagrams.md` | Inline Mermaid conventions for every diagram, plus the Miro-on-demand flow |
| `mermaid-syntax.md` | Mermaid syntax cheatsheet for the five dialects; a shared file (line 1 names its copies) |
| `traceability-map-template.md` | The layout, Conventions, and value format of every column of the project's `traceability-map.md`; a shared file (line 1 names its copies) |
| `use-case-quality.md` | The bar for a substantive use case, flowchart quality, matrix consistency rules |
| `writing-style.md` | The plain-language style: rules, word list, and the mandatory plain-language pass |
| `decision-log.md` | The companion decision register: what belongs there, its structure, the companion-file rules |
| `delivery-chunks.md` | The rulebook for chunks 14-17: the delivery gate (G1-G5), to-do evidence rule, consistency check, task and test-case formats, refresh rules, and the light run's to-do, gate, and prototype |
| `chunks/14-todo.md`, `chunks/15-implementation.md`, `chunks/16-uat-bat-test-cases.md`, `chunks/17-for-ppt.md` | The delivery chunk skeletons, used in both modes |
