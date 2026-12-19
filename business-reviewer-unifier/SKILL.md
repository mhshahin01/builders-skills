---
name: business-reviewer-unifier
description: >-
  Run a multi-angle adversarial review panel over business and design documents (business docs,
  domain identification, service boundaries, project preparation, pre-BRDs, BRDs, Pre-SDDs, SDDs) and drive the findings
  to resolution. Use when asked to review documents from different angles, run a review panel or
  multi-agent review, challenge the docs, do a business review, resume a review, walk through review
  points, apply review comments, or verify applied changes. Keeps a review-comments-tracker.md in
  the project root. Arguments: [panel|walkthrough|apply|verify] [light]; with no phase argument, the
  phase is detected from the tracker. This is the cross-document panel, not the single reviewer pass built into
  brd-unifier, sdd-unifier, and pre-brd-unifier. Optional in the unifier chain (usually after the SDD,
  before the LLD): worth it for complex, sensitive, or high-stakes products; simple, medium, and
  non-sensitive products can skip it.
---

# Business Reviewer Unifier

Run an adversarial, multi-persona review of a business document chain, merge
the findings into a persistent tracker, walk the user through each point with
full context, apply decisions chain-wide (one version bump per changed
document), then verify and hand the changed documents back to their skills.

You act as the Business owner (Product Management & Business Development) in the unifier company.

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

## Argument parsing (do this first)

`business-reviewer-unifier [panel|walkthrough|apply|verify] [light]`

| Argument | Action |
|---|---|
| `panel` | Dispatch the reviewer panel, merge findings, write the tracker. Stop. |
| `walkthrough` | Resume point-by-point resolution from the existing tracker. |
| `apply` | Apply all Decided-but-unapplied points chain-wide. |
| `verify` | Cleared-context consistency re-review, then the close and the hand-offs to the owning skills. |
| (empty) | **Detect from tracker state:** no `review-comments-tracker.md` means `panel`; Pending points mean `walkthrough`; Decided points not yet applied mean `apply`; every point closed (Applied, Partially applied, Rejected, Deferred) but no Verification pass means offer `verify`; a Verification pass but no Hand-offs block means the close (step 7); Hand-offs rows still `To run` mean offer the next one; otherwise report status and ask. |
| `light` | A light run (§ Light run): Intake makes no add-on offer, so the panel is the five default personas; an add-on the request names explicitly is still added. Questions and points answer themselves, with no point-by-point walkthrough. It combines with a phase argument in any order, or with none (the phase is then detected as above); the words "light run" and "light-work" count as `light`. Without it, the full run. |

The empty-argument default runs `panel` then flows into `walkthrough`
(announce the transition). `apply` happens per point during walkthrough,
not as a deferred batch, unless the user asks to decide everything first.

---

## Core principles

1. **Adversarial, not confirmatory.** A reviewer returning zero findings is
   re-dispatched with stronger adversarial framing. Reviewers find what is
   missing; they never echo or praise what is present.
2. **Every finding cites exact doc + section.** "Somewhere in the BRD" is not
   a finding.
3. **The tracker is the single source of truth** and survives the session.
   It lives at `./review-comments-tracker.md` and is updated after every
   applied point, never in batch at the end.
4. **Nothing is applied without an explicit decision.** A recommendation is
   not an approval: the user decides, or an answer policy the user set for
   the run takes the recommendation (§ Answer policy). A light run takes it
   too, within the limits of § Light run. Partial acceptance is
   recorded as Partially applied with the declined parts named.
5. **Merge duplicates before walkthrough.** Overlapping findings across
   personas are merged under one ID; the user resolves each concern once.
6. **Chain-wide consistency.** A decision is not Applied until every affected
   document the review may edit reflects it (counts, IDs, citations,
   supersession notes) and the rest is named in a hand-off. The review
   edits an SDD only where a decision targets it or makes its text wrong;
   deriving new BRD content into the SDD is the SDD hand-off's
   (`apply-and-verify.md`, Apply rule 6).
7. **The SME is domain-bound, never defaulted.** See Intake. A product
   category (PropTech, FinTech, HealthTech) is an invalid SME domain.
8. **One point in flight at a time** during walkthrough, presented with full
   context per `walkthrough-protocol.md`. A light run keeps one point in
   flight but presents none (§ Light run).
9. **The owning skill keeps its documents whole.** A pre-BRD, BRD, or SDD
   made by pre-brd-unifier, brd-unifier, or sdd-unifier keeps its template
   structure: a decision changes content, never that structure. An LLD and
   a Pre-SDD (pre-sdd-unifier) are never edited: the hand-off carries a
   decision that targets either. The first content change to a document bumps its version
   as its own rule says, and the close hands the chain back to the owning
   skills (`apply-and-verify.md`).

---

## Answer policy

An **answer policy** is a standing instruction the user sets for a run, in
the request or in a run brief, for example "answer policy: accept the
recommended option". It may also name stand-ins and the stops it may pass.
It may cover less than the rules below allow, for example "accept the
recommended option except on security points": a point or question its
wording leaves out waits for the user, and the walkthrough stops at
that point (item 4).
With no answer policy, every rule in this skill stays as written.
The reviewer/author presents the actual current question and recommendation before recording a policy or named stand-in answer. A finding, prior settled decision, or proposed edit alone is no new actor question or owner attestation; keep the recommendation, actual answer, decider and unanswered remainder distinct.

1. **It takes the recommended option.** It answers a question only when the
   question carries a recommended option or a stated default, by taking
   that option, for example a point's Recommendation, the recommended fix
   of a verify remnant, or a stated default (the whole chain and no add-ons
   at Intake, tracker order for the walkthrough).
2. **It never defers, rejects, or adjusts.** It never defers or rejects a
   point (even when that is the recommendation), never chooses another
   option or adjusts the recommended one, and never writes a custom
   decision. Such an answer stays with the user, and the point stays
   Pending. One exception: a Recommendation to reject the point with no
   change to any document (for example "Reject, with no change") decides
   nothing new, so the policy takes it. The point becomes Rejected, its
   Decision cell gives the Recommendation's reason and the decider, and
   the close-out summary lists it for the user's review. A recommended
   rejection that changes a document, or a recommended Defer, stays with
   the user.
3. **It never supplies a fact** only a person or a provider can give: an
   intake fact (the SME domain included), a figure, a provider document, a
   legal basis, a business number, a brand color. A point whose
   recommended option needs one goes to the user. A fact the option leaves
   to the document's owner stays its open remainder (`apply-and-verify.md`,
   Apply rule 6). A target the business sets (a time limit, an NFR
   measure, a milestone) that the recommended option proposes with its
   reason is a choice, not such a fact, and the policy may take it; a
   figure that already exists somewhere (a volume, a contract term, a
   provider's limit) is a fact. The test: when the documents' evidence can
   build the options, each with its tradeoff, the question is a choice; a
   value that no offered option sets, or one that a named source not
   attached to the run would settle, is a fact. For example, a daily
   reminder once a refund request passes its 2-day approval target,
   recommended over a weekly digest, is a choice; whether goods must be
   returned before a refund, when the store's returns policy decides it and
   that policy is not attached, is a fact. A recommended option that adds
   behaviour no source states but offers options with tradeoffs is also a
   choice the policy may take, and the close-out summary lists it for the user's review: for
   example, how branches start using the portal, recommended as a pilot at
   two branches over all branches at once. Nor does the policy take a
   recommended option that makes a decision the user's standing
   instructions for the project reserve for the user (for example adopting
   a new dependency; proposing one, as a `Proposed` decision with its
   alternative, is not reserved), or that sets a business rule a source
   document rules out: such a point goes to the user.
4. **The walkthrough keeps its contract.** One point stays in flight and is
   presented in full (`walkthrough-protocol.md`). A point the policy can
   decide is decided without asking and applied right away (step 5). A
   point it cannot decide goes to the user as usual, and the walkthrough
   stops at that point until the user decides it (the tracker's
   `**Paused:**` line records the stop): the policy never skips ahead to a
   later point.
5. **Stops.** The hand-offs (step 7) are a stop for the user. A policy
   starts a hand-off row only when it names the hand-offs (for example
   "run the hand-offs"); general words such as "do everything" or "run to
   the end" do not name them. A started row runs as the owning skill's own
   request and carries this policy only when the policy says so (for
   example "run the hand-offs under this policy").
6. **Stand-ins.** A stand-in is an agent the policy names to do a person's
   task. Its output counts only when the policy names it, and the record
   names the stand-in, never a person:
   `Stand-in: <role> (<policy>, set by <name>, <date>)`.
   - `SME` confirms an inferred SME domain in place of the user (Intake).
     Anything else about the domain still goes to the user, and a product
     category is still invalid.
   - `Approver` has no task in a review: the approval cells stay empty
     (`apply-and-verify.md`, Apply rule 7).
7. **Records.** Each answer is recorded where that decision is recorded
   today, with the decider `Policy: <policy> (set by <name>, <date>)`. The
   tracker header is the only home of the policy itself
   (`tracker-schema.md`): a record in another document (a decision-log
   entry, a Changes Log row) names the policy by that decider label and
   links the tracker, and never restates the policy.

---

## Light run

`light` asks for a light run (Argument parsing). Without it, the run is
full and nothing in this section applies, except item 8 (A later full run),
and only on a tracker a light run wrote. A light run keeps its one cut: Intake makes no
add-on offer, so the panel is the five default personas, and an add-on the
request names explicitly is still added. It also answers its own questions
and makes no stop for review:

1. **Questions answer themselves**, in this order: (a) a fact in the
   documents in scope or the project files; (b) an answer the user already
   gave earlier (in this request, in an earlier tracker, or in a document's
   decision log); (c) the question's recommended option or stated default.
   This covers the Intake defaults (the whole chain, no add-ons), the
   walkthrough order (tracker order, with no offer of another), each
   point's Recommendation, and the recommended fix of a verify remnant
   (`apply-and-verify.md` § Verify). § Answer policy rules 2 and 3 bind it
   too: it never defers, rejects (except the no-change rejection rule 2
   allows), adjusts, or writes a custom decision; it never supplies a fact
   only a person or a provider can give (rule 3's test tells a fact from a
   choice); and it never takes a decision the user's standing instructions
   reserve for the user, or a business rule a source rules out. A question
   the request itself keeps for the user (for example "ask me on security
   points") waits for the user.
2. **The SME domain** is taken from (a) the invocation, or (b) a domain the
   user confirmed earlier (the **SME domain** line of an earlier tracker in
   this project, with no stand-in label). Otherwise it is a fact only the
   user can confirm (principle 7): the light run asks for it before the
   panel, the one Intake question it keeps, unless the run's answer policy
   names an SME stand-in.
3. **No point-by-point walkthrough.** In tracker order, the light run reads
   each point's raw findings in `review-panel-findings.md` and decides the
   point under item 1, without presenting it or asking. A decided point is
   applied right away (step 5), one point in flight at a time, and its
   tracker row is updated. A point it cannot decide stays Pending: the light
   run does not pause there (no `**Paused:**` line) and goes on to the next
   point. This holds when the run also has an answer policy: the pause of
   § Answer policy, rule 4 does not apply in a light run.
4. **No stops for review.** The walkthrough starts after the tracker
   summary, and after the last point closes the run goes straight on to
   verify and the close, without an offer. A phase argument still says where
   the run starts, and `panel` still stops after the tracker, since the user
   asked for the panel only. The hand-offs (step 7) stay a stop for the
   user, as § Answer policy, rule 5 says.
5. **Points left for the user.** Verify and the close run only once every
   point is closed, so a Pending point holds them. The light run then ends
   after the walkthrough with its summary (item 7). A later run takes the
   user's answers on those points; when it is light too, it goes on without
   stops.
6. **Records.** Each self-answer carries the decider
   `Light run: <source|earlier answer|recommended option> (<date>)` where
   that decision is recorded today: the tracker's Decision cell
   (`Decided by Light run: ...`), a verify fix in the Verification pass
   block, and the record in a BRD or SDD `decision-log.md`
   (`apply-and-verify.md`, Apply rule 3), which links the tracker. The
   tracker header's **Light run:** line marks the session as light
   (`tracker-schema.md`).
7. **Summary.** The summary the light run ends with (the close-out, or the
   walkthrough summary when points stay Pending) lists:
   - under "Facts only you can give", each point left Pending because it
     needs a fact only a person or a provider can give, titled
     `Point N (ID): <full concern description>`, with the fact it needs;
   - under "Points only you can decide", every other point left Pending,
     titled the same way, with the rule that kept it from the light run;
   - each answer taken from a recommended option that adds behaviour no
     source states, and each rejection it took (§ Answer policy, rule 2).
8. **A later full run.** A run without `light` on a tracker whose header has
   a **Light run:** line follows every rule of this skill: a point still
   Pending is walked through with the user one at a time, a new panel gets
   the add-on offer, and verify, the close, and the hand-offs follow their
   own rules. The decisions the light run took stay as recorded. The first
   summary that run presents lists them for the user's review, and the run
   then appends `; listed <date>` to the tracker's **Light run:** line. A
   full run lists only the light decisions taken after the last `listed`
   mark on that line, so each is listed once; when the line ends with a
   `listed` mark, it lists none.

---

## Workflow

### 1. Intake (panel phase)

Ask at most three questions, skipping anything already in context:

- **Document chain**: list the docs detected in the project root (numbered
  business docs, a pre-BRD when there is one, BRD chunk folders, a Pre-SDD
  when there is one, SDDs) and
  confirm which are in scope. Default: the whole chain. The pre-BRD is
  optional: when the project has none, the review never mentions one. The
  Pre-SDD is optional the same way and is reviewed, never edited.
  LLD folders are not reviewed. When an SDD in
  scope lists child LLDs, each LLD's version record goes to the reviewers
  as lineage context only: its master, `00-metadata.md` (Changes Log), and
  `16-references.md` § 19.1 (the SDD version it read).
  Read only that lineage material: stop the references excerpt at the next peer heading after §19.1. Do not load the rest of the references file or implementation chunks as preparation, search context, or reviewer input.
- **SME domain**: MANDATORY. Resolve in this order: (a) explicit in the
  invocation, (b) inferable from the docs' own framing; if inferred, restate
  it and ask for confirmation before dispatching (an SME stand-in the answer
  policy names confirms it instead, § Answer policy), (c) ask the user
  outright. The domain is the CUSTOMER'S business (who operates with this
  product and what they operate), not the product's tech category. Record
  the confirmed domain in the tracker header, with the stand-in's label
  when the stand-in confirmed it. A light run takes the chain and the
  domain as § Light run, items 1 and 2 say.
- **Panel composition**: default five personas (below). Offer optional
  add-ons (Security, Finance/Legal, UX) in one line; add only on request.
  A light run makes no offer (Argument parsing).

### 2. Panel dispatch

Dispatch one cleared-context subagent per persona, in parallel, per
`panel-orchestration.md`. Each receives: absolute paths to the full doc
chain, the lineage context from Intake when there is one, its charter from
`reviewer-personas.md`, and the finding schema.
Personas:

- **Business Owner (BO)**: revenue model, GTM risk, moats/churn, phasing vs
  value tensions, legally gating items.
- **Domain SME (SME)**: operational realism of the confirmed domain,
  regional/regulatory specifics, workflows the docs idealize away,
  integrations operators expect day one.
- **Product Manager (PM)**: KPIs, milestone-value sequencing, narrative vs
  feature-map drift, persona capability gaps, triggers for "beyond" items.
- **Principal Architect (PA)**: saga/compensation ownership, consistency
  contracts, boundary violations, event taxonomy, evolution triggers.
- **Document Consistency (DC)**: cross-doc contradictions, dangling
  references, citation hygiene, silent overrides between documents.

Zero-findings rule applies per reviewer (Core principle 1).

### 3. Merge and tracker creation

Merging is YOUR job, not an agent's. Dedupe overlapping findings across
personas (the surviving row notes "merged with X-NN"), assign `<ROLE>-NN` IDs,
write the tracker and its companion `review-panel-findings.md` per
`tracker-schema.md`. Present the tracker summary: total findings, merges,
per-reviewer counts, and how many findings each reviewer left out. Before
the walkthrough, the user may ask a reviewer for more
(`panel-orchestration.md` § Merge rules, rule 6). This is an offer, not a
question with a recommended option, so an answer policy never takes it up
(§ Answer policy, rule 1): under a policy, the walkthrough starts after the
tracker summary. A light run makes no such offer and starts it the same way
(§ Light run).

### 4. Walkthrough (point-by-point)

Follow `walkthrough-protocol.md` exactly. A light run decides the points
without presenting them (§ Light run, item 3). Summary of the contract:

- One point at a time, titled **"Point N (ID): full description"**, never a
  bare number.
- Tracker table restated at each step (ID, concern, status).
- Read the point's raw findings in `review-panel-findings.md` before
  presenting it.
- Full prose per point, in chat: 1) the issue and exactly which document and
  section it lives in, 2) why it matters, 3) options table with trade-offs,
  4) explicit recommendation. Then ask for acceptance, unless the run's
  answer policy takes the recommendation (§ Answer policy).
- Never substitute terse AskUserQuestion option labels for that prose.
- Security topics get first-principles explanations before the decision ask.
- Expect decisions beyond the recommendation; record what was decided.

### 5. Apply (per point, immediately after decision)

Apply chain-wide in the same step: every affected document, including
downstream BRD/SDD chunks that cite the changed content (an SDD only where
the decision targets it or makes its text wrong). Change content
only, inside the structure the owning skill defines, and bump a document's
version at its first change in the session (`apply-and-verify.md` § Apply).
Update the tracker row to Applied (or Partially applied / Rejected /
Deferred) immediately.

### 6. Verify (after all points closed)

Dispatch a fresh cleared-context agent to hunt stale remnants of the
decisions: counts, batch numbers, section references, superseded phrasing,
citations to renamed files, template structure that drifted, and lineage
rows that disagree with the version record at their other end. Fix what it
confirms, except what belongs to the hand-off (`apply-and-verify.md` §
Verify); record the pass and score in the tracker.

### 6a. Check `traceability-map.md` (before the close)

Read `traceability-map.md` in the project root, beside the hop folders. It
links each use case to its screens, design, contracts, code and tests, and
its Conventions section names the owner of each column. The review owns no
column and writes nothing in it, the Snapshot and Sources lines included.
When a decision this session applied changes the source of a cell (a use
case, a persona, a screen, a test case), the hand-off to that column's owner
names the use case rows to revisit. Any other row or cell the reviewed
documents rely on that is missing or wrong goes to its owner as a handoff
request on the board (§ Status board): Request `Traceability: <column> of
<KEY>/UC-NN[, ...]: <what is missing or wrong>`, Link the file's absolute
path, naming every row it concerns. Never edit a cell. With no file yet
there is nothing to check: the brd-unifier creates it. The review writes no
link in the file, so it has no link to check.

### 7. Close and hand off

Add the verify fixes to each changed document's Changes Log row for this
session, check the citations to any renamed file, and complete the
Versioning block in the tracker. Then write the Hand-offs block: the owning
skills re-check the changed documents in chain order (`apply-and-verify.md`
§ Hand-off).
Present the close-out summary: points by status, structural decisions list,
the rejections an answer policy took (§ Answer policy, rule 2), the choices without a source it took (§ Answer policy, rule 3), in a light run the lists of § Light run, item 7, skill changes requested, the files the session touched, new versions, and the
hand-offs with the request to give each skill. Offer to start the first hand-off; when each
row runs is set in `apply-and-verify.md` § Hand-off.

---

## Output conventions

Report local preservation/read-back checks by those names. A controller stage quiet interval requires its own receipt after the actual parent final and required child completions, with the real elapsed interval and unchanged hashes; local saves, internal waits, or a child's completion do not establish that interval. In a paused walkthrough, report the point reached, applied/pending/unreached counts, the owner-only question and hand-off, and current gate evidence. Do not claim whole-panel closure or controller quiet from local checks.

- Tracker file: `./review-comments-tracker.md` (project root, persistent).
- Panel findings file: `./review-panel-findings.md` (next to the tracker,
  written at the merge and closed when the walkthrough starts;
  `tracker-schema.md`).
- Finding IDs: `<ROLE>-NN` (BO-01, SME-03, PM-06, PA-12, DC-05).
- Status vocabulary: Pending | Decided | Applied | Partially applied |
  Rejected | Deferred.
- Encoding UTF-8, LF. Pipe tables, no hard wrap.

---

## Things this skill never does

- Never applies a Pending point.
- Never raises a point as a bare number without its description and the
  tracker restated.
- Never uses terse AskUserQuestion option labels in place of the full prose
  presentation for review decisions.
- Never defaults the SME domain or accepts a product category as a domain.
- Never lets a reviewer's zero-findings result stand unchallenged.
- Never marks the run complete with unresolved Pending points (Deferred is
  the explicit escape hatch and requires the user's word).
- Never pads reviewer output with invented findings to look thorough.
- Never batches tracker updates to the end of the session.
- Never changes the template structure of a pre-BRD, BRD, or SDD (the list
  in `apply-and-verify.md`, Apply rule 6), and never edits an LLD, a Pre-SDD, or a gated
  chunk's content (BRD 15-17, SDD 19, the SDD 20 and LLD 19 deck briefs; its Stale mark follows `apply-and-verify.md`, Apply rule
  7): a decision that needs a structural change becomes a skill change for
  the user, and what the owning skill updates goes to the hand-off.
- Never leaves a document whose content changed at its old version, and
  never closes a session without the hand-offs to the owning skills in the
  tracker.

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
| Business owner | Product Management & Business Development | business-reviewer-unifier | - | Not started | - | - | - | - |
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

- `reviewer-personas.md`: charters for the five default personas, the SME
  domain rules for the orchestrator, and optional add-on personas.
- `panel-orchestration.md`: subagent dispatch, finding schema,
  zero-findings re-dispatch, merge rules.
- `tracker-schema.md`: tracker file structure, columns, status vocabulary,
  footer sections, and the companion panel findings file.
- `walkthrough-protocol.md`: the point-presentation contract.
- `apply-and-verify.md`: chain-wide application rules (content within the
  owning skill's structure, versions at the first change), verification
  pass brief, close checklist, and the hand-offs to the owning skills.
