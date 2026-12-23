# Decision Log - the decision register companion file

`decision-log.md` is the single home for the decision story behind an SDD. That story covers:

- the architecture questionnaire;
- the ecosystem selection walkthrough;
- the clarification Q&A;
- which option was chosen, who decided, and when;
- what was delegated;
- what was superseded;
- walkthrough progress;
- part-handoff instructions.

The content chunks (00-17) hold only the settled design in plain present tense; this register holds why and how it was decided.

**Companion file rules.**

- Lives in `./sdd-[project-slug]/`, next to `[project-slug]-sdd-master.md`. In COMBINED mode it is still written to `./sdd-[project-slug]/decision-log.md` (the folder is created for it), and the handoff names its path.
- Created on first use: when the first decision is recorded. The first decision can be any of these:
  - the architecture questionnaire;
  - an ecosystem walkthrough answer;
  - an eco-system file import;
  - a user override;
  - a resolved clarification;
  - a declined one-time offer;
  - a Pre-SDD loaded, offered, or declined;
  - a settled marker;
  - an accepted open item;
  - a direct design instruction;
  - a decided change from the implementation tracker (a CHG row);
  - a business review point;
  - the answer to the business review question (SKILL.md step 9b);
  - the record of an answer policy that answered a question;
  - the record of a light run that answered a question (SKILL.md § Light run).

  An "Accept all proposed" ecosystem answer with no other decision does not create it, unless an answer policy or a light run gave it: the policy's or the light run's own record does (SKILL.md step 8, Answer policy, and § Light run). Do not write an empty register.
- Linked from `[project-slug]-sdd-master.md` once it exists.
- **A declined one-time offer is recorded and not offered again.** The one-time offers of this skill are the architecture deck brief, the §6 upgrade, chunk 05a, the Tables Design format, the Pre-SDD for an SDD built before the Pre-SDD check, and a newer Pre-SDD version (one offer per version). See SKILL.md step 10. A Pre-SDD decline is also written in § Pre-SDD record. When the user declines one, the Clarification register gets one entry: the offer, `Declined`, who answered, and the date. It carries no `Rule home:`, because it settles no design point. Before it makes an offer, the skill reads the register. It does not repeat an offer the register shows declined. A later request that asks for the thing itself (for example the deck brief) is taken as asked, and its record says it supersedes the decline.
- Never merged into the combined or merged SDD. It is decision history, not design text.
- Entries are append-only in spirit: a superseded decision keeps its record, and the later record says it supersedes the earlier one.
- On any rewrite, the VERSION header carries the current parent document version. Decision/process tracking or header-only synchronization does not create a separate content bump.
- Every register entry that settled a design point carries a `Rule home:` link to the chunk section that now states it. The anchor must work.
- Every BRD ID carries its key and every use case is a link to its BRD heading, as in the chunks (`brd-to-sdd.md` § The link).

**Relationship with ADRs (one fact, one home).** An ADR in chunk 06 §10 is design content: it states the decision, its context, its rationale, and its consequences in present tense, and it stays in the SDD. The register never restates an ADR. When a decision produced an ADR, the register entry records only the process (the question, the options offered, who chose, when, what it supersedes) and links the ADR as its `Rule home:`. The rationale then lives in the ADR only. When no ADR was needed, the rationale is written in the register entry.

**What never goes here.** Current-state design (those are the chunks), ADR text (chunk 06), open review items and their statuses (chunk 18), contract divergence flags still open (chunk 10 §14.8, chunk 11 §15.5, chunk 12 §16.12), and the generation progress (`[project-slug]-sdd-master.md`, or the cover lines of a combined SDD). The register records decisions and process; the chunks state the outcome.

For a partial answer, record the applied part and the exact open remainder with its named owner and source marker. Narrow the body marker to the remainder. Its E3 status follows the dependent claim, not its location. An owner-only factual/legal question stays explicit until answered. Do not treat a partial acceptance as authority to remove the whole marker.

---

## Canonical structure

```markdown
<!--
TYPE: Decision Log
PROJECT: [Project Name]
VERSION: [X.X]
PART OF: SDD - [Project Name]
PURPOSE: Single home for the architecture questionnaire record, the ecosystem selection record, the Pre-SDD record, the clarification Q&A, and decision history; the content chunks hold only the settled design.
MAINTENANCE: New decisions are added here, not in the content chunks. The chunks carry only the resulting design and current-state caveats.
-->

# Decision Log - [Project Name]

## How to read

[One short paragraph: the numbered content chunks hold the current settled design; ADRs in chunk 06 hold each architecture decision and its rationale; this companion file holds how the decisions were reached. Read the chunks for what the system is; read this file for the decision history behind it.]

## Architecture questionnaire record

**Outcome, [YYYY-MM-DD]:** [Accept all | Walked through]. [Who answered: the user, `Policy: <policy> (set by <name>, <date>)`, or `Light run: <source|earlier answer|recommended option> (<date>)`.] Style: [modular monolith | hybrid | microservices]; [followed the recommendation | chose otherwise]. [With a loaded Pre-SDD: `Pre-SDD: PSDD v[X.X]`.]

| Question | Offered (recommended first) | Chosen | Evidence | Rule home |
|----------|-----------------------------|--------|----------|-----------|
| [Q4 Architecture style] | [Modular monolith (Recommended) / Hybrid / Microservices] | [Modular monolith] | [[KEY] 01 objectives: MVP; one team; [KEY] 10 NFRs: modest load] | [ADR-01](./06-principles-and-decisions.md#anchor) |

[One row per question, Q1-Q8. Always written, even for Accept all: the style is a structural decision.]

## Ecosystem selection record

**Outcome, [YYYY-MM-DD]:** [Accept all proposed | Answered one by one | Imported from [file] ([version], [date])]. [Who answered: the user, `Policy: <policy> (set by <name>, <date>)`, or `Light run: <source|earlier answer|recommended option> (<date>)`; when the deciders differ by part, each with what it answered, for example `the user (path), Policy: <policy> (set by <name>, <date>) (12 rows), the user (1 row)`.]

| Layer | Offered (recommended first) | Chosen | Source | Rule home |
|-------|-----------------------------|--------|--------|-----------|
| [e.g. Messaging & streaming] | [Kafka (Recommended) / SNS+SQS / RabbitMQ] | [Kafka] | [recommended, [KEY]/NFR-03] | [02 §6 row](./02-ecosystem-overview.md#anchor) |
| [BRD-mandated row the user overrode] | [locked: PostgreSQL 17] | [Aurora PostgreSQL] | [user override (ADR-NN)] | [ADR-NN](./06-principles-and-decisions.md#anchor) |
| [Import conflict, e.g. Primary RDBMS] | [Keep: PostgreSQL 17, BRD-mandated ([KEY]) / Take: MySQL 8, eco-system file § Part A] | [PostgreSQL 17] | [BRD-mandated ([KEY])] | [02 §6 row](./02-ecosystem-overview.md#anchor) |

[Only rows that were walked through or overridden, and, for an import, one row per conflict asked and per remaining row, walked through or accepted (SKILL.md step 3c item 7). Rows accepted as proposed in the other paths are not listed one by one; the §6 Source column already carries their source.]

## Pre-SDD record

[One entry per Pre-SDD event, newest last (SKILL.md step 2a and step 10): a version loaded, an offer made, an offer declined, a request raised to the E2E Architect, an answer from it. The Source Pre-SDD row of chunk 00 carries the current state; this section keeps how it got there.]

**[Loaded | Offered | Declined | Requested | Answered], [YYYY-MM-DD]:** [For a load: `PSDD v[X.X]`, the gate its master showed (`G3 Approved` or `G3 Approved with conditions`; in a light run, also `Light - unsigned`: SKILL.md § Light run), the signers, and what the load changed (the locked items applied by SDD place, the conditions turned into §4 risks, the open items raised to the E2E Architect by OI ID); for a new version, the version it replaces. For an offer: the version offered and why (an SDD built before the Pre-SDD check, or a newer version). For a decline: who answered and the date; the offer is not repeated (§ Companion file rules). For a request: its HR-NNN, its kind (create, sign, or a disagreement with a locked item), and the blockers or the open item it names. For an answer: its HR-NNN, the open items it names, and the E2E Architect's decision (a new version, recorded as Loaded; or the item kept, with the reason).]

**Rule home:** [[00 § Document Lineage](./00-cover-and-changelog.md#document-lineage), for a load; none for an offer, a decline, a request, or an answer]

## Clarification register

[One line of state, e.g. "All N open items from the review are decided on [date]." One entry per decided open item or clarification question; an item left `Decided - pending application` gets its entry when it is applied (SKILL.md step 8 item 3); a settled marker goes to § Marker register.]

### OI-NN - [short title]

**Question:** [What was asked, in one or two sentences.]

**Decision record, [YYYY-MM-DD]:** [What was decided: the chosen option or custom answer, and who decided (the user, a delegation recorded below, or the source that settled it: a BRD version such as `LOYALTY v1.2`, or a business review point; an answer policy is written `Policy: <policy> (set by <name>, <date>)`, and a light run `Light run: <source|earlier answer|recommended option> (<date>)`). The rationale, unless an ADR carries it. A question decided in stages gets one record per stage, dated, newest last; a record that replaces an earlier one says so ("This supersedes ...").]

**Open remainder:** [None, or after a partial answer the exact question still open, with its named owner and location; never in the chunks. For a question decided in stages, what is still open after the newest record.]

**Rule home:** [[Section name]](./NN-chunk.md#anchor-of-the-settled-design)

## Marker register

[One entry per inline clarification marker or contract divergence settled after it was written, whoever settled it: the user (at a part checkpoint, in a decision walk, or in a later request), a new version of a source document, or a business review point. Name the part when a part checkpoint settled it.]

### [Subject, e.g. "wallet-core retry policy for payment callbacks"]

**Resolution ([YYYY-MM-DD]):** [What was applied and who settled it: the user, a delegation recorded below, `[KEY] v[X.X]`, or business review [point ID]; an answer policy is written `Policy: <policy> (set by <name>, <date>)`, and a light run `Light run: <source|earlier answer|recommended option> (<date>)`.]

**Open remainder:** [None, or after a partial answer the exact question the narrowed marker still asks, with its named owner and location.]

**Rule home:** [[Section name]](./NN-chunk.md#anchor)

## Business review register

[One record per point of a business review (`business-reviewer-unifier`) that changed this document, written when the review applies the point.]

### [Point ID] - [short title]

**Decision record, [YYYY-MM-DD]:** [What the review decided and applied, what it replaced, and the open items or markers of this document it answers. Tracker: [review-comments-tracker.md](../review-comments-tracker.md). An open remainder, a question the decision leaves open, is stated here with its kind (a choice for this document's owner, a fact, or a question for a BRD owner or a provider). The owner's hand-off raises an open item only for a design choice the decision leaves to this document's owner; a fact, a question for the BRD owner, or a provider question stays a marker, judged by E3 (SKILL.md step 10, the business review row).]

**Rule home:** [[Section name]](./NN-chunk.md#anchor)

## Walkthrough and delegation history

[How the decisions were walked through: one-at-a-time questions, batches, and every delegation the user gave ("apply all recommended answers for the low-priority items", on what date). An answer policy set for a run is one of these delegations: recorded once, as `Policy: <policy> (set by <name>, <date>)`, with the stops and the Approver stand-in it names (SKILL.md step 8, Answer policy). A light run is recorded the same way, once, as `Light run (<date>)`. The first full run after it that writes content lists the light self-answers for review and then adds `Full rules restored: <date>, SDD v<X.X>` to that entry (SKILL.md § Light run, A later full run). Only such an entry, a Source Pre-SDD Gate `Light - unsigned`, or a `Light run - e2e gate not checked` mark makes a full run restore the full rules: an SDD with `light` on its Generation line and none of them is treated as before. Progress notes live here, never in the chunks.]

### Action entries

**Business review before the LLD, [YYYY-MM-DD]:** [Yes or No], answered by [name, or `Policy: <policy> (set by <name>, <date>)` when the policy names the business review]. Recommended: [Yes or No], because [one-line reason]. [Only once a full build has asked (SKILL.md step 9b).]

**[Action], [YYYY-MM-DD]:** [What was done in that session: chunks written, back-fills, markers raised or resolved, contracts re-reconciled, what stays pending. A direct design instruction from the user, with no question behind it, is recorded here: the instruction as the user gave it, then `Rule home:` and the link to the section that now states it. A decided change from the implementation tracker is recorded the same way: the decision with its decider quote, `Source: <KEY>/CHG-NNN` linked to the CHG row in the tracker's `tracking/changes.md`, then `Rule home:` (SKILL.md step 10, `Decided change`).]

## Part N handoff record

[The instructions a checkpoint handed to the next part (for example: "merge ledger-service into wallet-core; wallet-core owns the Transaction entity; payment-processor consumes WalletDebited"). One section per part that needed one. The chunks carry the resulting design; this section keeps the instructions themselves.]

<!-- MASTER: [project-slug]-sdd-master.md | COMPANION FILE: decision history; not part of the numbered chunk sequence -->
```

---

## Interaction with the chunks

- Applying a decision updates the chunk text as plain design in present tense ("Wallet events are published through the transactional outbox") and removes the inline marker it settles; a partial answer narrows the marker to its open remainder instead. The chunk never keeps a "resolved on [date]" stamp, an option letter, or a progress note.
- Compact traceability references to stable IDs inside design text and table cells are allowed in the chunks. Storytelling is not. The stable IDs are:
  - OI-NN, ADR-NN, and AP-NN;
  - a use case as its keyed link `[KEY/UC-NN](...)` (`brd-to-sdd.md` § The link);
  - a Pre-SDD ID as its link `[PSDD/<ID>](...)` (`brd-to-sdd.md` § Pre-SDD inputs (locked)).
- The §6 Status and Source columns keep each row's state and source label (SKILL.md step 3c items 1 and 6). A table written before those columns keeps the label in its Notes. The columns are current-state provenance, not narrative, and stay in the chunk.
- Chunk 18 keeps each item's current status line and its Resolution Log row. The narrative behind an accepted item moves here.
- `[project-slug]-sdd-master.md` keeps the generation progress and links this register; it does not duplicate the Q&A records.
