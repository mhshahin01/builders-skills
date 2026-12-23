# Transform vs Generate: Intent Detection

The skill produces output in either GENERATE intent or TRANSFORM intent. GENERATE intent means authoring a BRD from scratch, from conversation, or from raw notes. TRANSFORM intent means re-shaping an existing document, a SoW included, into this template. This file gives the rules for deciding which.

The user almost never says "I want you to transform this" or "I want you to generate this" explicitly. The skill must infer intent from the input.

---

## The decision tree

```
Is there a source document attached, pasted, or referenced by path?
├── No  → GENERATE (from conversation / topic seed)
└── Yes → Inspect the source:
         ├── Source is a pre-BRD or a proposal, and this product's BRD already exists?
         │   → UPDATE that BRD (§ Edge cases)
         ├── Source already follows this BRD template structure?
         │   ├── Yes (single-file form, target is chunks)  → TRANSFORM (re-chunk)
         │   ├── Yes (chunked form, target is combined)    → TRANSFORM (merge)
         │   ├── Yes, both forms match target              → TRANSFORM (refresh / regenerate)
         │   └── Yes, but stale (template evolved)         → TRANSFORM (migrate to current template)
         ├── Source is a pre-BRD (pre-brd-unifier output: pre-brd-[slug]/ or PRE-BRD-*.md)?
         │   → TRANSFORM (pre-BRD → BRD; see pre-brd-and-brd-mapping.md)
         ├── Source is a proposal (proposal-unifier output: a proposal/ folder or TECHNICAL-*-MERGED.md)?
         │   → TRANSFORM (proposal → BRD; see proposal-and-brd-mapping.md)
         ├── Source is a SoW / Statement of Work / RFP scope?
         │   → TRANSFORM (SoW → BRD; see sow-transformation.md)
         ├── Source is a different BRD format (Word doc, old template, vendor format)?
         │   → TRANSFORM (cross-template migration)
         ├── Source is a flat product spec / loose requirements doc?
         │   → TRANSFORM (informal → standardised)
         └── Source is meeting notes / Slack thread / email chain?
             → GENERATE (treat as raw context, not a transform target)
```

---

## Recognising source types

### Already follows this template

Signs:

- Has section headings matching `Executive Summary`, `Business Objectives`, `Glossary`, `User Journeys & Use Cases`, `Users & Use Cases Matrix`, `Non-Functional Requirements`, etc., in the order the template defines.
- Use-case blocks use the `Actor & Goal / Why / Preconditions / Main Flow / Alternate & Exception Flows / Business Rules & Constraints / Acceptance Criteria / Future Enhancements / UI/UX` structure. (An older revision of this template used FR blocks with `What / Why / How / Constraints / Future Enhancements / UI/UX`. Treat that as "stale, template evolved" and migrate to use cases.)
- Has a Changes Log.
- Has tables for Glossary, Dependencies, Integrations, NFRs, and the Users & Use Cases Matrix.

If 4+ of these match, treat as "already follows this template" and the work is reformat / regenerate / migrate.

### pre-BRD (pre-brd-unifier output)

Signs:

- A chunked folder `pre-brd-[slug]/` with `00-pre-brd-master.md` as its index and framework chunks such as `01-concept-sheet.md` to `24-open-items-and-assumptions-log.md`. Each chunk opens with a `PRE-BRD CHUNK: NN` comment block.
- Or a combined file `PRE-BRD-*.md` with the same frameworks as sections, in tier order.
- Discovery content rather than requirements: canvases, market sizing, PESTLE, SWOT, RICE, MoSCoW, an Executive Summary Scoreboard, and an Investor Assessment with a `Go`, `Conditional Go`, or `No-Go` verdict.

Intent: TRANSFORM. Apply `pre-brd-and-brd-mapping.md` § pre-BRD to BRD. The pre-BRD answers "is this worth building?"; the BRD takes its idea, users, scope, and priorities and states the requirements.

### Proposal (proposal-unifier output)

Signs:

- A `proposal/` folder with `<slug>-proposal-master.md`, `internal/`, and `technical/chunks/` files such as `05-scope-of-work-and-deliverables.md`, or a combined `TECHNICAL-<slug>-v<X.Y>-MERGED.md`.
- Or its hand-off file on its own, `internal/brd-handoff.md`, titled "Proposal to BRD handoff".

Intent: TRANSFORM. Apply `proposal-and-brd-mapping.md` § Proposal to BRD.

### SoW / Statement of Work

Signs:

- Section headings include `Scope of Work`, `Vendor Responsibilities`, `Deliverables`, `Acceptance Criteria`, `Commercial Terms`, `Payment Schedule`, `Project Timeline`.
- Tone uses "The Vendor shall...", "The Supplier is obliged to...", passive contractual constructions.
- Includes pricing, payment terms, or a commercial framework.
- May include a vendor evaluation criteria or response template (RFP-style).

Apply the SoW-to-BRD field mapping in `sow-transformation.md`.

### Different BRD format

Signs:

- Has BRD-like content (requirements, scope, NFRs) but section names or order don't match the template.
- Common offenders: vendor templates, BAs from a previous role, IEEE 830 / 29148 styles, Volere templates.
- Often missing one of: Changes Log, Glossary, Personas, a per-user use-case structure, a users-permissions matrix, Reporting / Analytics, UI/UX Expectations.

Re-architect into this template's section order. Carry every fact across; flag every gap that this template demands but the source doesn't have.

### Flat product spec / informal requirements

Signs:

- No clear section structure (just paragraphs or bullet lists).
- Mixed concerns in the same paragraph (objectives, FRs, NFRs interleaved).
- Often a Notion page export, a Confluence page, or a markdown brain-dump.

Treat the same as SoW transformation but skip SoW-specific mappings (no commercial section to ignore, no vendor-obligation rewriting). Heavier classification work: every paragraph must be sorted into a target section.

### Meeting notes / Slack thread / email chain

Signs:

- Speaker attributions ("Mahmoud:", "@user said:", "From: ... Sent: ...").
- Conversational tone, jumps between topics.
- Decisions and action items mixed with discussion.

Do NOT treat as a transform target. Treat as raw context for GENERATE: extract decisions and facts, but the BRD is being authored fresh, not reshaped.

---

## Transform and the generation option

A transform from a source that needs authoring (SoW, pre-BRD, proposal, a BRD in another format, a loose spec) uses the generation option like a fresh generation: `parts` by default in CHUNKS mode (`parts-mode.md`). Pure conversions (merge, re-chunk) and targeted updates of an existing BRD always run `whole`: there is nothing to review between parts. A pure conversion runs only SKILL.md step 10 and `chunking.md` § Merge handling or § Re-chunk handling: no `sow-transformation.md` mapping or sanity checks, no reviewer pass, and no version bump.

A substantive older-template migration follows the review-coverage trigger in SKILL.md step 7. A pure conversion (merge, re-chunk) does not. Record the coverage comparison so the author does not infer that old review evidence covers new risk areas.

---

## What "transform" actually means

Transform is not "copy the source verbatim into the new shape". It is:

1. **Read the source completely.**
2. **Classify each piece of content into a target template section.** A SoW paragraph might split across Executive Summary, Background, and UC-03's Main Flow.
3. **Paraphrase to fit voice and audience.** SoWs are vendor-facing; BRDs are team-facing. Same facts, different voice. (See `sow-transformation.md` § "Handling voice and audience shift".)
4. **Preserve verbatim what must be verbatim.** Numbers, dates, percentages, SLAs, named integrations, named systems.
5. **Flag every gap.** The source will not cover every BRD section. Missing items become `**[NEEDS CLARIFICATION: <specific question>]**` markers.
6. **Never invent.** If the SoW doesn't state an NFR target, the BRD doesn't get an invented one. It gets a clarification flag.

---

## Edge cases

### "Update this BRD" (existing BRD with light changes requested)

Treat as TRANSFORM with targeted regeneration:

- Identify which sections the user wants changed.
- Regenerate only those (chunks: rewrite the affected chunk files; combined: rewrite the affected sections in place).
- Bump the version in the Changes Log with a one-line description of what changed (one update, one version: `delivery-chunks.md` § Refresh triggers, Version).
- Rerun the consistency check (SKILL.md step 7, On an update). Refresh `14-todo.md` per `delivery-chunks.md` § Refresh triggers, keeping every identifier stable. If chunks 15-17 exist and their source meaning changed, mark them `Stale` (`delivery-chunks.md` § The delivery gate, Re-lock). They are refreshed only while the delivery gate is open (SKILL.md step 8c). If the BRD predates the delivery chunks, generate `14-todo.md` (step 8a); a BRD with no chunk 13 gets the reviewer pass first (steps 7-8).

### A pre-BRD or a proposal arrives and the BRD already exists

It may be a pre-BRD built from this BRD, a new version of the pre-BRD or proposal this BRD came from, or one written on its own. Update the BRD in one request, as § "Update this BRD" says, and never write it again. Build a separate BRD only when the user asks for one. When more than one BRD could be meant, take the one the request or the source names, else ask.

1. **Compare.** Read the source through its mapping (`pre-brd-and-brd-mapping.md` § pre-BRD to BRD, or `proposal-and-brd-mapping.md` § Proposal to BRD) and compare each item with its BRD home. List a difference only when the meaning differs or the BRD lacks it. A difference the owner already rejected is listed again only when the source value has changed since.
2. **Keep to what the source may change.**
   - A pre-BRD: the problem and objectives (01), assumptions, constraints, facts, challenges, and dependencies (02), scope and personas (04), priority and phase (05), and the wishlist (12). A Could item already in scope stays there: compare only its Priority. An update adds no market context. A journey, a use-case step, a rule, or an acceptance criterion changes only as a result of an accepted change to one of those.
   - A proposal: every BRD home its table names. Prices, rates, and payment terms stay out.
   - The handoff lists what this step kept out, prices excepted.
3. **Recommend.** Take the first line that fits:
   - The BRD value changed after the source was built: keep the BRD value and write `based on BRD v<X.Y>` in the row. The source names that version (`derived from BRD <KEY> v<X.Y>`, or a proposal's source register). For a new version of the BRD's own source, it is the BRD version that took the earlier one. When no version can be found, keep the BRD value and say so. A signed commitment is named as signed in the row. The Recommended Answer reads `No change: <evidence>`, and taking it marks the item `Rejected`.
   - A signed commitment: take it.
   - An unsigned offer: add it with its marker and what follows from it, such as its use case (`proposal-and-brd-mapping.md`, Unsigned offers). When it already has a marker, update that marker and keep the BRD value beside it. This settles nothing, so it is shown in the table and needs no open item.
   - Anything else: take the source value.
4. **Show the list, then decide one at a time.** Raise each difference as an open item in chunk 13, a pre-BRD open item included (it gets no marker as well), its Where ending `(raised by pre-BRD <slug> v<X.Y>, chunk NN)` or `(raised by proposal <slug> v<X.Y>, section N.N)`. First show all of them in one table: BRD value, new value, source, recommendation. Then run the acceptance loop (SKILL.md step 8), one question per item. A rejected item also gets its record in `decision-log.md`.
5. **Cite the verdict (pre-BRD).** Name it in 01 with a link, whatever it is. It blocks nothing. Each condition of a Conditional or No-Go verdict becomes a dependency in 02 with its `TD-NN` row and no open item. Ask for its owner and when it is needed in the same walk; a missing one is a marker in its cell. With both given, the row is `Resolved`, although the condition itself is still pending. The handoff links the owner's decision in the pre-BRD's chunk 23, or says that it is still to be taken.
6. **Light run.** A BRD value with no clarification marker and no `(proposed)` tag counts as accepted, and a light run never overwrites it: the item stays `Open`, also when the recommendation is to keep the BRD value. It counts as a person-only fact for the delivery gate. The run applies the rest: content the BRD does not have yet (a detail an accepted value does not state included) and gaps the source fills. An unsigned offer is applied as its marker, which stays open, and so does a condition with no owner or date. The handoff shows the table of item 4.
7. **Close.** All accepted changes are one version. Its Changes Log row names the source and its version (for a proposal, also its status), and the source's row in the Appendix file table (12) is added or updated. The changes then go down the documents chain (SKILL.md principle 17); nothing goes back to the pre-BRD or the proposal. When nothing in chunks 00-13 changed, the version stays, and the handoff says `No change`.

### "Combine these into one BRD" (multiple source docs)

Treat as TRANSFORM, but the input is a set:

- Read all sources.
- Build a unified mental map of facts before writing.
- When sources conflict, flag the conflict in `[NEEDS CLARIFICATION: source A says X, source B says Y]` rather than silently picking one.

### Source is in a non-English language

Translate facts, preserve names. Flag in the handoff summary that translation occurred so the user can verify accuracy.

### Source is partially in scope (mixes BRD content with non-BRD content like email signatures, legal disclaimers, project plan Gantt rows)

Ignore non-BRD content silently. Surface a one-line note in the handoff: "Ignored N paragraphs that were not BRD-relevant (project plan timeline, email metadata)."

---

## When the detection is genuinely ambiguous

Ask exactly one question:

> Is this material **a source for a fresh BRD** (I'll author from it) or **an existing BRD I should reformat into your template** (I'll re-shape it)?

Do not guess silently when the answer materially changes the output.
