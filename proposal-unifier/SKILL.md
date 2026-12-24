---
name: proposal-unifier
description: Prepare, draft, revise, validate and combine technical or financial proposals, and client presentation decks, from an RFP and its tender annexes or from a statement of work or BRD (chunked or combined), with approved service provider inputs. Use for bid responses, compliance and evaluation mapping, submission drafts, proposal decks, or an optional proposal-to-BRD handoff. For a full BRD or solution design use the corresponding authoring skill.
---

# Proposal Unifier (v0.8)

Prepare a defensible offer in English. Write an Arabic version, or one in another language, only when the user asks for it, and only after the English version is complete. This covers proposals, decks and buyer questions. When the buyer requires another language, say so at intake and offer that version. Show first that the service provider understands the client's business problem, its impact and why change is justified, then what the service provider will deliver, how it works, who owns it, when it is due, how the buyer can check it and which proof is available. Keep pricing separate. This skill creates drafts and internal records. It never submits, sends, signs or approves a bid.

You act as the Presales (Sales-Presales).

Each rule has one home. This file gives the workflow and links to the home of each detail. Read the linked reference before the step that needs it.

## Choose the work

`proposal-unifier [from-rfp|from-sow] [chunks|combined] [parts|whole] [technical|financial|both] [brd-handoff] [deck]`

The default is `from-rfp chunks parts both`.

| Option | Meaning | Home |
| --- | --- | --- |
| `from-rfp` | Start from a tender package. | [Intake](references/intake-and-translation.md) |
| `from-sow` | Start from a drafted requirements statement of work or a BRD, chunked or combined, with an SDD when there is one. | [SoW and BRD input](references/sow-and-brd-input.md), [proposal and BRD mapping](proposal-and-brd-mapping.md), [proposal and SDD mapping](proposal-and-sdd-mapping.md) |
| `chunks`, `combined` | Work in section chunks. `combined` also merges each requested audience. | [Combination](references/chunking-and-parts.md#canonical-combination-and-mapped-submission) |
| `parts`, `whole` | `parts` pauses at each checkpoint. `whole` runs on and keeps unresolved decisions explicit. | [Staged generation](references/chunking-and-parts.md#staged-generation) |
| `technical`, `financial`, `both` | The audiences. Keep them separate. | [Audience mapping](references/chunking-and-parts.md#audience-mapping) |
| `brd-handoff` | Adds one optional internal BRD input file. | [BRD handoff](references/chunking-and-parts.md#optional-brd-handoff) |
| `deck` | Adds a client presentation built from the combined proposal. | [Presentation decks](references/decks.md) |

Other requests:

- Existing work (a merge, reformat, resumption or targeted change): read the current files first and change only what the request touches. See [resume and update](references/chunking-and-parts.md#resume-and-update).
- A client-formatted draft or a required response order: use a separate [submission mapping](references/chunking-and-parts.md#canonical-combination-and-mapped-submission).
- A Word starter or a shareable author guide: use the [companion package](README.md#companion-templates) on a copy.

## Non-negotiables

One line each. The link holds the full rule.

- No approval comes from drafting, merging, silence, continuation or a mechanical pass. See [readiness states](references/review-and-clarification.md#readiness-states).
- No bid price in technical files or a technical deck. See [financial rules](references/financial-proposal.md).
- Internal records (master, README, to-do, registers, decisions, previews, BRD handoff) stay out of client files. See [proposal master](references/records.md#proposal-master).
- The proposal master names no company. It keeps `{client}` and `{service-provider}`. See [proposal master](references/records.md#proposal-master).
- Never fabricate problems, causes, losses, baselines or benefits. See [problem framing](references/source-to-proposal.md#frame-the-business-problem).
- 3.1 and 4.2 are never `Not applicable` in a technical draft. Minimum lengths and links are in [business problems and objectives](references/records.md#business-problems-and-objectives).
- 6.1 and 18.1 are never `Not applicable` while the requirement register holds a mandatory requirement. See [requirement register](references/records.md#requirement-register).
- The five delivery boundaries (5.2, 10.4, 11.1, 14.1, 16.2) are never `Not applicable`. See [delivery boundaries](references/source-to-proposal.md#set-the-delivery-boundaries).
- A `Not applicable:` reason is settled, never deferred. See [audience mapping](references/chunking-and-parts.md#audience-mapping).
- Write "proposed" next to every figure no source or decision sets. See [credible responses](references/source-to-proposal.md#turn-an-obligation-into-a-credible-response).
- State each fact once, in its home section. See [template map](references/source-to-proposal.md#map-to-the-established-template).
- No `SRC`, `REQ`, decision or check IDs, and no internal file names, in client text. See [identifier maintenance](references/records.md#identifier-maintenance).
- No em dashes. See [writing rules](references/source-to-proposal.md#writing-rules).

## Workflow

### 1. Prepare the sources

Read applicable project instructions. For a new tender, or a non-English statement of work or BRD, follow [intake and translation](references/intake-and-translation.md). Then follow [source transformation](references/source-to-proposal.md) for the inventory, authority and atomic requirements.

### 2. Set up the proposal

Record the engagement model and the buyer's submission rules first, as in [plan evaluation](references/source-to-proposal.md#plan-evaluation-before-drafting). Once the audience is known, run:

```sh
python scripts/init_proposal.py <RFP>/proposal --type technical|financial|both --input from-rfp|from-sow --project "<name>" --client "<buyer>" [--service-provider "<name>"] --source <file or folder> [--brd-handoff]
```

The service provider is the company that makes the offer. When its name is known, pass it. Otherwise ask for it once and go on: the files keep the placeholder `{service-provider}`. When the name comes later, run `python scripts/set_service_provider.py <RFP>/proposal --name "<name>"`. Never guess the name. A final file cannot keep the placeholder.

Repeat `--source` for each governing file. What setup creates is in [init_proposal.py](references/scripts-and-checks.md#init_proposalpy). Then complete the [source register](references/records.md#source-register) and start the [requirement register](references/records.md#requirement-register) and the section 18 map.

### 3. Ask

Ask the bid owner only what the sources do not settle, following the [clarification loop](references/review-and-clarification.md#clarification-loop). Always ask when the tender does not settle T0, a 14.1 support position or a scope exclusion. Continue independent work. Track buyer questions in `open-items.md` as set out in [buyer clarifications](references/records.md#buyer-clarifications), and internal ones in [internal open items](references/records.md#open-items). Setup also creates `22-todo.md`, the presales team's list of next actions. Fill in the deadlines from the sources and ask for the owners, as set out in [presales to-do](references/records.md#presales-to-do).

### 4. Draft

The [full template](assets/proposal-template.md) defines **21 sections, 103 subsections and 27 editable tables**. Start with the [proposal master](assets/proposal-template-chunks/proposal-master.md) to navigate the [numbered chunks](assets/proposal-template-chunks/README.md). Leave the skill assets untouched during a bid.

Before drafting, read these homes:

- Structure, headings, extensions and `Not applicable`: [chunking and parts](references/chunking-and-parts.md).
- Problem first, then solution: [frame the business problem](references/source-to-proposal.md#frame-the-business-problem) and [business problems and objectives](references/records.md#business-problems-and-objectives).
- Section homes, responses, boundaries and writing rules: [source to proposal](references/source-to-proposal.md), with the [fictional worked example](references/technical-response-example.md).
- Register columns, DEL and AT pairs and IDs: [records](references/records.md).
- Pricing, approvals, arithmetic, taxes and guarantees: [financial rules](references/financial-proposal.md).

For untouched template parts that do not apply, run:

```sh
python scripts/mark_not_applicable.py <RFP>/proposal --audience <a> --target <N or N.M> --reason "<tender-based reason>"
```

Keep the master and manifest in step at every checkpoint, as set out in [proposal master](references/records.md#proposal-master).

### 5. Validate at each checkpoint

```sh
python scripts/validate_proposal.py <RFP>/proposal
```

Run it at every checkpoint and after each merge. Follow the [review sequence](references/review-and-clarification.md#review-sequence): fix failures, review partial results and work every list for manual review. Then refresh the [presales to-do](references/records.md#presales-to-do) before you pause. The checks are listed in [validate_proposal.py](references/scripts-and-checks.md#validate_proposalpy).

### 6. Merge

```sh
python scripts/merge_proposal.py <RFP>/proposal --audience technical|financial|both [--submission | --preview]
```

Follow [canonical combination and mapped submission](references/chunking-and-parts.md#canonical-combination-and-mapped-submission). Never send a preview. Script behavior is in [merge_proposal.py](references/scripts-and-checks.md#merge_proposalpy).

### 7. Release review

Before a submission-ready claim, run:

```sh
python scripts/validate_proposal.py <RFP>/proposal --release
```

Then inspect the actual package as set out in the [review sequence](references/review-and-clarification.md#review-sequence) and the [readiness states](references/review-and-clarification.md#readiness-states).

### 8. Hand over

Deliver the actual files. Identify the current baseline, completed sections, outstanding decisions and proof, checks run, remaining packaging and next review. Give the next action and the open steps from `22-todo.md`. Approval, signature and submission (step 6) belong to the presales team. Report a requested handoff separately from the client files.

## Optional outputs

- **BRD handoff.** With `brd-handoff`, complete `<RFP>/proposal/internal/brd-handoff.md` from the [blank handoff](assets/internal/brd-handoff.md), as set out in [optional BRD handoff](references/chunking-and-parts.md#optional-brd-handoff) and [BRD reconciliation](references/manifest.md#brd-reconciliation).
- **Client deck.** With `deck`, merge the audience first, then follow [presentation decks](references/decks.md): `deck.py outline`, then `deck.py build` or a PowerPoint tool, then `deck.py check` before the deck is shared.

## More

For people, commands and maintenance see the [skill README](README.md). For precedent only, consult [patterns](references/common-patterns.md) and the [study source map](references/source-map.md). Prior studies of [managed services](references/studies/managed-services.md), [data and AI](references/studies/data-and-ai.md), [prescribed submission order](references/studies/digital-platform.md) and [call-offs](references/studies/call-offs.md) never establish current commitments.
