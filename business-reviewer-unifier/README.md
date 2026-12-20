# Business Reviewer Unifier

Version 1.0 (2026-12-20).

A multi-angle adversarial review panel for business and design documents, driven all the way to resolution. Part of the Product Documentation Skill Suite (see the repo-root `README.md` for the full lifecycle).

Guide documents (English Word and deck, two sample designs): [guides/](guides/).

---

## What

`business-reviewer-unifier` runs a panel of five reviewer personas over a document chain (pure-business docs, domain identification, service boundaries, project preparation, a pre-BRD when there is one, BRDs, a Pre-SDD when there is one, SDDs), merges their findings into a persistent tracker, walks the user through each finding one point at a time with full context, applies accepted decisions across every affected document (bumping each changed document's version once), verifies consistency, and hands the changed documents back to the skills that own them.

The default panel:

| Persona | Angle |
| ------- | ----- |
| Business Owner (BO) | Revenue model, GTM risk, moats and churn, phasing vs value, legally gating items |
| Domain SME (SME) | Operational realism of the confirmed business domain, regional and regulatory specifics |
| Product Manager (PM) | KPIs, milestone-value sequencing, narrative drift, persona capability gaps |
| Principal Architect (PA) | Saga ownership, consistency contracts, boundary violations, event taxonomy |
| Document Consistency (DC) | Cross-document contradictions, dangling references, silent overrides |

Optional add-on personas (Security, Finance/Legal, UX) are available on request. Findings carry `<ROLE>-NN` IDs (BO-01, SME-03) and move through a fixed status vocabulary: Pending, Decided, Applied, Partially applied, Rejected, Deferred.

It is stage 5 of the suite, and optional: the panel that challenges the documents the authoring stages write (pre-BRD, BRD, Pre-SDD, SDD). Its usual place is after the SDD and before the LLD, and it can run at any point. It is worth it for complex, sensitive, or high-stakes products; simple, medium, and non-sensitive products can skip it. It acts as the Business owner (CoE (Center of Excellence)).

This is the cross-document panel. It is separate from the single-agent reviewer pass built into each authoring skill, which reviews one document at generation time.

## Why

Single-pass reviews confirm what is already written; they rarely hunt for what is missing. This skill exists to close that gap and to make sure findings do not die in a chat log:

- **Adversarial by contract.** A reviewer that returns zero findings is re-dispatched with stronger adversarial framing. Reviewers find gaps; they never echo or praise.
- **Every finding is actionable.** Each one cites the exact document and section, and carries options with trade-offs plus an explicit recommendation.
- **Findings survive the session.** The tracker (`review-comments-tracker.md` in the project root) is the single source of truth and is updated after every applied point, never in a batch at the end.
- **One concern, resolved once.** Overlapping findings across personas are merged under one ID before the walkthrough, so the user never answers the same question twice.
- **Decisions stick chain-wide.** A point is not Applied until every affected document the review may edit reflects it, including downstream BRD and SDD chunks that cite the changed content. The review edits an SDD only where a decision targets it or makes its text wrong; deriving new BRD content into the SDD, LLDs, and gated chunks follow through the hand-offs. A cleared-context verification pass then hunts stale remnants (counts, references, superseded phrasing).
- **The chain stays whole.** A BRD or SDD made by `brd-unifier` or `sdd-unifier` keeps its template structure (tables, status values, gates, lineage, contract registries): a decision changes content, and a needed structural change is listed as a skill change instead. LLDs, Pre-SDDs (reviewed, never edited), and the content of gated chunks (BRD 15-17, SDD 19, the SDD 20 and LLD 19 deck briefs) are never edited (a gated chunk's Stale mark follows `apply-and-verify.md`, Apply rule 7). A document's version is bumped at its first change in the session, and the close hands the chain back to the owning skills, which re-check what depends on the change (the BRD's consistency check and delivery gate, the SDD's reconciliation, lineage, and delta review, each LLD's refresh and delta review). The panel itself does not check §7.3 or registry consistency; `sdd-unifier` re-checks them at the hand-off.
- **Nothing is applied silently.** A recommendation is not an approval: the user decides, or an answer policy the user set for the run takes the recommendation where `SKILL.md` § Answer policy allows, and the tracker labels each decision it takes. Partial acceptance is recorded as Partially applied with the declined parts named.

## How

### Usage

```text
business-reviewer-unifier [panel|walkthrough|apply|verify] [light]
```

| Argument | Action |
| -------- | ------ |
| `panel` | Dispatch the reviewer panel, merge findings, write the tracker. Stop. |
| `walkthrough` | Resume point-by-point resolution from the existing tracker. |
| `apply` | Apply all Decided-but-unapplied points chain-wide. |
| `verify` | Cleared-context consistency re-review, then the close and the hand-offs to the owning skills. |
| (empty) | Detect the phase from the tracker state: no tracker means `panel`; Pending points means `walkthrough`; decided but unapplied points means `apply`; all points closed but unverified means `verify`; verified with hand-offs still to run means offering the next hand-off. |
| `light` | A light run: no add-on offer, so the panel is the five default personas; an add-on the request names explicitly is still added. Points take their recommended option without a one-at-a-time walkthrough (`SKILL.md` § Light run). Combines with a phase argument in any order, or with none; "light run" and "light-work" count as `light`. Without it, the full run. |

A light run answers its own questions: from a fact in the documents first, then an answer you gave earlier, then the recommended option or default. Each point is decided that way and applied in tracker order, with no point presented and no question asked, and the run goes on to verify and the close without stopping. The SME domain is the exception: unless you named it or confirmed it in an earlier review, the run asks for it before the panel. A point that needs a fact only you or a provider can give, or one the light run may not decide (a Defer, a reserved decision), stays Pending; the final summary lists those under "Facts only you can give" and "Points only you can decide", and verify and the close wait for them. Each light decision is recorded as `Light run: <source|earlier answer|recommended option> (<date>)` in the tracker, whose header gets a **Light run:** line. The hand-offs still start only on your word. A later full run on that tracker walks the remaining points through with you, keeps the light decisions, and lists them once for your review; it then appends `; listed <date>` to the tracker's **Light run:** line, so a later full run does not list them again.

Invocation prefix depends on the agent: `/business-reviewer-unifier panel` in Claude Code, `$business-reviewer-unifier panel` in Codex, `/skill:business-reviewer-unifier panel` in Kimi Code. Or describe the task in plain words ("review the BRD and SDD from different angles") and the agent picks the skill from its description.

### The workflow

1. **Intake.** At most three questions: which documents are in scope (default: the whole chain), the SME domain (mandatory, the customer's business, never a product category), and the panel composition (default five personas; a light run makes no add-on offer). A pre-BRD is reviewed when the project has one; otherwise it is never mentioned. A Pre-SDD is reviewed the same way when there is one, and never edited. LLDs are not reviewed; each child LLD's version record goes to the reviewers as lineage context, so a lineage finding compares both ends.
2. **Panel dispatch.** One cleared-context subagent per persona, in parallel, each with the full document chain, the lineage context, its charter, and the finding schema.
3. **Merge and tracker.** Duplicates across personas are merged under one ID, findings get `<ROLE>-NN` IDs, and `review-comments-tracker.md` and its companion `review-panel-findings.md` are written per `tracker-schema.md`; the merge report also shows how many findings each reviewer left out, and you can ask a reviewer for more before the walkthrough starts (an offer, which an answer policy never takes up).
4. **Walkthrough.** One point at a time, presented in chat with full prose: the issue and its exact location, why it matters, an options table with trade-offs, and an explicit recommendation. The tracker table is restated at each step.
5. **Apply.** Immediately after each decision, the change is applied to every affected document, within the structure its owning skill defines, and the tracker row is updated. A document's first change in the session bumps its version and opens one Changes Log row naming the review.
6. **Verify.** A fresh cleared-context agent re-reviews for stale remnants of the changes, structures that drifted from the owning skill's templates, and lineage rows that disagree with the other end; fixes are applied and the pass is scored in the tracker.
   - **Step 6a. Check the traceability map.** The review reads `traceability-map.md` in the project root and owns no column. When an applied decision changes a cell's source, the hand-off to that column's owner names the rows to revisit; any other missing or wrong cell becomes a handoff request to its owner.
7. **Close and hand off.** The Changes Log rows take the verify fixes, files are renamed where the version is in the filename, and the tracker lists the hand-offs in chain order: `brd-unifier` "update the todo" for each changed BRD, then `pre-sdd-unifier` "the business review decided points on this Pre-SDD" for each Pre-SDD a decision changes, then `sdd-unifier` "BRD `KEY` has a new version" (or "the business review changed this SDD"), then `lld-unifier` "the SDD has a new version" for each child LLD (its version check also offers the trace refresh a changed BRD needs, in the same update). The close-out summary names each hand-off with its request; each runs on the user's word, or on an answer policy that names the hand-offs.

### Outputs

- `review-comments-tracker.md` in the project root: persistent, survives the session, updated after every point. It also records the version bumps, the hand-offs to the owning skills, any skill changes the decisions needed, and the point where an answer policy paused the walkthrough.
- `review-panel-findings.md` next to the tracker: every raw panel finding, with its Why and Direction, grouped under the point it ended in. Written at the merge (with any re-dispatch you ask for before the walkthrough) and linked from the tracker; the walkthrough reads a point's findings before presenting it.
- Updated documents across the chain, with version bumps and changelog entries.
- `unifier-status.md` in the project root: the shared status board the chain skills use to hand work to each other. This skill writes only its own row and the handoff requests it raises (SKILL.md § Status board).

### Reference files

| File | Contents |
| ---- | -------- |
| `SKILL.md` | Arguments, core principles, answer policy, the seven-step workflow, output conventions, status board |
| `reviewer-personas.md` | Charters for the five default personas, the SME domain rules for the orchestrator, optional add-ons |
| `panel-orchestration.md` | Subagent dispatch, finding schema, zero-findings re-dispatch, merge rules |
| `tracker-schema.md` | Tracker structure, columns, status vocabulary, footer sections, the companion panel findings file |
| `walkthrough-protocol.md` | The point-presentation contract |
| `apply-and-verify.md` | Chain-wide application rules (content within the owning skill's structure, versions at the first change), verification pass brief, close checklist, hand-offs to the owning skills |
