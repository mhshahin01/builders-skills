# Statement of work and BRD input (`from-sow`)

Use `from-sow` when there is no tender package and the client, or the service provider's product owner for its own product, supplies a drafted requirements statement of work (SoW) or a Business Requirements Document (BRD), as one combined file or as chunk files. A Solution Design Document (SDD) may come with the BRD, as the source of the technical solution. The template, records, IDs, validator, merge and release checks are the same as for `from-rfp`. This page covers only what differs.

## Set up

```sh
python scripts/init_proposal.py "<project>/proposal" --type technical --input from-sow --project "<name>" --client "<client>" --tender-ref "<SoW or BRD reference and version>" --source "<SoW file>" --source "<BRD folder or combined BRD file>" --source "<SDD folder or combined SDD file>"
```

- A folder source registers each file as its own `SRC-NNN` ([init_proposal.py](scripts-and-checks.md#init_proposalpy)). A combined BRD is one source.
- Keep `<project>/proposal/` beside the sources. Read `<RFP>/proposal` elsewhere in this skill as this same folder. When a source is not in English, translate it as in [intake](intake-and-translation.md), sections 1 to 4. Always write `business-overview.md` from the SoW or BRD (section 5).
- In the source register give the author in Issuer/role and the approval state in Authority status: approved by the client, client draft, or written by the service provider. A BRD written by the service provider becomes a client requirement only once the client accepts it; say so. An SDD is the design, not a client requirement, unless it names the client as its approver. Mark a navigation file, such as a BRD master index, `Navigation only` in the use column.

## Authority

A SoW or BRD rarely states precedence. When the SoW and the BRD disagree, or one source disagrees with itself, ask the bid owner which governs, record the answer in the decision log and summarise it above the source register table. In the requirement register, `Mandatory` means part of the firm offer. Give optional or later-phase items their phase.

## Requirements

Split compound clauses into checkable obligations as for a tender. Keep the original ID with its source in register column 2, for example `SRC-007 In Scope, SCOPE-01`, `SRC-012 UC-03` or `SRC-009 NFR-04`. In client text and problem evidence, cite a BRD by its chunk or section number, such as `BRD section 01, Background and Context` or `BRD chunk 04, Scope`; a heading without a number fails the validator. Cite an SDD the same way. Take outcome measures, baselines and targets only from the source; raise a question for each missing one.

## Map to the template

| Source part | Proposal home |
| --- | --- |
| SoW background and objectives | 3.1, 4.1, 4.2, 4.3 |
| SoW scope and exclusions | 5.1, 5.2 |
| SoW deliverables and quantities | 5.3, 5.5 |
| SoW start trigger and milestones | 11.1, 11.3 |
| SoW roles and client duties | 10.4, 16.2 |
| SoW acceptance and review periods | 5.4, 13.2 |
| SoW support and warranty | 14.1, 14.3 |
| SoW assumptions | 16.1, 16.3 |
| SoW payment terms and rates | 19, financial proposal only |
| BRD, every chunk | [Proposal and BRD mapping](../proposal-and-brd-mapping.md), section "BRD to proposal" |
| SDD, every chunk | [Proposal and SDD mapping](../proposal-and-sdd-mapping.md) |

A row may feed only part of a section file. Then draft the whole file, with a clarification marker in each subsection that has no input. A file that no row feeds stays `Pending` until the bid owner gives its content.

## Parts with no tender equivalent

- **Submission rules.** Ask the bid owner for the required format, language, forms and deadline. Record them as a decision.
- **Evaluation.** When the client publishes no criteria, write `No evaluation criteria published` in 18.4 and order the evaluator guide by the SoW or BRD structure. Never invent weights.
- **Forms.** Use the client's order form or contract template in 2 and 21 when supplied. Otherwise ask the bid owner, then draft a cover letter or mark the subsection `Not applicable: <reason>`.
- **Section 18** maps every SoW or BRD obligation exactly as it maps tender clauses.

## Questions

Route each question by who can answer it.

| Who answers | Register | Example |
| --- | --- | --- |
| Client owner of the SoW or BRD: the buyer, or the client's own product owner | Root `open-items.md`, sent through the buyer copy | What monthly application volume should the 4.3 baseline use? |
| Bid owner: the person who runs this bid for the service provider | `internal/open-items.md`, then the decision log | Whether to offer the BRD's later-phase items as options in 5.2 |
| Service provider's product owner, when the service provider wrote the BRD for its own product | `internal/open-items.md` | Does the current product release already provide the BRD 08 integration? |

Record the channel in Sent, for example `Round 1, 2026-12-18, email to the client's product owner`. An answer in numbered meeting minutes is a valid answer source.

## BRD handoff

With a BRD source, do not add `brd-handoff`: the BRD already exists. Record what the BRD should change as internal open items for its owner. With a SoW alone, `brd-handoff` works as for `from-rfp`.
