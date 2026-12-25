# Delivery Chunks (14-17)

Four delivery chunks turn the finished BRD into action: what the product manager must close (14), what gets built and in what order (15), how the business accepts it (16), and how it is presented (17).

**Chunk 14 is written on every full generation (in `parts` generation it closes part 3). Chunks 15, 16, and 17 are locked until chunk 14 is fully cleared.** See § The delivery gate.

This file is the rulebook for those four chunks. The skeletons live in `chunks/14-todo.md`, `chunks/15-implementation.md`, `chunks/16-uat-bat-test-cases.md`, `chunks/17-for-ppt.md`.

---

## The four chunks at a glance

| # | File | Purpose | Primary reader | Generated when | In merged / combined BRD | Read by `sdd-unifier` |
|---|---|---|---|---|---|---|
| 14 | `14-todo.md` | Prioritised product-manager checklist: resolve open items, consistency check, grill-me, Figma mockups, use-case diagrams and flowcharts | Product manager | **Every full generation** (in `parts`, at the end of part 3) | **No** - always a separate file | No |
| 15 | `15-implementation.md` | Dependency-ordered implementation plan consolidating every `06*` use case and every stated section capability with no use case | Implementation agents | **Only when the delivery gate is open** | Yes | Input context only |
| 16 | `16-uat-bat-test-cases.md` | UAT/BAT test cases traced to use cases, requirements, and tasks | Business testers, QA | **Only when the delivery gate is open** | Yes | Input context only |
| 17 | `17-for-ppt.md` | Executive presentation brief plus a series of 30-second use-case videos | Deck and video generating agents | **Only when the delivery gate is open** | **No** - always a separate file | No |

**The order is fixed: 14 -> 15 -> 16 -> 17.** Chunk 14 is written on every full generation, in both modes, after the Open Items acceptance loop (SKILL.md step 8); in `parts` generation that is the end of part 3. Chunks 15, 16, and 17 follow on a later run, once the gate is open. After any of them is written, return to 14 and update its links, `Blocks` column, and Downstream outputs table.

---

## The delivery gate (guardrail for 15, 16, 17)

**Rule.** Chunks 15, 16, and 17 cannot be generated or refreshed until every action item in `14-todo.md` is closed. There is no override, even when the user asks for the chunks directly.

**The gate is open only when all of this is true**

| # | Condition | How to verify (never trust the status cell alone) |
|---|---|---|
| G1 | To-do step 1 is `Complete`: every `TD-NN` row is `Resolved` | No `TD-NN` row is `Open`, `Deferred`, or `Decided - pending application`. No `OI-NN` in chunk 13 is `Open`, `Deferred`, or `Decided - pending application` (closed means `Accepted - applied`, `Adjusted - applied`, or `Rejected`). A status outside the chunk 13 Status legend counts as `Open`: the gate treats the item as not closed, and the next acceptance loop presents it. No `[NEEDS CLARIFICATION: ...]` marker is left in chunks 00-12, `proposed` markers included: a proposal blocks the gate until the user confirms or replaces it. |
| G2 | To-do step 2 is `Complete`, and none of its findings is waiting on a decision or its application | A check run follows the last relevant content change, proved by ordered evidence (§ Step 2). Every `CF-NN` has a disposition: `Corrected`, `No change`, or an item now `Resolved`. A fact deferred to TD can let step 2 complete, but its open TD keeps step 1 incomplete and the gate shut. |
| G3 | To-do step 3 is `Complete` | The product manager, or a Product Owner stand-in the run's answer policy names (SKILL.md step 8, Stand-ins), confirmed that the grill-me session ran to its end (date recorded) and every decision from it is applied. A session with questions waiting for a later round, or one never reached, leaves step 3 `In progress`. |
| G4 | To-do step 4 is `Complete` | Every mockup row is `Approved`, review and play-through are confirmed and dated, by the product manager or by stand-ins the answer policy names (SKILL.md step 8, Stand-ins). Figma links are in each UC UI/UX section, or in the owning report/requirement section for a screen with no UC; every such frame cites its MK and source section. |
| G5 | To-do step 5 is `Complete` | The use-case diagrams are in chunk 05, every qualifying use case has its flowchart, every other use case has a skip reason, all Mermaid blocks parse, and the consistency check was rerun after the diagrams. |

For G5 evidence, name the missing Step 5 use-case diagrams or qualifying flowcharts precisely. A summary workflow already in chunk 05 is not the Step 5 use-case diagram, and its presence makes "no diagram exists" inaccurate.

**Light run.** A light run reads only G1 and G2, and reads G1 its own way. G3, G4, and G5 read `Skipped (light run)` (§ Light run).

**`Deferred` does not count as closed.** A deferred item keeps the gate shut until a decision is taken. `Resolved` means a decision is recorded and applied to the BRD. It does not mean the outside world has delivered. A pending dependency is resolved when the product manager decides how the BRD treats it (confirmed, replaced, or taken out of scope). While it stays pending, it is resolved when the product manager confirms both its owner and when it is needed. Its `Needed before` cell in chunk 02 records when it is needed: the build of a use case, `Build of UC-NN`, BAT sign-off, or go-live; the body never names a `TASK-NN`.

**Assumptions.** Resolve an assumption when its owner confirms it, replaces it, removes its dependent scope, or accepts it conditionally with the owner, condition and consequence recorded. If a flow or expected result is still undecidable, its TD stays open. A dependency marked Confirmed means its source, owner and treatment are agreed. It does not prove delivery. Build, BAT sign-off and go-live still require evidence that the dependency is in place at the stated milestone.

**When the gate is shut** (the normal state on a first run, and always while `14-todo.md` does not exist yet)

1. Do not write 15, 16, or 17. Do not write drafts, previews, outlines, or "provisional" versions of them either, **in a file or in the chat**. `Provisional (TD-NN)` is a status for a gap found while writing with the gate open, or for a fact already open before it in a light run; it is never a way to write early.
2. Set the state of each of them in the three places of Re-lock (below). A chunk that does not exist is `Locked`. An existing chunk keeps its state unless Re-lock makes it `Stale`, so a chunk whose own new item shut the gate stays `Provisional (TD-NN)`. Their rows in Downstream outputs (`14-todo.md`) name the failed conditions.
3. Tell the user exactly what is still open: the steps that are not `Complete` and the `TD-NN`, `OI-NN`, `CF-NN`, markers, or mockup rows behind each. Name the next action.
4. If the user asks to generate them anyway, explain the rule and repeat the list. Do not generate. The product manager's own confirmation, or a named stand-in's (SKILL.md step 8, Stand-ins), is valid evidence for steps 3 and 4 (record it with the date); it is not a way around steps 1, 2, or 5.

**When the gate is open**

1. Re-verify G1-G5 against the files, then write 15.
2. **Check the gate again before 16, and again before 17.** If writing a chunk exposed a gap (a missing prerequisite, an expected result the BRD does not state), record it as a `TD-NN` and label only the affected content `Provisional (TD-NN)`. In that case, finish the chunk in hand, and stop. The next chunk waits until the new items are `Resolved`.
3. Update `14-todo.md` last, and set the state of each chunk written in the three places of Re-lock (below).

**Re-lock.** If a change to chunks 00-13 changes the source meaning of 15-17, or a new `TD-NN`, `OI-NN`, `CF-NN`, or clarification marker appears after 15-17 were generated, mark each affected chunk that exists `Stale`. A chunk that does not exist stays `Locked`. A chunk's state (`Locked`, `Up to date`, `Provisional (TD-NN)`, or `Stale`) is kept in three places. The three places always show the same state (chunk 14 may add the date and basis after `Up to date`), written in the same run:

- its status line once the chunk exists (for 15 and 16 in COMBINED mode, the status line of their section);
- its row in Downstream outputs (chunk 14);
- its State cell in the master's Delivery Chunks table (CHUNKS mode; `lld-unifier` reads that cell first).

Setting the state is a status mark, not a write: a shut gate allows it, and nothing else in the chunk changes. The chunks are refreshed only when the gate is open again.

**`Provisional` or `Stale`?** `Provisional (TD-NN)`: the chunk names the gap inside itself, because the item was raised by writing that very chunk, or because the chunk depends on a fact that was already open before it was written (a person-only fact in a light run). `Stale`: anything that happened after the chunk was finished (a BRD edit that changes its source meaning, a new item from any other source). A chunk can be both; then it shows `Stale`.

**Where they are written**

| Mode | 15 and 16 | 14 and 17 |
|---|---|---|
| CHUNKS | Files in `./brd-[project-slug]/` | Files in `./brd-[project-slug]/` |
| COMBINED | Sections `# Implementation Plan` and `# UAT/BAT Test Cases` at the end of the combined file, after `# Open Items & Clarifications` | Files `./brd-[project-slug]/14-todo.md` and `./brd-[project-slug]/17-for-ppt.md` (create the folder if it does not exist). Their links to the BRD target `../BRD-[ProjectName]-v[X.X].md` plus the section name. |

In COMBINED mode, the two sections are added to the combined file only when the gate opens; until then the file ends with `# Open Items & Clarifications`.

**Opt-out.** Chunk 14 is generated on every full generation. Skip it only when the user explicitly says so ("BRD only", "skip the to-do"), and say in the handoff that it was skipped.

---

## Ground rules (all four chunks)

1. **Derived, never authoritative.** The BRD body (chunks 00-13) is the single home of requirements. Delivery chunks cite the body by identifier and file link (`UC-NN`, `NFR-NN`, `OI-NN`, chunk file + section). They never restate a flow, rule, or acceptance criterion in full and never introduce a requirement. When body and delivery chunk disagree, the body wins and the delivery chunk is refreshed.
2. **Never fill a gap.** If drafting a delivery chunk exposes a missing requirement, decision, acceptance criterion, or expected result, it becomes a `TD-NN` row in chunk 14 (plus an `OI-NN` entry in chunk 13 when it is a business ambiguity). It never becomes invented content.
3. **Four labels, always distinguishable.**

   | Label | Meaning | How it is written |
   |---|---|---|
   | Confirmed requirement | Stated in the BRD body and not touched by an unresolved item | Plain text with its source reference |
   | Assumption | From chunk 02, or made while deriving | Prefixed `Assumption:` with its source or reason |
   | Recommendation | The skill's suggestion, not a decision | Prefixed `Recommendation:` |
   | Unresolved question | Open `OI-NN`, inline `[NEEDS CLARIFICATION: ...]`, open `CF-NN` | Referenced by its `TD-NN` row |

4. **Status line on 15, 16, 17.** Each opens with one status:
   - `Up to date`: written with the gate open and nothing pending.
   - `Provisional (TD-NN)`: a gap found while writing it, or a fact already open before it (a light run). Only the affected task, test case, slide, or video carries the label and the TD reference.
   - `Stale`: a change listed in § Refresh triggers, such as a BRD content change or a new or deferred open item, came after it was written. It is locked until the gate is open again.

   Setting `Stale` is a status mark, not a write, so a shut gate allows it (§ The delivery gate, Re-lock).
5. **Generation is not completion.** Writing chunk 14 completes none of its steps. A checklist step is `Complete` only when its Evidence cell names what was checked, when, and by whom. The gate reads evidence, not status words.
6. **Stable identifiers.** This is the one list; SKILL.md points here.

   | ID | Names | Lives in |
   |---|---|---|
   | `TD-NN` | To-do register row | 14 |
   | `CF-NN` | Consistency finding | 14 |
   | `MK-NN` | Screen or flow, one per mockup coverage row: the BRD's screen reference. A screen ID sits next to it only where the source material defined one; the BRD never defines its own screen IDs | 14 |
   | `TASK-NN` | Implementation task | 15 |
   | `DP-NN` | Dependency problem | 15 |
   | `TC-[AREA]-NN` | Test case; `[AREA]` is a 3-letter code such as `ACC` | 16 |
   | `SL-NN` | Slide | 17 |
   | `V-NN`, `V-NN-Cn` | Video, clip | 17 |

   None is ever renumbered on a refresh. New entries take the next free number. A retired entry stays, with `(Retired)` after its name or title and the reason; retired test cases do not count in the total.
7. **Language.** Business language stays the rule: no product technology names, protocols, or frameworks. Delivery-tool names appear only where a chunk hands work to that tool: grill-me, Figma, Miro (chunk 14); deck-generating agent / PPTX and Higgsfield (chunk 17).
8. **Links.** Relative file links plus the identifier in the link text, e.g. `[06a / UC-04](./06a-use-cases-branch-manager.md)`.
9. **Plain language.** `writing-style.md` applies to all four chunks: short sentences, common words, active voice, the exact number instead of a vague word. Task titles, test-case names, slide key messages, and voiceover lines are where plain wording matters most.

### Citing the source precisely

| Reference | Points at |
|---|---|
| `UC-04 step 5` | Main Flow step 5 |
| `UC-04 A1`, `UC-04 E2` | Alternate flow A1, exception flow E2 |
| `UC-04 BR-2` | 2nd bullet of Business Rules & Constraints |
| `UC-04 AC-3` | 3rd bullet of Acceptance Criteria |
| `NFR-03` | NFR row in chunk 10 |
| `08 / [Partner]`, `09 / [Report]`, `11 / [Standard]` | Integration row, report row, UI/UX standard |
| `02 / Assumption 4`, `02 / Dependency "[name]"` | Numbered assumption, dependency row |

`BR-n` and `AC-n` are positional (bullet order at the stated BRD version). Count every top-level bullet of the list, in order, including a bullet that only holds a clarification marker or a source reference; sub-bullets are not counted. Write them with a short label (`UC-04 AC-3: customer is notified`), so a shifted bullet is easy to spot. Chunk 16's `Related UC` cell keeps its fixed form, `UC-04 (E1, AC-3)`, or names the owning section for a capability with no UC, `09 / Daily report` (§ Chunk 16, Format). When a use case gains a rule or a criterion, add it at the end of its list. The consistency check re-verifies these references after any use-case edit.

---

## Chunk 14 - `14-todo.md`

A prioritised, living checklist. Five steps, in this fixed order. Every step carries **Status**, **Required inputs**, **Expected output**, **Completion criteria**, and **Evidence**.

**Step status values:** `Not started` / `In progress` / `Blocked` (say by what) / `Pending gate` (only new or unstarted step 4 and 5 rows, while G1-G3 do not hold; a changed row reopens `In progress`, and an unchanged completed row keeps its evidence) / `Complete` (Evidence mandatory). In the step 5 tables, a use case planned as a skip is `Skipped` from the start. Every other row in those tables is:

- `Pending gate` while it is unstarted and G1-G3 do not hold;
- `Not started` while the gate is open and the diagram is not drawn yet;
- then `Drafted`, `Provisional (TD-NN)`, or `Final`.

A light run adds two values: `Skipped (light run)` for steps 3 and 5, and `Built (light run), not approved` for step 4 (§ Light run).

**Owner and priority cells are never guessed.** The Owner of a to-do row is the person the user named, otherwise the BRD author from chunk 00, written as `Proposed: [name]`. While chunk 00 names no author (its Author line is still a clarification marker), write `Proposed: BRD author (not named yet, TD-NN)`, where `TD-NN` is the row that asks who the author is. That row's own Owner is `Proposed: product manager`, the reader of this checklist. `Proposed:` marks an owner nobody has named yet; it is not a recommended answer to the row's question. Mockup priority follows the use case's place on the main journey: `P1` when it sits on the Summarized Workflow of chunk 05, otherwise `P2`.
Apply this fallback to every live TD row, including owner-only facts. An unnamed Product Owner role is not a named assignment: use the Proposed BRD-author fallback above, while the question itself still asks the actual responsible owner. The assignment proposal supplies no answer or owner attestation.

**Who may set `Complete`**

| Step | The skill may set `Complete` when | Otherwise |
|---|---|---|
| 1 | Every `TD-NN` row is `Resolved`, each with its pointer (Resolution Log row or Changes Log entry). A `Deferred` row keeps the step open. | Stays `In progress` |
| 2 | A check run is recorded and every `CF-NN` has a disposition. A finding deferred for clarification stays visible as a `TD-NN`, so it keeps step 1 open. Step 2 can be `Complete` while G2 is still unmet: G2 also needs every finding's decision taken and applied. | Stays `In progress` |
| 3 | The product manager, or a Product Owner stand-in (SKILL.md step 8, Stand-ins), confirms the grill-me session ran to its end (no question waits for a later round) and hands back the decision list, whatever its count, and the decisions are applied | The skill cannot observe a session it did not run; never infer it. A session with questions waiting for a later round, or never reached, leaves the step `In progress` |
| 4 | The product manager, or a Product Owner stand-in, confirms review and a dated prototype play-through (a Mockup stand-in may produce the mockups and run it: SKILL.md step 8, Stand-ins); links are recorded in UC UI/UX or the owning no-UC report/requirement section | Never inferred from a link alone |
| 5 | The skill executed it and the completion criteria below hold | - |

### Step 1 - Resolve open items and clarifications

Consolidate into one **Open items register** (`TD-NN` rows). One row per **distinct question**. When the same question sits in several places (the same clarification marker asking the same thing in ten use cases), it is one row whose Source lists every location. The proposals of one use case (or one chunk section) may share a row that names each proposal. Its priority is the highest among them, and it is `Resolved` when every proposal in it is confirmed or replaced. The row links to the source and states the decision needed. It does not copy the item's options or recommended answer (those live in chunk 13). A pending dependency or an unconfirmed assumption that also carries a clarification marker gets one row only when the marker asks its own question. For a dependency, that question is how the BRD treats it, who owns it, or when it is needed (§ The delivery gate). For an assumption, it is whether it holds. That row is an `Assumption to validate` row. Otherwise the marker's question is an `Open question` row, and the dependency or assumption keeps its own `Assumption to validate` row. This register is the only table in `14-todo.md` keyed by TD IDs. No side table keyed by them (for example a round map of grill answers) is written into the file. Such an answer ledger lives in the grill session record (`decision-log.md` § Grill session record; § Step 3).

Collect every live remainder in a decision/marker record as one TD per distinct question in it, with its owner and source pointer, including partial acceptance-loop answers. A business choice also gets a full OI; a missing fact stays TD-only. Keep the settled-part history in the companion. Optional reviewer advice becomes a blocking question only when the current BRD cannot be finalised without the choice.
An inspection confirming that an earlier answer is still applied is evidence/history, not a new resolved TD. Preserve existing historical TD IDs; create a new row only for a current unanswered question, unconfirmed proposal, or pending application.

| Kind | Source |
|---|---|
| Open question | `OI-NN` with Status `Open` (chunk 13); every inline `[NEEDS CLARIFICATION: ...]` marker (cite chunk + section or UC ID), `proposed` markers included: a proposal (`[NEEDS CLARIFICATION: proposed ...; confirm or replace]`) is collected like any other marker, and the decision needed is to confirm or replace it |
| Assumption to validate | Chunk 02 assumptions the source did not state as confirmed fact and whose falsity would change a use-case flow, acceptance criterion, or NFR measure. Also Dependencies whose Status is anything other than confirmed (pending, to be verified, confirmed for one party only). § The delivery gate says when such a row is `Resolved`. Constraints are not assumptions: leave them out. |
| Pending decision | Deferred OIs, consistency findings awaiting a choice, Reviewer Notes whose choice is required to finalise the current BRD, and a correction decided but waiting for application (Status `Decided - pending application`, below). Optional editorial advice/future suggestions stay notes. |

**Priority** is derived from what the item blocks, never from guessed business value:

- **P1** - a Main Flow step or an acceptance criterion cannot be built or tested as written, or the source says the point must be settled before build starts (or, once chunk 15 exists, a task is blocked). A dependency needed before the build of a use case (its `Needed before` cell in chunk 02) is P1.
- **P2** - affects alternate/exception flows, an NFR measure, an integration, or a report. A dependency needed before BAT sign-off or go-live is P2.
- **P3** - wording, presentation, or a design choice that changes no flow (a key colour, a missing wireframe).

Touching an acceptance criterion is not enough for P1: the criterion must be impossible to build or test without the answer.

Sort P1 first. TD status: `Open` / `Decided - pending application` (below; **keeps the delivery gate shut**) / `Resolved` (with pointer) / `Deferred` (with rationale; stays visible **and keeps the delivery gate shut**). Every priority blocks the gate, P3 included. The `Blocks` column names use cases, NFRs, and chunk sections; add `TASK-NN`, `TC-...`, slides, and `V-NN` only once 15-17 exist.
Name the actual blocked UC, NFR, or section heading and give its owning document/section in the same row's Source. An existing heading such as `Earning calculation` with that Source is concrete; bare `Global` is not. A cross-cutting row lists the affected sections instead of inventing downstream IDs.

**Decided - pending application.** A decision on a third-run discovery (§ Step 2) waits in this register for the next request. Its `TD-NN` row (raise one if none exists) takes Status `Decided - pending application`, with the decision, who decided, and the date in its Decision or clarification needed cell. Any `OI-NN` it answers takes the same status in chunk 13. The row keeps the delivery gate shut. The next request that changes this BRD (any update, not a pure merge or re-chunk) applies the decision first and rechecks it. Then it sets the TD to `Resolved` and the OI to `Accepted - applied` or `Adjusted - applied`, and writes the `decision-log.md` record at that point. A mechanical correction with no owner decision behind it needs no `decision-log.md` record: its CF disposition in this checklist is the record.

### Step 2 - Consistency check across all BRD chunks

Run the check during generation. A new checklist starts at Run 1. An existing checklist appends the next free run number. One request through its handoff is a session, with at most three runs regardless of their stored numbers. Its first run checks chunks 00-13 in full. Later runs check accepted corrections, changed chunks and their dependents, and necessary gaps those changes expose. Name that scope. Do not start another unrelated adversarial hunt. Separate stated-behaviour gaps from optional scope candidates. Stop when nothing new is raised or after the third run. A light run stops sooner: after its first full run, it runs only the reruns gate condition G2 needs (SKILL.md § Light run). Newly found third-run corrections are not applied in this request, except in a light run (§ Light run, The to-do in a light run): keep CF/TD items unresolved, record any owner decision offered on them as `Decided - pending application` (§ Step 1), and apply/recheck in the next request. Gate conditions that depend on them remain unmet. One exception: a mechanical correction that changes only chunk 14 or a companion record (`decision-log.md`, `[project-slug]-brd-master.md`) is applied at once and recorded as `Corrected`; rerun § Verification before presenting on chunk 14 instead of a new run. Prefer a cleared-context subagent (same independence reasoning as SKILL.md step 7). Run inline only if the Agent tool is unavailable. Pass the subagent a short brief: the run's scope (chunks 00-13 in full, or the named scoped set), the check table C1-C10 below, and a pointer to the existing `CF-NN` rows in chunk 14 and the open items in chunk 13 (point at them; never copy them into the brief). The subagent is read-only and returns new findings as `CF-NN` rows in the Consistency findings schema of chunk 14. The main context applies corrections, within the third-run boundary above, and records the dispositions.

The generation check leaves step 2 `In progress`. Step 2 is `Complete` only when its latest full/scoped run follows the final relevant content change and every finding has a disposition. A disposition that waits on a decision or its application still counts here; it keeps G2 unmet (§ The delivery gate). Record the request, run order, checked content revision/hash or explicit change-then-check sequence, date and checker. Dates alone do not prove same-day order. A pause does not start another request.

| Check | What to look for |
|---|---|
| C1 Conflicting requirements | Same subject, different rule, number, or actor across chunks (use-case rule vs NFR measure vs chunk 03 definition) |
| C2 Terminology | A term or persona named or used differently from the Glossary (02), chunk 03, or chunk 04 |
| C3 Scope | A use case outside In Scope; an In Scope item with no use case or requirement, whatever its phase; an Out of Scope item a use case implements; a scope item whose phase label is not the earliest Phase of its use cases |
| C4 Duplicated requirements | The same fact stated in two homes. The Phase, Priority, and Complexity a detailed use case shows are inherited from chunk 05 and are not a duplicate (a mismatch is a C8 finding). |
| C5 Missing requirements | An objective (01) with no use case; a persona with no use case; an integration (08) or report (09) nothing uses; a precondition nothing delivers; an active use case with no Phase, Priority, or Complexity |
| C6 Broken references | Links, identifiers, figure/table indices, PREV/NEXT footers, master index rows. A link or footer that points at a chunk shown as `Locked` (15-17) or `Pending (part N)` is expected, not a finding. |
| C7 Use case vs acceptance criteria | A criterion that contradicts the flows or rules; an A/E flow with no criterion; a criterion testing behaviour the flows do not describe |
| C8 Derived views | Use Case Summary (05) vs use-case headings and actors; the Phase, Priority, and Complexity in each detailed use case vs its Use Case Summary row, `(proposed)` tags included; the UC Stats (05) vs a recount of the Use Case Summary (every table total, and each phase grid's total against By Phase); matrix (07) vs actor fields (SKILL.md step 6a) |
| C9 Diagrams vs narrative | Only after step 5: every diagram element traces to the narrative, and every documented branch appears |
| C10 Delivery chunks vs body | Chunk 14 at every write (the § Verification before presenting list); 15-17 once they exist: coverage, references, provisional labels |

Record every finding as a `CF-NN` row: check, affected chunks and identifiers, finding, impact, recommended correction or decision needed, disposition, rechecked. When one check finds the same problem many times (for example, forty alternate flows with no acceptance criterion), record **one** row that lists every affected identifier. When the check finds something an existing `OI-NN` already covers, point the finding at that item; do not raise a duplicate, and do not correct the text while the item is open.

**Dispositions**

- `Corrected ([where], [date])` - only for **confirmed corrections**: the user confirmed it (directly, or through an applied decision that the correction only carries to text that still contradicts it or leaves it out; name the decision's ID), or it is mechanical with an unambiguous source of truth already fixed by this skill. The mechanical cases are:
  - a broken link or filename;
  - a cross-reference whose title identifies the intended target;
  - a matrix cell contradicting the use-case actor fields, where the use case wins (if the actor field itself looks wrong, raise an open item instead);
  - a Use Case Summary title differing from the use-case heading, where the heading wins;
  - a spelling or casing variant of a Glossary term, where the Glossary wins;
  - a wrong count, figure number, table number, or index row, where the counted content wins;
  - a rule restated outside its home with the same meaning, where the home wins and the copy becomes a link to it;
  - a statement that settles what an open item or clarification marker still asks, with no decision record behind it, where the open question wins and the statement points to it without choosing.

  Apply the correction to every affected chunk, and list it in this update's Changes Log row and in the handoff.
- `Open item raised: OI-NN / TD-NN` - a business ambiguity: there are options and someone must **choose**. Write the `OI-NN` in chunk 13 using its full schema (Options, Recommended Answer, Why) and add the `TD-NN` row. Never resolve a business ambiguity silently.
- `Deferred for clarification: TD-NN` - a missing **fact**: nobody has to choose, someone has to tell (a number that already exists, such as a volume or a contract term; a name; a date). A `TD-NN` row only, no `OI-NN`. A target the business sets (an NFR measure, a time limit) is a choice: raise an open item. The test: when the documents' evidence can build the options, each with its tradeoff, the question is a choice; a value that no offered option sets, or one that a named source not attached to the run would settle, is a fact. For example, a daily reminder once a refund request passes its 2-day approval target, recommended over a weekly digest, is a choice; whether goods must be returned before a refund, when the store's returns policy decides it and that policy is not attached, is a fact. A Recommended Answer that adds behaviour no source states but offers options with tradeoffs is also a choice the policy may take. The handoff lists it under the policy choices without a source (SKILL.md step 9): for example, how branches start using the portal, recommended as a pilot at two branches over all branches at once. The `TD-NN` row stays visible as an open item and keeps the delivery gate shut until it is `Resolved`.
- `No change ([who], [why])` - accepted as is. The user sets it. The skill sets it alone only when, on a second look, the finding is not an inconsistency (`No change (skill, [why])`).
- `Decided - pending application: TD-NN` - a correction to chunks 00-13 that the request's third run finds, or that is found after it (§ Step 2): mechanical, or confirmed by the user, but not applied in this request. Its `TD-NN` row (§ Step 1) holds the correction and who decided it. The next request applies it, rechecks it, and changes this disposition to `Corrected ([where], [date])`.

After corrections, **recheck** with a scoped run within this request's three runs and add the run record. Decisions collected on third-run discoveries stay `Decided - pending application` in their TD rows (§ Step 1) until the next request. Unresolved findings go into the step 3 handoff.

### Step 3 - Finalise requirements with the grill-me skill

In a light run this step reads `Skipped (light run)` (§ Light run).

- List what goes into the session: open `TD-NN` rows (P1 first), unresolved `CF-NN` findings, and requirements worth stress-testing even though nothing is flagged (use cases carrying a Business Objective, acceptance criteria with numbers, NFR measures). Under an answer policy, the brand or key color row stays in the list, marked "(not asked during a run)": no stand-in answers it (SKILL.md step 8, item 2, and Answer policy, rule 3), and it waits for a session with the product manager.
- Provide the ready-to-use handoff prompt from the skeleton with real chunk references filled in.
- **Recommend** `/grill-me`. It is a user-invoked skill: never claim it was executed, never set this step beyond `Not started` without the product manager's confirmation or, under an answer policy that names one, a Product Owner stand-in's (SKILL.md step 8, Stand-ins).
- When decisions come back, apply confirmed decisions to the affected chunks through the step 8 mechanics: OI status, Resolution Log, `decision-log.md` record (§ Marker register for a marker, § Clarification register otherwise), and Changes Log. A new or changed decision that matches no `OI-NN` gets its own `TD-NN` row, while a confirmation of an unchanged rule is evidence only, with no `TD-NN` (§ Special cases). Then rerun step 2, and revisit steps 1-2 if new questions or inconsistencies appear. A question the session leaves open gets a `TD-NN` row, and also an `OI-NN` when it needs a business choice (§ Special cases, Open items raised after the acceptance loop). The session's own answer ledger (one record per answered question, keyed by the TD row it settles) lives in the grill session record (`decision-log.md` § Grill session record), never in `14-todo.md`. For grill and TD-keyed content, chunk 14 holds only the register rows of § Step 1 and the step 3 evidence.

### Step 4 - Generate mockups in Figma

In a light run, one offline HTML prototype replaces the Figma mockups (§ Light run).

- **The standard is the global UI/UX constitution.** Mockups are generated in Figma or, if the user names another tool, in that tool. Either way, before any mockup is generated, read the project's `ui-ux-global-constitution.md` (SKILL.md principle 16; the project's AGENTS.md may point to it; never work from memory). In it, read the sections on color and typography tokens, responsive design, mockups and prototypes, and Figma prototypes. Cite them by name, never by number. Its Figma rules apply in full to a Figma deliverable. For another tool, the responsive and the mockups and prototypes sections apply and the Figma prototype rules are applied in their nearest equivalent (playable flow, frames per breakpoint, states as variants, tokens, labeled simulated data, dated play-through). This step never restates those rules; it points to them, so a change to the constitution changes the step. **No constitution in the project:** do not ask for one and do not block the step. The coverage rules below still apply in full (playable flow, breakpoints, states as variants, labelled simulated data, dated play-through); colors and type come from chunk 11, and step 4 records "No UI/UX constitution found; chunk 11 used".
- Source scope and confirmed project UI rules govern. Treat unstated table behaviour and breakpoints as proposals; resolve a constitution/source conflict with the owner before generating the affected frames.
- **Write a mockup brief into step 4 of `14-todo.md`.** A ready-to-use prompt, recommended and never claimed as executed, built from the constitution's reusable generation brief: it names the BRD, the coverage table, the constitution and the sections above, and the tool. It tells the generating tool or agent to read the constitution first.
- One coverage row per screen or flow, each with its own `MK-NN` (the BRD's screen reference): the use cases it serves, the requirements and decisions it must honour, the states to cover, priority, status, breakpoints delivered, playable, links and sent URLs (each link in its frames and each URL sent in an email or notification, with its exact path or query form), play-through, Figma link. When the source material defined a screen ID, name it in the Screen / flow cell next to the `MK-NN`; never invent one.
- **Expected coverage:**
  - every use case with an actor-facing interaction has at least one screen;
  - every Main Flow step the actor can observe is visible on a screen;
  - every A/E flow with a user-visible state has that state;
  - role differences follow the matrix (07);
  - global standards follow chunk 11 (loading, empty, and error states included).
- **Prototype coverage (the constitution's Figma prototypes section):**
  - one named start frame;
  - every Main Flow playable from it to its end with no dead ends;
  - P1 rows have every actor-facing control wired (navigation, overlays, drawers, dialogs, tabs, filters, form validation and error paths, destructive-action confirmation);
  - P2 rows are connected to their neighbouring frames;
  - states are variants, not duplicate static frames.
- **Responsive coverage:** deliver the breakpoints stated by the source and confirmed project rules in chunk 11. Unstated breakpoints are proposals requiring owner confirmation; never add a tablet minimum or contradict source scope silently. P1/P2 governs interactivity, not an automatic breakpoint list.
- **Review criteria:**
  - each frame names its UC, or its MK and owning report/requirement section when no UC exists;
  - flows are walkable end to end and playable in play mode with no dead ends;
  - states and matrix visibility match the source;
  - chunk 11 standards and confirmed breakpoints hold;
  - variables and text styles map to the constitution's tokens (or, with no constitution, to the chunk 11 colors) with no raw hex in components;
  - simulated data is labelled;
  - the share link has view permission and opens on the start frame.

  A mockup showing unstated behaviour raises a TD, never a silently added requirement.
- **Gate.** Begin only after steps 1-3 are `Complete` with evidence (G1-G3), the same gate as step 5. Step 5 is not a precondition: steps 4 and 5 run in parallel. If asked for mockups while G1-G3 are unmet, list what is missing and stop.
- A started row that an unresolved item touches is marked `Blocked by TD-NN`. An unstarted row stays `Pending gate` while G1-G3 do not hold; its Requirements and decisions to honour cell names the item (`TD-02 once resolved`).

### Step 5 - Use-case diagrams and flowcharts

Tracked here, **drawn in chunks 05 and `06*`**. See § The gated diagram step below. At first generation, fill both tracking tables (diagram plan for chunk 05; one row per use case with step count, decision points, and `Required` / `Skip - linear` / `Skip - fewer than 3 steps`). Set planned skips to `Skipped` and every other row to `Pending gate`.

Miro is an optional later step for collaboration or presentation, and only on explicit request (`mermaid-diagrams.md` § Miro on demand).

In a light run this step reads `Skipped (light run)` (§ Light run).

---

## Chunk 15 - `15-implementation.md`

**Written only when the delivery gate is open** (§ The delivery gate). By then the requirements are final, the mockups are approved, and the flowcharts exist: use them. In a light run the prototype is not approved and no flowcharts exist (§ Light run).

One actionable plan consolidating every `06*` use case and every stated section capability with no use case, written so another agent knows what to do, in what order, and how completion is assessed. The plan orders the WHAT; the HOW belongs to the SDD and LLD (link them when they exist).

**Deriving tasks**

- Default: one `Use-case delivery` task per use case. Consolidate use cases that cannot be delivered or released independently; split a use case only when one flow is large enough to stand alone. Every `06*` use case must appear in the **Use-case coverage** table with at least one task.
- `Foundation` and `Cross-cutting` tasks need evidence. The evidence is one of these:
  - a precondition or domain concept (03) shared by two or more use cases;
  - an integration (08) or report (09) used by two or more;
  - access control from the matrix (07);
  - a global UI/UX standard (11);
  - a cross-cutting NFR (10).

  Cite the evidence. No tasks the BRD does not imply (no environment, tooling, or technology setup; that is SDD/LLD territory).
- `Requirement delivery` tasks cover a stated report, integration or other section capability without a UC, even when used by one persona. Cite its source section and actor. Do not mint a UC to satisfy task coverage. These tasks have the same dependency, deliverable, completion and acceptance fields as UC tasks.
- Duplicate work across use cases is consolidated into one task that names every use case it serves. Use cases of different phases are consolidated only when they cannot be delivered apart; the task then takes the earliest phase, and its Scope says that the later use case ships early.
- **Every task has a Phase**, inherited, never chosen:
  - a `Use-case delivery` task takes the Phase of its use case in chunk 05 (the earliest, when it serves several);
  - a `Requirement delivery` task takes the phase label of its scope item in chunk 04;
  - a `Foundation` or `Cross-cutting` task takes the earliest phase among the tasks that need it.
- A shared rule is checked where it shows. When a `Foundation` or `Cross-cutting` task sets up a rule that other tasks show on their own screens (access by role, a UI standard), each of those tasks carries the rule in its completion criteria for its own screens (`07 matrix: roles marked - are refused`). The shared task's own criteria cover what it delivers by itself. If it has nothing of its own to see, they cover the earliest screens that show it. Chunk 16 relates its test cases the same way (§ Chunk 16, Readiness and acceptance).

**Dependencies and order**

- A dependency needs evidence too: a Precondition that another use case or task delivers, something one use case creates and another manages, an include/extend relationship, a shared foundation task. Cite it.
- A precondition that describes a state reached **by using the product** ("the eSIM is suspended", "the supplier is onboarded") is a dependency on the use case that produces that state. It is not a missing prerequisite. A missing prerequisite is a state that nothing in the BRD can produce.
- Before declaring a circular dependency, try a split along the dependency: if UC-A needs only steps 1-4 of UC-B, make those steps their own task. Declare a cycle only when no split breaks it.
- Order tasks by **phase first, then dependencies**, both ascending. **Document order is execution order**: phases in ascending order, and inside each phase no task appears before a task it depends on. Group each phase's tasks into **waves**; tasks in the same wave have no dependency path between them and can run in parallel. Start with tasks that have no unmet dependencies. A wave holds one phase's tasks only. Wave numbers run on across phases: the first wave of Phase 2 follows the last wave of Phase 1. The plan has one `## Phase N tasks` block per phase, and the Use-case coverage and Execution sequence tables carry a Phase column, in the same order.
- A task that depends on a task of a **later** phase is a **phase order conflict** (`DP-NN`): an earlier phase cannot ship without something a later phase delivers. A `Foundation` or `Cross-cutting` task never causes one, because it takes the earliest phase that needs it.
- On refresh, new tasks take the next `TASK-NN` but are placed where the order requires. IDs are labels, not positions.

**Two milestones per task: `Ready for test`, then `Accepted`**

Implemented and complete are different states. Each task carries a **Delivery status**: `Not started` when the plan is written, then `In progress`, `Ready for test`, and `Accepted`.

| Status | Means | Set when |
|---|---|---|
| `Ready for test` | Implemented: the task can be tested | The delivery team confirms that every expected deliverable is built and ready for testing. Record the date and who confirmed it. The skill never infers it. |
| `Accepted` | Complete: the business accepts the task | Every required case of the task passes: each case in chunk 16 that names the task in `Related Task` (§ Chunk 16, Readiness and acceptance). Record the date. |

- A task is complete only when it is `Accepted`. `Ready for test` is not complete.
- A dependency is met while the task it names is `Ready for test` or `Accepted`. A refresh that sets that task back to `In progress` makes the dependency unmet again (§ Refresh triggers, Delivery progress on a refresh). A task can start once all its dependencies are met; their acceptance is not a start condition. A team may choose to wait for acceptance, except when one of the dependency's required cases lists the waiting task in its `Needs`: that wait would never end. Waves order the building. Acceptance follows each task's own required cases.
- Recording a Delivery status is tracking, not a refresh: it needs no gate check and changes no version (§ Refresh triggers).

**Dependency problems are flagged, never sequenced** (`DP-NN` rows)

| Type | Meaning | Handling |
|---|---|---|
| Circular dependency | Tasks that require each other | List the cycle with its evidence; keep those tasks out of the waves; add a `Recommendation:` for breaking the cycle and a `TD-NN` for the decision |
| Missing prerequisite | A precondition nothing in the BRD delivers | `DP-NN` + `TD-NN`; dependent tasks marked `Blocked` |
| Phase order conflict | A task depends on a task of a later phase | `DP-NN` + `TD-NN`; the earlier-phase task is marked `Blocked (DP-NN, TD-NN)`; add a `Recommendation:` (move the needed use case to the earlier phase, or split the part that is needed into an earlier-phase task). The product manager decides; the Phase changes in chunk 05 first (SKILL.md § Use-case attributes). |
| Blocker | A gap found while deriving the plan that blocks a task's Main Flow | New `TD-NN`; task marked `Blocked` or `Provisional (TD-NN)` |

Every dependency problem raises a `TD-NN`, so it shuts the gate again: finish chunk 15, do not start 16, and report what must be decided. The Dependency problems table has a `Status` column (`Open` / `Resolved`).

**`Blocked` or `Provisional`?** `Blocked`: the task's Main Flow cannot be delivered without the answer; it must not be started. `Provisional (TD-NN)`: the task can start; only the part named by the TD is unsettled. A task that depends, directly or through other tasks, on a `Blocked` or not-sequenced task is `Blocked (waits for TASK-NN)` and leaves the waves too. Not-sequenced task blocks are written after the last phase block, under a `## Not sequenced` heading, with `Wave` set to `Not sequenced`. Each keeps its Phase.

**Every task carries:**

- Task ID and title;
- objective and scope (in / out);
- type;
- phase (inherited, as above);
- wave;
- source use-case and requirement references;
- dependencies by task ID or `None`;
- tasks it can run in parallel with;
- status basis (`Confirmed`, `Provisional (TD-NN)`, or `Blocked (...)`);
- delivery status (`Not started` when first written);
- expected deliverables;
- completion criteria grounded in the source (each cites `UC-NN AC-n`, a rule, an NFR, or a standard, with a short label instead of the restated text);
- assumptions, open questions, and blockers.

A chunk 02 dependency whose `Needed before` names a use case is listed under the blockers of the task that delivers that use case (`02 / Dependency "[name]"`) until it is in place.

Use the latest narratives and diagrams. When chunks 05 or `06*` change, refresh the affected tasks (see § Refresh triggers).

---

## Chunk 16 - `16-uat-bat-test-cases.md`

**Written only when the delivery gate is open**, and only after chunk 15 was written without raising a new open item. In a light run, § Light run says how the cases are derived without flowcharts.

**Reference.** The structure, terminology, level of detail, and formatting come from the owner's reference file, encoded in the skeleton `chunks/16-uat-bat-test-cases.md`. Follow the skeleton exactly. If the project holds a newer reference the user points to, read it first.

**UAT and BAT, exactly as the reference uses them. Do not infer any other meaning.**

- The file is **one** business-level acceptance suite titled "UAT/BAT Test Cases". There are no separate UAT and BAT sections.
- `(BAT observation)` is used the way the reference uses it, and for nothing else: at the end of the **TC Example** of an NFR acceptance case that is judged over the UAT/BAT period rather than by one scripted check. The reference has three: an availability log kept across the period, tracking a repair from failure to recovery, and an agreed restore drill.
- The closing line is `Exit criteria (BAT sign-off)`: the business sign-off gate.
- Technical test cases (API contracts, data schemas, performance harnesses) are owned by the SDD test plan, not this file.

**Format**

- Header comment, Owner / Prepared / Baseline / Design reference line, "How to use this document", "Test environment and data prerequisites" (`P1`, `P2`, ...), one `## Phase N` block per phase holding its numbered feature-area sections, Traceability Matrix, Task acceptance, Provisional and blocked scenarios, Coverage gaps, Execution summary, Exit criteria.
- **Order: phase first, then dependencies**, following chunk 15. A case belongs to the phase of its Related Task (the latest phase, when it names more than one task). One `## Phase N` block per phase, in ascending order, holds that phase's sections.
- Section heading, inside its phase block: `### N. [Feature area] ([UC-NN, MK-NN or screen IDs, NFR-NN])`. Section numbers run on across phases. `MK-NN` is the screen or flow row of the chunk 14 mockup coverage table; a screen ID appears only where the source material defined one. A feature area is a group of cases that share a screen or a goal. It may cover several use cases, or none (the reference has a dashboard section). A feature area with cases in two phases gets a section in each phase block, and its TC IDs keep running on. Inside a phase block, order the sections by the earliest wave of their cases' Related Tasks. Sections of the same wave follow the way a tester walks the product: access first, then the main journey of chunk 05, then administration. The phase's cross-cutting UI/UX standards section, then its NFR acceptance section, close the block when the phase has such cases. Inside a section, cases follow the wave of their Related Task.
- Table columns, in this order: `TC ID | TC Name | TC Description | TC Example | Success Criteria | Related UC | Related Task | Needs | Testing Result | Testing Comment`. `Related Task` and `Needs` are the two added columns: they tie each case to chunk 15 and say when it can run (§ Readiness and acceptance). `Testing Result` and `Testing Comment` stay empty at generation.
- `Related UC` names the UC and the proved flow/rule/criterion (`UC-04 (E1, AC-3)`), an NFR, or a linked owning requirement section for a no-UC capability (`09 / Daily report`). Several source references are allowed; do not invent a UC for a report.
- `TC ID` = `TC-[AREA]-NN`. Normally one 3-letter code per section; a section may hold a second code for a distinct sub-area, as the reference does (`NFR` and `LOG`). `TC Description` starts with "Verify". `TC Example` is a concrete action with realistic data. The prerequisites it needs go in `Needs`, not in the example. `Success Criteria` states the observable outcome in business terms.
- Phases are shown by the phase blocks, never by a TC Name tag. Another scope split (a deliverable inside a phase, for example) uses a tag at the end of the TC Name (the reference uses `(D2)`). Define every tag in the header SCOPE NOTE **and** in the visible `Scope note` line, because the header comment is stripped on merge.

**Exit criteria.** The critical-path sections are those whose use cases carry a Business Objective or sit on the Summarized Workflow of chunk 05. Write the list as a `Recommendation:` for the product manager to confirm; do not present it as decided. The Exit criteria also name each dependency of chunk 02 whose `Needed before` is BAT sign-off (sign-off needs it in place) or go-live (named with its owner: it must be in place before go-live, not before sign-off).

**Level of detail.** Match the reference: about 3 to 12 cases per use case, one line per cell, concrete data in the example, one observable outcome per case.

**Readiness and acceptance.** Readiness is per case. A section groups cases for the tester. It is never a unit of readiness, and no case waits for the rest of its section.

- **`Related Task`** is the task the case counts toward. Name the task that delivers the screen or step the case exercises. A shared rule checked on a later task's screen counts toward that later task: "Customer cannot open the approval queue" is a case of the approval task, not of the access task.
- **`Needs`** lists what must be ready before the case can run: its Related Task, any other task whose screen, data, or result it uses, and the prerequisites it uses other than those marked `(all cases)`. Tasks come first, then prerequisites: `TASK-05, TASK-02; P4`. Leave out the tasks the Related Task depends on in chunk 15, directly or through other tasks: a task starts only after they reach `Ready for test`.
- Case-specific data prerequisites belong in `Needs` and the P list, not task-start conditions unless the task actually needs them to build. Confirmed business treatment is not evidence that test data or an outside dependency is physically in place.
- A case can run as soon as every task in its `Needs` has reached `Ready for test` (chunk 15) and every prerequisite there is in place. Prerequisites marked `(all cases)` are in place before the first case runs.
- **Later waves stay out.** Every task in `Needs` comes from the Related Task's wave or an earlier one (when `Related Task` names more than one task, the latest of their waves), so a task's acceptance never waits for a later wave. The one exception is a task with nothing of its own to see (a UI standard, a foundation that shows only on other tasks' screens). It is checked on the earliest screens that show it, in a case that names both tasks in `Related Task`. Later screens are checked in their own tasks' cases.
- A task's **required cases** are the cases that name it in `Related Task`, retired cases excluded. The task is `Accepted` when all of them pass. Every task has at least one required case; a task with none is a coverage gap.
- **Task acceptance** lists every task in chunk 15, in execution order, with its phase, its wave, and its required cases, derived from the `Related Task` column. The Delivery status itself is recorded in chunk 15.
- A case whose Related Task, or a task in its `Needs`, is `Blocked` or not sequenced is a **blocked scenario**: list it under Provisional and blocked scenarios with its `DP-NN` / `TD-NN`. (This is not the `Blocked` testing result, which a tester sets during execution.)

**Coverage per use case** (expected behaviour comes from the approved requirements and use cases; chunk 15 adds coverage, dependencies, and sequencing)

| Scenario type | Derived from |
|---|---|
| Positive | Main Flow; every acceptance criterion is proven by at least one case. One case may prove several criteria and flows: list them all in `Related UC` instead of writing a near-copy. |
| Alternative | Every A-flow |
| Negative | Every E-flow; validation failures; every matrix `-` cell that matters (access refused) |
| Boundary | Every numeric or time-based business rule: at, below, and above the limit |
| Business acceptance | NFR business measures (10), reports (09), integrations as the user experiences them (08), UI/UX standards (11), `(BAT observation)` cases |

The flowcharts exist by now (gate condition G5). Cross-check every one: each decision branch and each terminal outcome has at least one case. A mismatch is a coverage gap or a `CF-NN` finding, never a silently added expectation.

**Unresolved expectations.** The gate guarantees the known items are resolved, so this only happens when writing the suite exposes a new gap. Raise a `TD-NN` (it shuts the gate for chunk 17). If an expected result cannot be finalised: add `(Provisional)` to the TC Name, state the currently documented expectation followed by `Pending TD-NN`, or `Cannot be finalised - pending TD-NN` when nothing is documented. List every such case in **Provisional and blocked scenarios**. Never invent an expected result.

**Coverage gaps** are explicit: a use case, flow, rule, or NFR with no case is listed in **Coverage gaps** with the reason and its `TD-NN`. Always state the counts that were checked: Main Flows, alternate flows, exception flows, acceptance criteria, numeric rules, NFRs, section-derived capabilities with no UC, flowchart branches, and tasks, and how many of each have no case (for a task: no required case). `Total test cases` equals the actual number of TC rows, retired rows excluded: count them.

**Numeric-rule count example.** A source limit of 20 requests per day is one numeric rule, not three rules because it has below/at/above cases. A separate 30-minute deadline is a second rule. List the counted source rules with their source references in the coverage audit; count cases separately.

**Legacy file.** If an unnumbered `uat-bat-test-cases.md` exists in the BRD folder, do not overwrite or delete it. Regenerate the suite as `16-uat-bat-test-cases.md` in the same folder, using the legacy file as input: keep its TC IDs and any filled Testing Result / Testing Comment cells. Where a legacy case disagrees with the BRD, the BRD wins and the difference is recorded as a `CF-NN`. Tell the user the legacy file can be retired.

---

## Chunk 17 - `17-for-ppt.md`

**Written only when the delivery gate is open**, and only after chunks 15 and 16 were written without raising a new open item. Never written in a light run (SKILL.md § Light run).

Two clearly separated sections, both consistent with the latest confirmed requirements and flows. Summarise the SoW when one was the source; when none exists, say so and summarise scope from chunks 01 and 04. The brief may cite the SoW directly for facts the BRD leaves out on purpose (deliverables list, timeline, milestones), naming the SoW section. Never commercial terms.

**Audience, purpose, and length** come from the user. When the user has not said, write them as `Recommendation:` and ask in the handoff. Plan one video per representative use case, typically 3 to 6.

### Design standard

The project files that rule the whole generation (SKILL.md principle 16) apply here as everywhere. For the look of the deck and videos:

- **Constitution found:** its color and typography token sections drive the Color palette, Typography, on-screen text, and visual style. Name tokens; never restate or copy raw hex values. Do not work from memory of a constitution you have not read in this run.
- **No constitution:** use chunk 11 (Primary Color, Language & Locale). Typography becomes `Recommendation:` and is asked in the handoff.

Record what was used on the **Design standard** line of the chunk. Chunk 11 is the business baseline and the constitution the visual detail; if they conflict (for example a different primary color), do not pick one: raise a `TD-NN` and label the affected Deck settings row `Provisional (TD-NN)`.

**Logo is optional.** Use it when the user or project provides one (file or link); otherwise write "None provided" and use the product name as a text wordmark. A missing logo is never a `TD-NN` and never blocks the chunk. Never generate or describe an invented logo.

**Accessibility and locale.** Slide text, on-screen video text, and key visuals meet at least 4.5:1 contrast; meaning is never carried by color alone. Numbers, dates, and currency follow chunk 11 Language & Locale, with the currency code shown in multi-currency figures.

### A. Executive presentation brief

Input for a deck-generating agent. A suggested slide sequence; every slide has an ID (`SL-NN`), a **title**, one **key message**, 3-5 concise **talking points**, a **suggested visual** (cite the figure, mockup, or table when it exists), **sources**, and a **status** (`Confirmed` / `Provisional (TD-NN)`).

Must cover: business problem, objectives, and intended value; scope and key deliverables; major user journeys and representative use cases; short demonstrations of key use cases (actor, trigger, main interaction, outcome); material assumptions, dependencies, and unresolved decisions. With the gate open, the known decisions are already taken: the decisions slide lists the key decisions from the Resolution Log, plus any `TD-NN` raised while writing this brief.

Choose representative use cases by evidence, and state the reason: they carry a Business Objective, cover each primary persona at least once, or sit on the main journey in chunk 05. Do not rank by guessed importance.

### B. Series of 30-second use-case videos

A coherent series; each video tells one focused use-case story and lasts **exactly 30 seconds**.

Per video: title, audience, objective, source use-case references; a timed storyboard; voiceover, on-screen text, and visual direction per scene; one generation prompt per scene or clip; editing and assembly instructions. One **Series continuity guide** covers characters, setting, visual style, and transitions across all clips.

| Rule | Why |
|---|---|
| Scene durations are whole seconds and **sum to 30**. Show the total row. | The total is verified before presenting |
| Voiceover: at most 70 words per video, and no scene above about 2.5 words per second. Show the word count. Count a hyphenated word as one word and a number as it is spoken ("30" is one word, "24/7" is three). | Keeps narration speakable in the time |
| On-screen text: 7 words or fewer per scene, added in the edit, never requested from the video model | Generated text is unreliable |
| On-screen text uses the Deck settings typography and palette; generation prompts describe the palette in plain color words, never hex codes or token names | Keeps the series on brand; video models do not read tokens |
| Product screens come only from the approved mockups (to-do step 4, approved before this chunk can exist), used as reference images or composited in the edit. Never ask the model to invent a product screen. | Invented screens misrepresent the product |
| The prompts are written for **Higgsfield**. "Compatible" means three things only: one plain-language prompt per clip, one clip per generation, and an optional reference image per clip. Verify these at generation time; where one does not hold, composite in the edit instead. | Keeps the prompts usable without claiming features |
| Generation prompts are plain natural language, self-contained per clip (subject, action, setting, camera, lighting, style, mood), and repeat the continuity phrases verbatim | A video model does not remember earlier clips |
| Keep **Generation prompts** and **Editing and assembly** in separate sub-sections | Different tools, different people |
| No tool parameters, flags, negative-prompt syntax, model names, or claims about what the generator can do. State the clip length in whole seconds with the note "verify the chosen model's supported clip lengths at generation time; generate the next longer supported length and trim". | Supported lengths and features differ per model and change over time |
| Characters are described by persona and appearance, not given invented names or titles beyond the persona. A system actor (an automated process) is never a character: show it through its effect on a screen or on a person. | Personas are requirements; names are not |

---

## The gated diagram step (todo step 5)

A light run skips this step (§ Light run).

**Gate.** Begin only after steps 1-3 are `Complete` with evidence: verify conditions G1-G3 of § The delivery gate against the files. Step 4 (mockups) is not a precondition: steps 4 and 5 run in parallel once G1-G3 hold. If asked for the diagrams while G1-G3 are unmet: list what is missing and stop. The product manager's explicit confirmation, or a Product Owner stand-in's (SKILL.md step 8, Stand-ins), is valid evidence for step 3 (record it with the date); steps 1 and 2 are verified in the files. Never generate on an unconfirmed gate, and there is no override. (The Summarized Workflow in chunk 05 is not gated; it is part of normal generation.)

**What is drawn, and where**

| Destination | Diagram | Rule |
|---|---|---|
| Chunk 05, new section `## Use Case Diagrams` after the Use Case Summary | Use-case diagram(s): actors, use cases, system boundary, relationships | One overview diagram if it fits about 30 lines; otherwise one per persona in chunk-05 order. Every `UC-NN` appears in at least one diagram (rows marked `Merged into` or `Removed` excepted). |
| Chunks `06*`, new sub-section `### Flowchart` after `### Alternate & Exception Flows` | One logical flowchart per qualifying UC, with connected numbered views when needed | Required for 3 or more Main Flow steps and at least one documented decision point. Otherwise record the skip reason in the to-do; add nothing to the UC. Preserve the original figure anchor, assign stable IDs to extra views, label continuation nodes, and check the union of nodes/edges against the narrative. |

Notation and syntax rules: `mermaid-diagrams.md` § Use-case diagrams and § Use-case flowcharts.

**Discipline**

- The narrative is the source of truth; the diagram is a derived view. Every node and edge traces to a step, flow, rule, or actor field. Every documented A/E flow appears.
- Keep existing identifiers: use-case IDs in node labels, step numbers in step nodes, `A1` / `E1` on branch edges.
- Stay consistent with the finalised requirements. Mockups may be in progress in parallel: if a mockup and a diagram disagree on a flow, record a `TD-NN`; do not pick one.
- **Do not invent behaviour to close a gap** (for example an alternate flow that never says where it rejoins). Record a `TD-NN`, mark that diagram `Provisional` in the tracking table, and finalise it after the answer.
- An exception the narrative does not tie to a step starts from its own start node (for example "At any time before the decision"). Never pick a step for it.
- Every diagram is a numbered figure with the mandatory **Summary** line and a Figures index row in chunk 00. New figures take the next free number; existing figures are never renumbered.
- Apply the semantic version rule below. Changed meaning bumps once per update. Editorial layout/splits preserving every rule, actor and path bump nothing. Rerun the consistency check (C9 included, against the union of views). Mark downstream outputs Stale only when their source meaning changed. Metadata-only index/link updates do not invalidate them.

**Diagrams that already exist.** A transformed source, or a BRD written before this rule, may already hold use-case diagrams or flowcharts. Keep them; never delete source content. List each in the step 5 tracking tables as `Pre-existing - re-verify at step 5`, and re-verify it against the narrative when step 5 runs. The rule is that no **new** use-case diagram or flowchart is drawn before the gate.

**Completion criteria for step 5:** chunk 05 contains the applicable use-case diagrams; every qualifying `06*` use case has its flowchart and every other use case has a recorded skip reason; all Mermaid blocks parse; the updated chunks pass the consistency check.

---

## Light run

This section applies only to a light run (SKILL.md § Light run). A run without `light` reads only its last part, A later full run on a light-built BRD. Every other rule of this file holds in a light run unless this section changes it.

### The to-do in a light run

| Step | In a light run |
|---|---|
| 1 Resolve open items | Answered in the order of SKILL.md § Light run: a fact in the sources or project files, then an answer the user already gave, then the recommended option or stated default. A person-only fact stays `Open` with its `TD-NN` row, and the step stays `In progress` while one is open. |
| 2 Consistency check | The first full run, then only the reruns G2 needs: one scoped rerun after each batch of applied corrections, within the three runs of § Step 2. The third run's corrections are applied in this request, each mechanical or answered in the order above, and their `TD-NN` rows go to `Resolved`. Then one last check covers only the lines they changed: it is not a fourth run and starts no new hunt, and its record reads `Last check (light run, not a run)`. A finding of that check that changes only those lines is applied the same way. Any other finding stays `Decided - pending application`, with its `TD-NN` row, and the handoff lists it. Step 2 reads `Complete` once every finding has a disposition and the last run or last check follows the final change; a finding left `Decided - pending application` by the last check is listed in its evidence. |
| 3 Grill-me | Status `Skipped (light run)`. Evidence: `Light run (<date>): not run`. The "Take into the session" list and the handoff prompt are still written, ready for a later run. |
| 4 Mockups | One offline HTML prototype replaces the Figma mockups (below). Status `Built (light run), not approved`, or `Pending gate` while G1 and G2 do not hold. |
| 5 Diagrams and flowcharts | Status `Skipped (light run)`. The tracking tables are filled: planned skips read `Skipped`, every other row reads `Skipped (light run)`. No diagram is drawn. |

A step that is already `Complete` from an earlier run keeps its status and evidence. A light run marks only the steps that are not complete.

### The step 4 prototype

- **One file:** `./brd-[project-slug]/prototype/[project-slug]-prototype.html`, in COMBINED mode too.
- **Self-contained and offline:** every style and script is inside the file. No external font, library, image, or network call. It opens from the file system in a browser.
- **When:** at the end of the to-do, once G1 and G2 hold. While they do not hold, step 4 reads `Pending gate` and no prototype is built.
- **Screens:** the screens the use cases need. The expected coverage of § Step 4 decides them, with one `MK-NN` row each in the mockup coverage table. Each screen names its `UC-NN`, or its `MK-NN` and owning report or requirement section when no use case exists. Each Main Flow can be clicked through from one start screen. States and role differences appear as the use cases and the matrix (07) state them. Simulated data is labelled.
- **Look:** the project's `ui-ux-global-constitution.md` tokens when it exists (its sections cited by name); otherwise the brand or key color of chunk 11 when a source gives it; otherwise neutral tokens. Colors are defined once as named tokens and never as raw hex in components. A missing brand or key color is a person-only fact: its chunk 11 marker and `TD-NN` row stay, and the handoff lists it. Text meets at least 4.5:1 contrast.
- **No new behaviour:** screen text uses the BRD's terms, and a screen never shows behaviour the BRD does not state. A gap it exposes becomes a `TD-NN`, as in § Step 4.
- **Coverage table:** each row reads `Built (light run), not approved` in its Status cell and `-` in its Play-through cell. Its Figma link cell holds the prototype path with the screen's anchor (`prototype/[project-slug]-prototype.html#mk-01`). Breakpoints delivered names only the breakpoints the source or a confirmed project rule states. No mockup brief is written.
- **No approval, no play-through, no stop.** The prototype is never evidence for step 4 or G4.

### The delivery gate in a light run

| # | In a light run |
|---|---|
| G1 | As in § The delivery gate, except that open items may remain when each one asks only for a person-only fact (SKILL.md § Light run): an `Open` `TD-NN` row, an `Open` `OI-NN`, or a `[NEEDS CLARIFICATION: ...]` marker. Every other item must be closed: `Deferred` and `Decided - pending application` still count as open, except a finding that the last check of step 2 (§ The to-do in a light run) leaves `Decided - pending application`. That finding does not hold G1: content of 15 and 16 that depends on it is labelled `Provisional (TD-NN)`. |
| G2 | Unchanged, except that a finding the last check of step 2 leaves `Decided - pending application` does not hold it (G1 row). |
| G3, G4, G5 | `Skipped (light run)`. |

The Gate line reads `Open (light run: G1, G2)` or `Shut`. The Downstream outputs row of chunk 17 reads `Locked`, waiting for a run that is not light.

### Chunks 15 and 16 in a light run

Once G1 and G2 hold, the same run writes 15, then 16, right after the to-do (SKILL.md step 8c), by the rules of § Chunk 15 and § Chunk 16, with these changes:

- The gate check before each chunk reads G1 and G2. The template's `GATE:` comment is written as `GATE: Open (light run: G1, G2), verified <date>`; the template's full-run wording does not apply.
- Content that depends on a person-only fact is labelled `Provisional (TD-NN)` with that fact's row, and its marker stays in the body. This does not stop the next chunk.
- A new gap found while writing that is not a person-only fact follows the usual rule: a `TD-NN`, `Provisional (TD-NN)` on the affected content, and the next chunk waits.
- Chunk 15 uses the use cases as input. The prototype may be cited as a visual reference; it is not approved.
- Chunk 16 takes its cases from the flows in `06*`: each decision point and each outcome of the Main, alternate, and exception flows has at least one case. Its Design reference reads `HTML prototype (light run, not approved): prototype/[project-slug]-prototype.html`. In Coverage gaps, the count of flowchart branches reads `None (light run)`.
- Chunk 17 is never written.

### A later full run on a light-built BRD

A BRD is light-built when the master's Generation line holds `light`. In COMBINED mode, which has no master, it is light-built when `14-todo.md` holds a `(light run)` status. The first request without `light` that writes or updates `14-todo.md` while it still holds a `(light run)` status restores the full rules in the same run:

- Step 3 reopens `Not started`. Steps 4 and 5 reopen as unstarted steps: `Not started`, or `Pending gate` while G1-G3 do not hold (§ Chunk 14, Step status values). Every mockup row and step 5 row that reads `(light run)` reopens the same way.
- The prototype stays in the folder as reference input for the step 4 mockups. It is not evidence for step 4, and the Figma mockups are made as usual.
- The delivery gate goes back to G1-G5, read the full way: a person-only fact still open keeps G1 unmet.
- Chunks 15 and 16 that the light run wrote are marked `Stale` in the three places of § The delivery gate, Re-lock (a status mark, not a write). They are refreshed once the full gate is open. Chunk 17 stays `Locked` until then.
- Every answer the light run took stays applied. That request's handoff lists each one once, by ID with its `Light run: ...` decider, for the user's review. Changing one is a normal targeted update.
- The master's Generation line keeps `light`: it is the record of how the BRD was built.

Restoring the full rules changes only statuses in chunk 14 and the state of 15 and 16. It bumps no version (§ Refresh triggers, Version).

---

## Refresh triggers

Later confirmed changes must reach the downstream outputs. IDs stay stable; statuses and links are updated; chunk 14 is always updated last. The state of 15-17 is always set in the three places of § The delivery gate, Re-lock.

**Chunk 14 is refreshed at any time. Chunks 15, 16, and 17 are refreshed only while the delivery gate is open.** A change that reopens the to-do marks them `Stale` instead.

| Change | Chunk 14 (always) | Chunks 15-17 |
|---|---|---|
| An open item is accepted, adjusted, or rejected | TD status, `Blocks`, step status, evidence | Nothing yet if they do not exist. If they exist: refresh what cited the item, once the gate is open. |
| An open item is deferred, or a new one appears | TD row stays or is added; step 1 returns to `In progress` | `Stale` and locked |
| A use case changes (flows, rules, acceptance criteria, actors) | Recheck matrix/consistency and affected diagrams. Reopen only mockup rows whose actor-visible flow, state, rule, role or content changed; record the before/after impact evidence when keeping approval | Stale until the gate is clear, then refresh affected task/test/slide/video content |
| A use case is added or removed | All of the above | As above, plus Use-case coverage (15), Traceability Matrix and totals (16), series overview (17) |
| A use case's Phase changes | Consistency check rerun (UC Stats, detailed block, scope label) | 15 and 16 `Stale`, then refresh the task phases and order, the phase blocks, and the Phase columns. 17 only when it cites the phase. |
| A use case's Priority or Complexity changes | Consistency check rerun (UC Stats, detailed block) | Nothing: chunks 15-17 do not follow these values. |
| Scope, NFR, integration, report, or UI/UX standard changes | Consistency check rerun | `Stale`, then refresh the tasks, acceptance cases, and slides citing it |
| Mockups change after approval | Step 4 returns to `In progress` | `Stale`, then refresh visuals and reference inputs in 17 |
| The project's `AGENTS.md` / `AGENT.md` changes, appears, or is removed | Consistency check rerun | `Stale`, then refresh what it affects |
| The project's `ui-ux-global-constitution.md` changes, appears, or is removed | Step 4 returns to `In progress` when the Figma or responsive rules changed | 17 `Stale`, then refresh Deck settings, the Design standard line, and the continuity guide |
| A logo is provided or replaced | Nothing | Refresh the Logo row and end cards in 17 (not a content change) |
| A request without `light` on a light-built BRD (§ Light run) | Steps 3-5 reopen; the gate goes back to G1-G5 | 15 and 16 `Stale` if the light run wrote them; 17 stays `Locked` |

**A `Complete` step returns to `In progress` when its own inputs change.** Reopen these:

- steps 1/2 for new items/content (a new question reopens steps 1-2);
- step 3 when a new choice needs the product manager's (or a Product Owner stand-in's) confirmation;
- affected step 4 rows for changed actor-visible flow/state/rule/role/content or confirmed visual rules;
- affected step 5 rows for changed narrative paths.

Keep unchanged row approvals/completion evidence. An editorial diagram split does not reopen mockups when a recorded impact comparison proves no screen behaviour changed. If G1-G3 fail, pause new downstream work: unstarted rows say `Pending gate`, changed rows reopen `In progress`, unchanged completed rows retain their evidence. After content work rerun step 2, then verify G1-G5; completed rows never override a failed overall gate.

**Delivery progress on a refresh.** A refresh of 15 or 16 keeps every Delivery status and every test result, except where it changes what was tested or what must be built. When a refresh changes what a case checks (its description, example, or success criteria), clear its Testing Result and Testing Comment. Then compare each affected task's **Expected deliverables** and scope in chunk 15 before and after the refresh:

- **Unchanged:** the delivery team's confirmation still covers the task. When a required case of an `Accepted` task changed, or the task gained a new required case, set it back to `Ready for test` until the case passes.
- **Changed or added deliverables:** the confirmation no longer covers them. Set an `Accepted` or `Ready for test` task back to `In progress` until the delivery team confirms again that every current deliverable is built. Its dependents lose that met dependency; the refresh names any that have already started.

**Version.** One update, one version. An update is one request, from its first change to its handoff. The first build (every part, the review, the acceptance loop, and the to-do) is one update, at 1.0. Moving a BRD that already has versions from another format or an older template into this one is one update of that BRD: one minor step above its last version. Only a **content change** bumps the version: a change to what chunks 00-13 say about the product. The update's first content change bumps the version one minor step (1.0 to 1.1, 1.9 to 1.10; a major step only when the user asks for one) and opens one Changes Log row. Every later change in the update goes into that row, also after a pause: accepted open items, applied decisions, and consistency corrections. The row ends with `Chunks:` and the number of every chunk whose content changed (a combined BRD names the changed sections; the first build's row ends with `Chunks: none (initial build)`). The new VERSION goes in chunk 00, in `[project-slug]-brd-master.md`, and in each changed chunk. Every other chunk keeps the version in which its content last changed, and chunks 15-17 keep the version they were written at (their basis line). No two rows share a version.

**Version bookkeeping.** Date an update row by the request's first content change, and the first build's Initial draft row by the day the first build completes (in `parts`, when part 3 completes); record later event dates in their own logs. Write `Chunks: none (initial build)` on the first row. Include only semantic content changes: routine cover/version/index/footer synchronization is not another changed-content chunk. Figma link-only updates in UC UI/UX or a report section and diagram layout/splits preserving every rule, actor and path are editorial. Changed branch/rule labels or outcomes are content changes. A rewritten companion header carries the current parent version; decision/process tracking or header synchronization alone bumps nothing.

These are **not** content changes. They bump nothing, do not reopen step 2, and make nothing `Stale`:

- status and link updates in chunk 14;
- Table of Contents, index, and `[project-slug]-brd-master.md` rows for the delivery chunks (chunk 00's Table of Contents lists 14 always, 15-17 once written);
- PREV / NEXT footers;
- an open item that a delivery chunk raises about itself (it reopens step 1 and labels that chunk `Provisional`);
- raising an open item in chunk 13, or rewording its question, options, or Recommended Answer while it is undecided: applying its decision is the content change (§ Special cases, Open items raised after the acceptance loop);
- a task's Delivery status in 15, and a case's Testing Result and Testing Comment in 16: execution tracking, recorded at any time, whether the gate is open or shut;
- a merge or re-chunk (`chunking.md`): the layout changes, not what the BRD says;
- a Figma link-only update in a use case's UI/UX section or a report section;
- a diagram layout change or split that keeps every rule, actor and path (C9 still checks it against the narrative);
- editorial rewording that changes no fact, number, rule, actor, identifier, or meaning (a Summary line put in plain language, for example). When unsure, treat the edit as a content change.

**Cover status.** A content change to an `Approved` BRD sets the cover's Status to `In Review` and its Date to the change date. Status becomes `Approved`, and the approver's name goes in the Reviewed/Approved By cell of the latest Changes Log row, only when the user names the approver, or when the run's answer policy names an Approver stand-in, whose label then fills the cell (SKILL.md step 8, Stand-ins). Until then that cell stays empty. The Approver stand-in signs only the BRD's latest version, and only when all of these hold:

- the request asks for sign-off (for example "sign off the BRD");
- the delivery gate is `Open` (G1-G5 met, verified against the files) and no item is `Decided - pending application`;
- if a business review changed that version, that review session has closed with every hand-off `Done`.

The session has closed when the review's tracker has its **Hand-offs** block and no point in the tracker's point table is `Pending` or `Decided` (`Partially applied` and `Deferred` do not hold the session open). Verify each hand-off's Done evidence even when another condition already fails. A condition is never reported unverified. A hand-off row is `Done` when the user said it ran, or when the owner's own record shows it, whatever the tracker cell reads (owners never write the tracker). The owner's record is:

- for a BRD, a consistency check run in chunk 14 whose Trigger names the review;
- for an SDD, a Reconciled entry after the review with its step 6a order evidence;
- for an LLD, 16 §19.1 naming the SDD version the review produced;
- for a Pre-SDD, a Changes Log row after the review that names the review.

A record counts only when the owning skill wrote it after the review (a Changes Log row below the review's row, a chunk 14 run whose Trigger names the review, or an action entry saying the hand-off was taken), never the review's own entries in the owner's registers. Otherwise the cells stay empty and the handoff names the version as unsigned, with the unmet conditions. A person the user names as approver signs whatever the conditions; the handoff still lists each condition that does not hold.

At the start of every run, compare the basis line of 15-17 (`Basis:` in 15 and 17, `Baseline:` in 16) with the current BRD version: an older basis means `Stale`.

User phrases such as "refresh the delivery chunks", "update the todo", "regenerate the implementation plan / test cases / ppt brief" trigger a gate check first. Chunk 14 is refreshed in any case.

---

## Special cases

- **No chunk 13.** A BRD written before the reviewer pass existed has no Open Items chunk. Run SKILL.md steps 7-8 first. If the user declines, say so in step 1 of the to-do and build the register from the inline markers and chunk 02 only.
- **Open items raised after the acceptance loop.** These can raise new `OI-NN` entries:
  - the consistency check;
  - the writing of 15-17;
  - a Reviewer Note whose choice is needed to finalise the current BRD (SKILL.md step 7, Editorial ownership);
  - a live remainder in a decision or marker record that needs a business choice (§ Step 1; for a business review record, SKILL.md step 10);
  - a grill-me question the session leaves open that needs a business choice (§ Step 3);
  - a difference that a pre-BRD or a proposal brings to an existing BRD (`transform-detection.md` § Edge cases, which gives its `Where` text).

  Write them in chunk 13 with the full schema. Add "(raised by consistency check CF-NN)", "(raised while writing chunk NN)", "(raised from Reviewer Notes)", "(raised by business review [point ID])", or "(raised by the grill-me session of <date>, <question id>)" to their `Where` field (reuse an existing item only when it covers the same question from the same review point and tracker; otherwise raise a new item). Add the `TD-NN` row, and walk the user through them with the same acceptance loop (SKILL.md step 8) before anything is applied. Applying them is a content change: the rerun it needs counts toward the session's three runs (§ Step 2). Third-run discoveries follow § Step 2. A decision on one is recorded as `Decided - pending application` in its `TD-NN` row (§ Step 1), then applied and rechecked in the next request. Name unresolved counts and the next action in the handoff.
- **Decisions with no open item.** A new or changed grilling choice with no OI gets a resolved TD, Changes Log pointer and companion decision record. Confirmation of an unchanged settled rule is evidence/history only, with its source and confirmer; it creates no TD or content bump.
- **Delivery chunks from an earlier version of this skill.** Chunks 15-17 that sit next to a `14-todo.md` with no Delivery gate block were written before the gate existed. Mark them `Stale`; they are refreshed only once the gate is open. In a transform, source material of this kind (test cases, delivery plans, slide decks) goes to the Appendix (12) as reference files: it is input for 15-17 once the gate opens, never 15-17 itself.
- **Migration history.** Bundle a read-only source snapshot under the output tree and link it from Appendix. Keep available old OI fields and label incomplete historical records; never fabricate options or Why. Revalidate old gate evidence against current rules. Preserve TASK/TC IDs and filled results/comments in source delivery material, with explicit mappings for real ID collisions. Retained results are historical evidence, not acceptance of changed requirements.
- **15 and 16 written before per-case readiness.** A chunk 15 with no Delivery status, or a chunk 16 with no `Needs` column, still carries the old rule that a section runs only after its tasks are complete. That rule can block every task. Refresh both to the current skeletons the next time the gate is open. Keep every `TASK-NN` and `TC-...` ID and every filled Testing Result and Testing Comment. Add the `Needs` cells and the Task acceptance table. Set each Delivery status from the evidence: `Accepted` when every required case shows `Success`, `In progress` or `Ready for test` when the delivery team confirms it, otherwise `Not started`. This is a format change, not a content change: it bumps no version.
- **Collapsed layout.** When chunking.md's low-count rule merged 05 and `06*` into `05-user-journeys-and-use-cases.md`, read "`06*`" in this file as the Detailed Use Cases part of that chunk.

### COMBINED mode adaptations (chunks 14 and 17 as separate files)

- The BRD is one file, `../BRD-[ProjectName]-v[X.X].md`. Every link that would point at a chunk points at that file, with the section name or the identifier in the link text: `[UC-04 (Detailed Use Cases)](../BRD-Refunds-v1.2.md)`.
- There is no `[project-slug]-brd-master.md`. The grill-me handoff prompt says "Read ../BRD-[ProjectName]-v[X.X].md first, then 14-todo.md".
- The footer becomes `<!-- BRD: ../BRD-[ProjectName]-v[X.X].md | PREV: none | NEXT: 17-for-ppt.md -->` in 14, and the mirror of it in 17.
- The combined file name carries the version. After every version bump, repoint the links in 14 and 17. Like a Stale mark, a link repoint is not a write, so a shut gate allows it in 17.
- Inside the combined file, sections 15 and 16 cite use cases and NFRs by identifier in plain text. Only their links to `./brd-[project-slug]/14-todo.md` are file links.

---

## Verification before presenting

Run the first block whenever chunk 14 is written or updated. Run the second block only when 15-17 were written in this run. Record failures as `CF-NN` rows (check C10). Fix what is mechanical, except a failure that the request's third run finds or that is found after that run, when its fix changes chunks 00-13: it is a third-run discovery and waits for the next request (§ Step 2).

**Whenever chunk 14 is written or updated**

- [ ] Chunk 14 keeps the fixed order: resolve open items -> consistency check -> grill-me -> Figma mockups -> use-case diagrams and flowcharts, with Miro optional afterwards.
- [ ] Every step has Status, Required inputs, Expected output, Completion criteria, Evidence. No step is `Complete` without evidence. Steps 3 and 4 are not `Complete` without the product manager's confirmation, or a named stand-in's (SKILL.md step 8, Stand-ins).
- [ ] Step 4 points to the constitution's token, responsive, mockups and prototypes, and Figma prototypes sections, by name, when the project has one, or records "No UI/UX constitution found; chunk 11 used", carries the mockup brief, and its coverage table has the Playable, Breakpoints delivered and Play-through columns.
- [ ] G1-G3 were checked before new step 4/5 work. When shut, unstarted rows are Pending gate, changed rows reopen In progress, and unchanged completed rows retain valid evidence. The overall gate remains shut; neither step overrides it. No new UC diagram or flowchart was drawn before the gate.
- [ ] If step 5 ran: every Mermaid block parses, agrees with its narrative, and has a Summary line and a Figures index row.
- [ ] Every `CF-NN` has traceable references and a disposition; unresolved ones are visible as `TD-NN` / `OI-NN`.
- [ ] Every `TD-NN` row has a Kind from § Step 1: `Open question`, `Assumption to validate`, or `Pending decision`. Its Source names the chunk and the exact place (for example a section, a UC step or ID, an `OI-NN`, a `CF-NN` or `DP-NN`, an assumption, or a dependency), never the chunk alone. Its Blocks cell names the use cases, NFRs, or chunk sections it blocks.
- [ ] Each `TD-NN` row holds one distinct question, or the proposals of one use case or section (§ Step 1). Every inline marker in chunks 00-12, and every `OI-NN` in chunk 13 that is not closed, is in the Source of a row that states its question (for a `Decided - pending application` item, the decision taken).
- [ ] CHUNKS mode: `[project-slug]-brd-master.md` indexes chunk 14 and lists chunks 15-17 as `Locked` (plain text, no link) until they exist.
- [ ] **Delivery gate:** if any of G1-G5 fails:
  - chunks 15, 16, and 17 were not written or refreshed, and no draft or preview of them exists;
  - their state reads `Locked`, `Stale`, or `Provisional (TD-NN)` in all three places of § The delivery gate, Re-lock;
  - their Downstream outputs rows name the failed conditions;
  - the handoff lists what is still open.

**Only when 15-17 were written (gate open)**

- [ ] G1-G5 were verified against the files before 15, again before 16, and again before 17.
- [ ] Every `06*` use case appears in the Use-case coverage table of chunk 15. A stated report, integration or other section capability without a UC has a `Requirement delivery` task citing its source section and actor; no UC was minted for it.
- [ ] No task appears before its prerequisites; cycles, missing prerequisites, and blockers are in Dependency problems, not in the waves.
- [ ] Every task carries the Phase it inherits (§ Chunk 15, Deriving tasks). Chunk 15 is ordered by phase, then by wave; every wave holds one phase's tasks; a task that depends on a later-phase task is a `Phase order conflict` in Dependency problems. Chunk 16 has one phase block per phase, in the same order, and each case sits in the phase of its Related Task.
- [ ] Every test case traces to a UC, NFR or owning requirement section, and a task. No UC was invented for section-only capabilities. Gaps/provisional cases are explicit; totals equal actual rows.
- [ ] Every task has a Delivery status (`Not started` when first written). None is `Ready for test` without the delivery team's confirmation, no confirmation predates a refresh that changed the task's Expected deliverables, and none is `Accepted` while one of its required cases has not passed.
- [ ] Every test case has a `Needs` cell that holds its Related Task. No task in `Needs` comes from a later wave than the Related Task, except in the earliest-screen case of a task with nothing of its own to see. No readiness rule is written per section or per wave.
- [ ] Task acceptance lists every task in chunk 15, each with at least one required case, and matches the `Related Task` column.
- [ ] Chunk 17 has both sections; every storyboard sums to 30 seconds; voiceover word counts are within budget; prompts are separate from editing instructions.
- [ ] Chunk 17's Design standard line names the constitution used, or says "None found"; palette and typography come from the constitution tokens when it exists, otherwise from chunk 11; the logo is used only when provided; contrast and locale rules are stated.
- [ ] Every gap found while writing 15-17 has a `TD-NN`, the affected content is labelled `Provisional (TD-NN)`, and the next chunk was not started.
- [ ] Chunk numbers, filenames, links, PREV/NEXT footers, and `[project-slug]-brd-master.md` reflect 13 -> 14 -> 15 -> 16 -> 17, and the master now links the chunks that were written.
- [ ] Chunk 14 was updated last (links, `Blocks`, Downstream outputs).

**In a light run** (§ Light run), read the two blocks above with these changes:

- [ ] Chunk 14 keeps the fixed order, with the HTML prototype as step 4. Steps 3 and 5 read `Skipped (light run)` and step 4 reads `Built (light run), not approved` (or `Pending gate` while G1 and G2 do not hold), unless an earlier run completed them. No step reads `Complete` without evidence.
- [ ] Step 4 records the prototype path, the look it used (the constitution, the chunk 11 color, or neutral tokens with the missing color listed), and its coverage table. No mockup brief is needed.
- [ ] G1 and G2 were checked against the files before the prototype, before 15, and again before 16. G1 allows only person-only facts to stay open. G3-G5 read `Skipped (light run)`.
- [ ] Chunk 17 was not written, and its Downstream outputs row reads `Locked`.
- [ ] Chunk 16 names the prototype in its Design reference, has cases for every decision point and outcome of the `06*` flows, and reads `None (light run)` for flowchart branches.
- [ ] Every answer the light run took carries its `Light run: ...` decider in `decision-log.md`, and every person-only fact left open has its `TD-NN` row. An optional reviewer question stays a reviewer note, with no `TD-NN` row (§ Step 1).
