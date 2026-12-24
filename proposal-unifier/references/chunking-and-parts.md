# Chunking, review parts, resume and submission drafts

## Canonical structure

Start with the [proposal master](../assets/proposal-template-chunks/proposal-master.md) for links to the [numbered chunks](../assets/proposal-template-chunks/README.md) from the [v0.6 template](../assets/proposal-template.md). Setup creates the working master and a short README at the project root. Preserve the exact `# N.` and `## N.M` headings in their original order. Replace each guidance comment with the response and remove the comment. Use deeper headings for detail. Populate relevant table rows, adapting them to required forms or an equivalent clear presentation. Remove empty rows and unused tables. Keep a stable working structure while following the buyer's required final presentation.

Split long schedules by product or annex into lettered chunks immediately after their parent. For example, `20a-<slug>.md` begins with `# 20A. <Title>` and uses section ID `20A`. Its inner headings are free. Keep all of a numbered chapter's own subsections in that chapter.

## Default layout

Work under `<RFP>/proposal/` outside the translation folder.

```text
<RFP>/
  <source files>
  business-overview.md
  <RFP>-EN/                      only when some sources are not in English
  proposal/
    README.md                    short pointer to the master
    <slug>-proposal-master.md
    22-todo.md                   next actions for the presales team, outside every merge
    open-items.md                working register of questions for the buyer, outside every merge
    open-items-round-<N>-BUYER.md   buyer copy written by scripts/export_clarifications.py
    internal/
      manifest.json
      validation-results.json    written by scripts/validate_proposal.py
      source-register.md
      requirement-register.md
      product-requirements.md    optional long annex requirement rows
      evidence-register.md
      open-items.md
      decision-log.md
      review-checklist.md
      brd-handoff.md             only when requested or needed for a BRD
      <audience>-deck-outline.md   written by scripts/deck.py outline
    technical/
      chunks/
        01-cover-page-and-document-control.md
        ... every template section except 19 ...
        20-appendices-and-supporting-documents.md
        20a-<schedule>.md        optional lettered extensions
        21-declaration-and-proposal-acceptance.md
    financial/
      chunks/
        01-cover-page-and-document-control.md
        02-submission-letter-and-confidentiality.md
        19-financial-proposal-and-commercial-terms.md
        20-appendices-and-supporting-documents.md
        21-declaration-and-proposal-acceptance.md
    TECHNICAL-<slug>-v<X.Y>-MERGED.md   only after an explicit combine
    FINANCIAL-<slug>-v<X.Y>-MERGED.md   only after an explicit combine
    <AUDIENCE>-<slug>-v<X.Y>-SUBMISSION.md   only for a mapped submission draft
    <AUDIENCE>-<slug>-v<X.Y>-PREVIEW.md      internal only, archive outside this folder before release
    <AUDIENCE>-<slug>-v<X.Y>-DECK.pptx       only with `deck`, checked by scripts/deck.py
```

Keep each audience's Markdown directly in its `chunks/` folder and packaged proof in its own `attachments/` folder.

Keep internal records, cost inputs and working translations out of both submission manifests. Use relevant approved figures in a prescribed open-book form only where required. Use the [record schemas](records.md) for the master, section statuses, coverage, baseline and submission mapping. Link every existing section, even a Pending starter. List planned files as text until they exist.

## Audience mapping

| Sections | Technical draft | Financial draft |
| --- | --- | --- |
| 1, 2 | Technical identity, control and letter | Matching baseline and financial letter |
| 3 to 18 | Unpriced offer, methods, scope, quantities, evidence and evaluation guide | Reference the technical offer where appropriate |
| 19 | Excluded | Pricing and terms in the required format |
| 20 | Unpriced technical attachments. Keep 20.7 as `Not applicable: this technical volume excludes priced schedules.` | Financial forms, supporting schedules and guarantee evidence |
| 21 | Required technical declarations | Required financial declarations |

Tailor shared content to its audience. Retain every heading for that audience in canonical chunks and merged drafts. For an inapplicable item, use one line of the form `Not applicable: <tender-based reason>.` under its heading and remove any blank table. The reason must be settled. While it waits on an answer or on other drafting (`pending`, `once drafted`, `TBD`, `to be confirmed`, `will be confirmed`, `to follow`, `until ...`, `once the client confirms`, `depends on`, `will be added later`, `covered in the full proposal`, a next or later draft, or a question ID), draft the subsection with a clarification marker instead. A settled fact about who does the work, such as `hosting will be provided by the client`, is a reason. A stock word such as `N/A` is not a reason. The validator and `mark_not_applicable.py` reject both. When a whole section does not apply, mark its status `Not applicable` and account for its subsections too. `scripts/mark_not_applicable.py` does both for untouched template content. Leave signature fields blank unless genuine signed material was supplied.

In the submission copy, omit unused headings only where permitted. Preserve required negative responses, exceptions, qualifications and forms. Include 21.2 only if requested and keep commercial schedules out of technical files. Where one signed form fulfills sections 2 and 21, include it once and cross-reference it.

## Staged generation

Use `chunks` and `parts` by default. Apply the following stages only to the requested audiences.

| Part | Work produced | Review before continuing |
| --- | --- | --- |
| 1. Scope and evidence | Prepare sources, translations where needed, business overview, master and registers. Map pass/fail gates, scoring and evidence due dates for 18 before drafting. Plan the submission order, language and applicability. Draft technical 1, 2, 4, 5 and 16, starting with the problem framing in 4.1 to 4.3. Settle scope, exclusions, T0, support positions and dependencies now, because 10, 11 and 14 rely on them. | Problem statements, evidence and fact versus assumption labels, source authority, mandatory forms, engagement model, boundaries, ownership, scope activation and unanswered decisions. |
| 2. Technical and delivery response | Draft technical 6 to 15 and 17. Develop detailed schedules, tests and evidence references. Update 5, 16 and the response map as decisions settle. | Design choices, tradeoffs, parallel operations, capacity, schedule, service levels, cutover, acceptance criteria and evidence. |
| 3. Commercial response and consistency | Complete the requested financial sections. Finish technical 18, 20, 21 and write 3 last. Reconcile document control and the manifests. Complete the optional BRD handoff. | Approved inputs, unresolved deviations, attachment status, scoring coverage, audience separation and final references. |

Technical-only work keeps unpriced quantities, periods, staffing and service targets, and records dependencies that may affect later pricing. Never require prices for a technical-only draft, and do not wait for prices to finish it. For financial-only work, establish the source-backed scope, quantities and periods, then price them without drafting a technical volume. Record shortened stage coverage in the master.

At each checkpoint validate as set out in the [review sequence](review-and-clarification.md#review-sequence). Record the result, written sections, open decisions and next action, and refresh the [presales to-do](records.md#presales-to-do). In `parts` pause after each applicable part for explicit continuation. In `whole` omit routine pauses and keep material unresolved items visible. Continuation never approves assumptions or commitments, and silence or permission to continue confers no approval. For a reviewer read of the work so far, write a [preview](scripts-and-checks.md#merge_proposalpy) of drafted sections.

## Optional BRD handoff

When `brd-handoff`, a request for BRD input or a confirmed need for a BRD calls for it, set `brd_handoff` to `true` and complete [the handoff template](../assets/internal/brd-handoff.md) as `proposal/internal/brd-handoff.md`. Otherwise skip it. An unconfirmed possibility of a future BRD does not activate the option. When the source is already a BRD, follow [SoW and BRD input](sow-and-brd-input.md#brd-handoff). For a standalone handoff from an existing proposal, use the available baseline and sources without regenerating or repricing client files. Link the handoff from the internal master only. Never add it as a numbered or lettered proposal chapter, a client attachment or an entry in either audience list or submission mapping. Even with `combined`, keep the handoff in its own internal file and omit its text, links and contents entries from every combined draft and submission.

Use the governing source, scope authorization, business outcomes, user journeys, acceptance conditions and open decisions. Distinguish tender obligations, proposals, awarded scope and activated work orders. Carry the PRB problems with their personas, limitations, root causes, impact, evidence, consequences of inaction, related objectives, assumptions and questions. Preserve requirement IDs, personas, user-visible flows, exceptions, business rules, acceptance, service measures and unresolved questions. Separate proposed designs from verbatim technical mandates, and park those mandates in the BRD appendix input for the SDD. Exclude pricing and internal costing. Keep its level-two headings in order. Remove author guidance and replace prompts with sourced facts, linked decisions or precise open questions. Mark unknowns with their sources and owners. Register question and finding IDs in the internal records. Update the handoff when its baseline, scope or affected decisions change, and reconcile it as set out in [BRD reconciliation](manifest.md#brd-reconciliation). Give the BRD author this file and its source references. Only the blank template belongs in the author pack, as `templates/chunks/brd-handoff.md`. A handoff does not trigger BRD generation or create a client approval. Generating a BRD is separate work.

## Resume and update

For an existing merge, reformat, resumption or targeted change, first read the master, manifest, prior decisions, applicable and changed sources and affected chunks. Reuse current work, and retain stable IDs and prior decisions. Restrict changes to the request and its dependencies. Revisit scope, solution, schedule, team, SLA, acceptance, compliance, handoff and pricing only where changes affect them. Maintain one shared proposal baseline. Increment it once per substantive revision and retain it for pure formatting. Flag the other audience as stale when shared commitments change until reconciled.

Inspect legacy projects before running current tools. A v0.1 draft may live under a translation folder, use an older manifest location or store entries as paths or arrays. A v0.2 draft may still use the earlier chapter 8 name and 98 subsections. A v0.3 draft lacks 4.2 and uses the old 3.1 name; follow the v0.4 upgrade steps below and then the v0.5 steps. A v0.4 draft lacks the delivery boundary tables; follow the v0.5 steps. Read the recorded skill version separately from the bid's own version. For the v0.3 to v0.4 and v0.4 to v0.5 upgrades below, do not migrate automatically, and never touch historical submissions. Upgrade only on request, on a copy, and record the decision in the master. For a requested upgrade, work on a copy, map the old records to [the current schema](records.md), preserve source IDs, approvals, original versions, links and evidence, and reconcile changed headings with the master. Review 9.5, 9.6, 10.7, 10.8, 12, 18.2 and 18.4 explicitly. Recheck reporting versus AI and restore valid references after moving files. Never mark missing content complete by changing a version label.

### v0.7 drafts under v0.8

v0.8 keeps the v0.6 template and adds the [presales to-do](records.md#presales-to-do). A draft stays valid while its manifest keeps `skill_version` `"0.7"`. To move it to v0.8, on request:

1. Copy the [blank to-do](../assets/22-todo.md) to `22-todo.md` beside the master and link it from the master. Fill in the project, version and dates, and add an action for each open item. Without a financial proposal, set step 5 to `Not applicable` with the reason.
2. Replace company names in the master with `{client}` and `{service-provider}`.
3. Set `skill_version` to `"0.8"` and validate.

### v0.5 and v0.6 drafts under v0.7

v0.7 brings the v0.6 template. A draft on the v0.5 template validates unchanged while its manifest keeps `skill_version` `"0.5"` or `"0.6"`: the validator accepts its former headings and its 10.4 table without categories. To move a draft to the v0.6 template, on request and on a copy:

1. Rename `## 1.2 Bidder and Contact Information` to `## 1.2 Service Provider and Contact Information`, `## 10.4 Governance and Decision Rights` to `## 10.4 Governance and Responsibility Matrix`, and `## 21.1 Bidder Declaration and Authorized Signature` to `## 21.1 Service Provider Declaration and Authorized Signature`. Add the line `**Tag:** Decision Rights` under the 10.4 heading. Update anchors, submission mappings and references to these headings.
2. Add the Category column to the 10.4 table and arrange the rows by category, following the [template](../assets/proposal-template.md). Keep every agreed duty. Split "Support and warranty" and "Release and cutover" into their separate rows, and ask for a duty that no source settles.
3. Add `service_provider` to the manifest with the name, and set `skill_version` to `"0.7"`, or follow the v0.8 steps above as well. Then validate and merge again.

The v0.5 template came with skill versions 0.5 and 0.6. A manifest without `input` counts as `from-rfp`. To record a statement of work or BRD as the source, add `"input": "from-sow"` to the manifest on a copy.

### Upgrade an existing proposal from v0.4 to the v0.5 template

Start from a complete v0.4 draft. For a v0.3 draft, finish the v0.4 steps first. For a financial-only draft, start at step 7.

1. Rename `## 5.2 Scope by Product, Platform, or Service` to `## 5.2 In Scope and Out of Scope`. Arrange its content in the in-scope table. Move the exclusions from 16.3 into the out-of-scope table with the boundary and who covers each item.
2. Rename `## 16.3 Out-of-Scope Items and Qualifications` to `## 16.3 Qualifications`. Keep only the qualifications and positions. Reference 5.2 for exclusions.
3. Add the responsibility matrix in 10.4 from duties already agreed in the draft. Replace an existing RACI or duties table instead of keeping both. Carry over each duty and who is accountable for it. Keep the forums and escalation rules.
4. Define T0 in 11.1 and express later dates as T0 plus a duration. Ask the bid owner when no source sets the trigger.
5. Add the support table in 14.1. Ask for each position that no source or decision settles. Never infer that support is included or excluded.
6. Turn 16.2 into the dependency table. Give each row an owner, a needed-by date, the affected T0 or milestone and how far the dates move. The default is day for day.
7. Update headings, anchors such as `#163-out-of-scope-items-and-qualifications`, register homes, submission mappings and in-text references. Set `skill_version` to `"0.6"` only after these steps, then run the validator and any merge again. The validator rejects older manifests so that an unmigrated draft cannot pass as current.
8. If the proposal has Word or PowerPoint versions, rebuild them from the updated chunks under the new baseline name. List sections and subsections in the Word contents and take page numbers from Word. Update version labels, slide cards, open questions and page references. Compare the text with the chunks and check the pages by eye. Keep the earlier files with the earlier baseline.

A v0.5 draft created before 2026-12-17 may keep all questions in `internal/open-items.md`. On request, copy the [blank register](../assets/open-items.md) to `open-items.md`, move the questions for the buyer there under the same IDs and link it from the master. The validator checks the file only when it exists. Once it exists, each moved row's markers must repeat its description.

### Optional: remove repeats from a v0.5 draft started before 15 December 2026

Earlier v0.5 drafts asked for some facts twice. They remain valid. On request, work on a copy and give each fact one home.

1. Move the calculation, source and frequency from 13.5 into the 4.3 table. Keep the more precise value where they differ and ask if both are plausible. Leave review dates and decisions in 13.5.
2. In 5.3 replace the pass condition and evidence columns with the acceptance check ID. First confirm that 13.2 holds the same condition and record, and add a check for any output that has none. In 13.2 put the check ID and name in the first column and the requirement and deliverable in the second. The earlier column order remains valid.
3. In 6.6 keep the target and design response. Move the test, owner and evidence to 13.2 and live service levels to 14.3.
4. Compare the figures and IDs before and after, then run the validator.

### Earlier step: upgrade a v0.3 draft to v0.4

1. In technical chunk 3 rename `## 3.1 Client Need and Intended Outcomes` to `## 3.1 Business Problem and Intended Outcomes`. Rewrite it as a short executive summary of the business problem, who is affected, why it matters and the intended outcomes.
2. In technical chunk 4 renumber in place, from the bottom up: `4.4 Key Requirements and Constraints` becomes 4.5, `4.3 Stakeholders and Beneficiaries` becomes 4.4 and `4.2 Objectives and Success Measures` becomes 4.3. Then insert `## 4.2 Problem Statement and Business Impact` after 4.1 from the current [chunk](../assets/proposal-template-chunks/04-understanding-of-the-project-and-requirements.md).
3. Draft 4.2 from the sources. Move problem content previously placed in 4.1 or 3.1 rather than duplicating it. Add `OBJ-NNN` IDs and a problems-addressed column to the 4.3 table and the problem and objective column to the 6.2 table. Cite each in-scope PRB where the solution addresses it.
4. Update every reference to the old numbering: requirement register homes (`technical:4.2` becomes `technical:4.3`, `4.3` becomes `4.4`, `4.4` becomes `4.5`), heading anchors such as `#42-objectives-and-success-measures`, `submission_order` headings and omissions, in-text section references, and the master.
5. Add the outcome measurement plan to the 4.3 table and the review dates to 13.5 for technical work. If a BRD handoff exists, carry the verified content into the current [handoff template](../assets/internal/brd-handoff.md). Include the problem and objective links and review all five checks. Recheck the register columns and source hashes in [Refresh existing drafts](#refresh-existing-drafts).
6. Continue with the v0.5 steps above before changing `skill_version`.

## Refresh existing drafts

Use a working copy and preserve submitted versions. If a legacy manifest is at the project root, or its audience lists contain file paths or arrays, create a fresh candidate manifest in an empty sibling folder using `init_proposal.py`. Reconcile the original work section by section and restore each schedule in order. Do not mark migrated sections reviewed until the content and evidence have been checked.

- Keep 21 chapters and 103 subsections. Add the measurement plan to 4.3 and update the links between 4.2, 4.3, 6.2, 5.3 and 13.2. Add register columns 11 and 12, and check columns 5, 6 and 10, as described in [records](records.md#requirement-register).
- Recheck each listed file before recording its SHA-256. Copy the current handoff checklist only when requested and reconcile the current baseline, scope and authority.
- Archive old previews outside the proposal root. Regenerate requested merges and buyer drafts. Re-run draft and release checks. A legacy project can be readable while its evidence and links still need migration.

## Canonical combination and mapped submission

1. Use the requested audience only, and only the manifest to merge sections. Verify project, baseline, included chunks and open items. Fix missing files and pending sections selected for inclusion.
2. For a combined draft run `python scripts/merge_proposal.py <RFP>/proposal --audience technical`, substituting `financial` or `both` when requested. Keep source chunks intact.
3. For a client-formatted draft or a required response order, use a separate submission mapping and preserve the working chapters. Markdown is the default. Record any required Word, PDF, Excel, portal, language or signature work still outstanding. Prepare the audience's `submission_order` from the buyer's instructions using [records.md](records.md). Include translated headings where needed, grouping and explicit omissions with reasons. Run the same command with `--submission` for `*-SUBMISSION.md`. Confirm translated prose, official forms, attachment placement and required final formats separately.
4. Check the actual order, contents list, omissions, in-text references, evidence, links, quantities and language after either operation. Correct the underlying chunks or mapping, regenerate and validate. Record the output in the master. Follow the [release review](review-and-clarification.md) before claiming readiness.

An explicit draft merge may contain unanswered markers. Retain `Draft` status. For re-chunking, use the canonical manifest and combined draft, preserving substance and pricing. A submission that grouped or omitted material cannot restore the original chapters by itself.
