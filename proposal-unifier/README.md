# proposal-unifier

Version 0.6 (2026-12-17). The proposal template is still v0.5. Use [SKILL.md](SKILL.md) for tender or statement-of-work preparation, proposal drafting, review and handover. Work in UTF-8 Markdown with separate technical and financial files. The Python scripts use the standard library.

## Invocation

```text
proposal-unifier [from-rfp|from-sow] [chunks|combined] [parts|whole] [technical|financial|both] [brd-handoff] [deck]
```

| Request | Behavior |
| --- | --- |
| No options | `from-rfp chunks parts both`. Draft in three review stages and keep both audiences separate. |
| `from-sow` | Start from a drafted requirements statement of work or a BRD, as one file or a folder of chunks. See [SoW and BRD input](references/sow-and-brd-input.md). |
| `deck` | After the merge, plan and check a client deck in a supplied sample design or the anonymized default template. See [presentation decks](references/decks.md). |
| `whole technical brd-handoff` | Prepare a technical draft and an internal BRD input in one run. Leave unresolved commitments explicit. |
| `financial` | Reuse the approved scope baseline and prepare only the financial response. |
| `combined` | Draft or reuse chunks, then merge each requested audience in canonical order. |
| `combined whole technical brd-handoff` | Create a combined technical proposal and a separate `proposal/internal/brd-handoff.md`. The handoff stays outside the proposal and its contents list. |
| Client-specific order or language | Prepare the buyer-specific mapping and create a separate Markdown draft with `--submission`. Check the actual body language, references, forms and file formats before release. |
| BRD handoff from an existing proposal | Use its baseline and sources. Write the internal handoff, preserve client files and skip new proposal work. |

## Template and scope

The [full template](assets/proposal-template.md) defines 21 sections, 103 subsections and 27 editable tables. Technical drafts establish the business problem (3.1, 4.2) before the solution and trace each `PRB-NNN` problem to an `OBJ-NNN` objective and the solution sections. Open the [proposal master](assets/proposal-template-chunks/proposal-master.md) to navigate the [numbered chunks](assets/proposal-template-chunks/README.md), see their dependencies and track review progress. Use a reasoned `Not applicable: <reason>.` under each unused working heading. Remove instructions and blank starter rows. Keep a stable working structure while following the buyer's required final presentation.

| Audience | Planned chapters | Boundaries |
| --- | --- | --- |
| Technical | 1 through 18, 20, 21 | Unpriced quantities and evidence only. Chapter 19 is absent. Technical 20.7 contains one reasoned non-applicability line in working drafts. |
| Financial | 1, 2, 19, 20, 21 | Priced documents and commercial terms. Use the buyer's prescribed forms and reconcile to the technical scope. |
| Internal | No submission chapter | Master, sources, decisions, evidence, findings and optional [BRD handoff](assets/internal/brd-handoff.md). |

The [staged workflow](references/chunking-and-parts.md) defines folder layout, audience selection, extensions, checkpoints and resume behavior. Under `<RFP>/proposal/` keep each audience's Markdown directly in its `chunks/` folder and packaged proof in its own `attachments/` folder. Keep the [manifest and registers](references/records.md) under `internal/`. The [worked example](references/technical-response-example.md) illustrates the expected level of detail.

## Proposal sections (chunks)

Every proposal uses the same 21 sections, one chunk file each, in this order; a combined draft merges them in the same order. Audience: **T** technical volume, **F** financial volume (section 19 is financial only; in a technical volume 20.7 holds one `Not applicable:` line). **Bold** subsections carry draft or release checks in `validate_proposal.py` (see [Commands](#commands)). The [proposal master](assets/proposal-template-chunks/proposal-master.md) tracks each section's status and dependencies.

| # | Section (chunk) | Audience | Subsections |
| --- | --- | --- | --- |
| 01 | [Cover Page and Document Control](assets/proposal-template-chunks/01-cover-page-and-document-control.md) | T, F | 1.1 Proposal Identification · 1.2 Bidder and Contact Information · 1.3 Version and Revision Record · 1.4 Table of Contents |
| 02 | [Submission Letter and Confidentiality](assets/proposal-template-chunks/02-submission-letter-and-confidentiality.md) | T, F | 2.1 Proposal Submission Letter · 2.2 Legal Disclaimer and Confidentiality |
| 03 | [Executive Summary](assets/proposal-template-chunks/03-executive-summary.md) | T | **3.1 Business Problem and Intended Outcomes** · 3.2 Proposed Solution and Delivery Model · 3.3 Value Proposition and Relevant Strengths |
| 04 | [Understanding of the Project and Requirements](assets/proposal-template-chunks/04-understanding-of-the-project-and-requirements.md) | T | 4.1 Business Context and Current State · **4.2 Problem Statement and Business Impact** · **4.3 Objectives and Success Measures** · 4.4 Stakeholders and Beneficiaries · 4.5 Key Requirements and Constraints |
| 05 | [Scope of Work and Deliverables](assets/proposal-template-chunks/05-scope-of-work-and-deliverables.md) | T | 5.1 Included Services and Workstreams · **5.2 In Scope and Out of Scope** · **5.3 Deliverable Register** · 5.4 Deliverable Acceptance and Approval · 5.5 Bill of Quantities and Scope Mapping |
| 06 | [Proposed Solution and Technical Architecture](assets/proposal-template-chunks/06-proposed-solution-and-technical-architecture.md) | T | 6.1 Solution Overview and Design Principles · 6.2 Functional Components and User Journeys · 6.3 Logical Architecture · 6.4 Technology Stack and Product Selection · 6.5 Hosting, Environments, and Deployment · 6.6 Nonfunctional Requirements · 6.7 User Experience and Accessibility |
| 07 | [Data Management and Integrations](assets/proposal-template-chunks/07-data-management-and-integrations.md) | T | 7.1 Data Sources and Ownership · 7.2 Data Processing, Storage, and Governance · 7.3 Integration Scope and Controls · 7.4 Migration and Reconciliation |
| 08 | [Reporting, Analytics and AI](assets/proposal-template-chunks/08-reporting-analytics-and-ai.md) | T | 8.1 Reporting and Analytics Use Cases · 8.2 AI Models, Language Coverage and Evaluation · 8.3 Dashboards, Reports, and Decision Support · 8.4 AI Governance and Model Operations |
| 09 | [Cybersecurity, Privacy, and Regulatory Compliance](assets/proposal-template-chunks/09-cybersecurity-privacy-and-regulatory-compliance.md) | T | 9.1 Applicable Standards and Client Policies · 9.2 Identity, Access, and Data Protection · 9.3 Secure Development and Security Assurance · 9.4 Environment Security and Auditability · 9.5 Personnel Security and Confidentiality · 9.6 Privacy Operations and Data Disposal |
| 10 | [Delivery Methodology and Project Governance](assets/proposal-template-chunks/10-delivery-methodology-and-project-governance.md) | T | 10.1 Mobilization and Initial Transition · 10.2 Delivery Phases and Approval Gates · 10.3 Development and Release Lifecycle · **10.4 Governance and Decision Rights** · 10.5 Communication and Progress Reporting · 10.6 Change and Configuration Management · 10.7 Work Orders and Scope Activation · 10.8 Cutover, Stabilization and Service Transition |
| 11 | [Project Timeline and Milestones](assets/proposal-template-chunks/11-project-timeline-and-milestones.md) | T | **11.1 Duration, Start Trigger, and Planning Basis** · 11.2 Phased Schedule and Dependencies · 11.3 Milestones and Client Approvals · 11.4 Schedule Control and Closure |
| 12 | [Proposed Team and Resource Management](assets/proposal-template-chunks/12-proposed-team-and-resource-management.md) | T | 12.1 Delivery Organization and Locations · 12.2 Role Coverage and Qualifications · 12.3 Staffing and Capacity Plan · 12.4 Recruitment, Call-Off, and Candidate Approval · 12.5 Onboarding and Working Arrangements · 12.6 Performance, Retention, and Replacement · 12.7 Team Profiles and Supporting CVs |
| 13 | [Quality Assurance, Testing, and Acceptance](assets/proposal-template-chunks/13-quality-assurance-testing-and-acceptance.md) | T | 13.1 Quality Management and Responsibilities · **13.2 Verification and Test Coverage** · 13.3 Test Execution and Defect Management · 13.4 User Acceptance and Release Readiness · **13.5 Quality Evidence and Reporting** |
| 14 | [Operations, Maintenance, Support, and Service Levels](assets/proposal-template-chunks/14-operations-maintenance-support-and-service-levels.md) | T | **14.1 Service Scope and Support Boundaries** · 14.2 Service Desk and Ticket Lifecycle · 14.3 Service-Level Agreement · 14.4 Escalation and Major Incident Management · 14.5 Monitoring, Maintenance, and Recovery · 14.6 Service Reporting and Continuous Improvement |
| 15 | [Training, Knowledge Transfer, and Handover](assets/proposal-template-chunks/15-training-knowledge-transfer-and-handover.md) | T | 15.1 Training Audiences and Plan · 15.2 Technical and Operational Knowledge Transfer · 15.3 Adoption and Organizational Change · 15.4 Documentation, Ownership Transfer, and Exit |
| 16 | [Assumptions, Dependencies, Exclusions, and Risks](assets/proposal-template-chunks/16-assumptions-dependencies-exclusions-and-risks.md) | T | 16.1 Proposal Assumptions · **16.2 Client Responsibilities and External Dependencies** · 16.3 Qualifications · 16.4 Risk and Issue Register |
| 17 | [Company Profile, Relevant Experience, and Partnerships](assets/proposal-template-chunks/17-company-profile-relevant-experience-and-partnerships.md) | T | 17.1 Company Overview and Delivery Capabilities · 17.2 Relevant Projects and Case Studies · 17.3 Project Values, References, and Completion Evidence · 17.4 Technology Partnerships and Authorizations · 17.5 Facilities and Delivery Readiness |
| 18 | [Requirement Compliance and Response Matrix](assets/proposal-template-chunks/18-requirement-compliance-and-response-matrix.md) | T | **18.1 Requirement-by-Requirement Response** · 18.2 Deviations and Clarifications · 18.3 Submission Evidence Register · 18.4 Evaluation Criteria and Evidence Guide |
| 19 | [Financial Proposal and Commercial Terms](assets/proposal-template-chunks/19-financial-proposal-and-commercial-terms.md) | F | 19.1 Financial Introduction and Offer Basis · 19.2 Pricing Methodology · 19.3 Priced Bill of Quantities or Rate Card · 19.4 Price Summary and Taxes · 19.5 Payment Terms and Invoice Evidence · 19.6 Commercial Assumptions and Price Adjustments · 19.7 Offer Validity, Guarantees, and Other Terms |
| 20 | [Appendices and Supporting Documents](assets/proposal-template-chunks/20-appendices-and-supporting-documents.md) | T, F | 20.1 Glossary and Acronyms · 20.2 Detailed Team CVs and Role Profiles · 20.3 Corporate and Statutory Documents · 20.4 Project References and Partner Evidence · 20.5 Detailed Technical and Operational Schedules · 20.6 Tender Forms and Declarations · 20.7 Commercial Supporting Schedules |
| 21 | [Declaration and Proposal Acceptance](assets/proposal-template-chunks/21-declaration-and-proposal-acceptance.md) | T, F | 21.1 Bidder Declaration and Authorized Signature · 21.2 Client Acceptance |

## Companion templates

For external authors, look for `proposal-templates-v0.6/` at the root of the proposal preparation workspace, or in the distributed `unifier-guide/proposal/v0.6/` folder under Downloads. Earlier packs (v0.2 to v0.5) are kept in the `archive-ignore/` folder beside it, for proposals started on those versions. Check the package README and version. The skill can run independently of these files.

- The Word and PowerPoint templates come in more than one branded design with the same content, one folder per design under `templates/`. Ask the bid owner which one to use. Client presentation decks follow [presentation decks](references/decks.md) instead.
- Use a copy of `Technical-Proposal-v0.5.docx` or `Financial-Proposal-v0.5.docx` for the matching audience when no prescribed form supersedes it. The full `Proposal-Template-v0.5.docx` is a reference for both audiences. The Word and PowerPoint files in the pack's `examples/` folder show a fictional worked example.
- For an Arabic proposal, use the right-to-left Word files ending in `-AR` in any design. Set the tender's font size in the `Normal` and `Table Text` styles. Have an Arabic reviewer check the final wording.
- Start in `templates/chunks/proposal-master.md` in the author pack. The same folder includes `brd-handoff.md` copied from the [blank handoff](assets/internal/brd-handoff.md) and `open-items.md` copied from the [blank clarification register](assets/open-items.md). Save a completed handoff in the project's internal folder and the clarification register beside the master. Never concatenate every file in the pack.
- Use `Proposal-Template-Sections-v0.6.pptx` to guide authors. Keep the presentation, unused starters, internal handoff, costing and working records outside the bid.
- When preparing Word deliverables, transfer the reviewed content into the required order, remove guidance, refresh the contents table so that it lists sections and subsections (levels 1 and 2), then verify references, page limits, layout and language in the final files.

## Commands

Run from this skill directory. Replace `<proposal>` with the proposal folder. Choose only the audiences requested.

```sh
python scripts/init_proposal.py "<proposal>" --type both --input from-rfp --project "<name>" --client "<buyer>" --source "<tender file>"
python scripts/init_proposal.py "<proposal>" --type technical --input from-sow --project "<name>" --client "<client>" --source "<BRD folder or SoW file>"
python scripts/validate_proposal.py "<proposal>"
python scripts/mark_not_applicable.py "<proposal>" --audience technical --target 8 --reason "<tender-based reason>"
python scripts/merge_proposal.py "<proposal>" --audience technical --preview
python scripts/merge_proposal.py "<proposal>" --audience both
python scripts/merge_proposal.py "<proposal>" --audience technical --submission
python scripts/validate_proposal.py "<proposal>" --release
python scripts/deck.py outline "<proposal>" --audience technical
python scripts/deck.py check "<proposal>" "<deck.pptx>" --audience technical --forbid "<name>"
```

- Start each new project at `README.md`. Setup links it to `<slug>-proposal-master.md` in the project root. The master links each requested section, the manifest, the source register when available and the BRD handoff when requested. Update it at each checkpoint. Keep the README, master and handoff out of client files.
- `init_proposal.py` creates `internal/manifest.json`, the requested audience `chunks/` with every planned section copied from the template as `Pending`, empty `attachments/` folders, a blank `open-items.md` for questions to the buyer and, with `--brd-handoff`, a blank `internal/brd-handoff.md`. It hashes each `--source`, derives a Unicode slug from the project, including Arabic titles, unless `--slug` is given, and refuses to overwrite any existing file. Use `--dry-run` to print the manifest only. With `--source` it also creates `internal/source-register.md` with IDs, paths and hashes. Complete the six remaining fields for each source. It also writes `internal/requirement-register.md`, `internal/open-items.md` and `internal/decision-log.md` with the table headers from [records](references/records.md), skipping any that already exist. If you add the first source later, update the manifest, create the [source register](references/records.md#source-register), set `source_register_required` to `true` and link the register in the working master. For technical runs it pre-fills 20.7 with `Not applicable: this technical volume excludes priced schedules.`
- `mark_not_applicable.py` replaces untouched template subsections with one `Not applicable: <reason>.` line. Target a whole section (`8`) or subsections (`8.2`, repeatable) within one section. A whole-section target removes the remaining guidance and updates the status in the manifest and the matching row of the standard working master. Update a custom index manually. It refuses any subsection or section preamble that already holds drafted text.
- `--input from-sow` records a statement of work or BRD as the source and needs at least one `--source`. A `--source` folder registers each file in name order, skipping hidden folders.
- `deck.py outline` needs the current merge of that audience and writes `internal/<audience>-deck-outline.md`. `deck.py check` exits 1 when a deck still holds placeholders, markers, template notes, internal file names, unsent question IDs, internal `SRC` or `REQ` IDs, forbidden names or, in a technical deck, amounts with a currency. See [presentation decks](references/decks.md).
- `export_clarifications.py <proposal> --round N` writes the buyer copy of the `Open` questions. See [buyer clarifications](references/records.md#buyer-clarifications).
- `--preview` merges only non-Pending chunks into `<AUDIENCE>-<slug>-v<baseline>-PREVIEW.md`, lists the pending sections at the top and marks links to them `(pending)`. It cannot be combined with `--submission`. Release validation fails while a preview file exists.
- The canonical merge creates `<AUDIENCE>-<slug>-v<baseline>-MERGED.md` and preserves source chunks. A mapped export creates a separate `*-SUBMISSION.md`. Provide a complete `submission_order` for each mapped audience. Use inline Markdown links and keep supporting files in the appropriate attachment directory.
- Draft validation reports planned work, gaps and warnings separately from failures. Release checks also block incomplete responses, inconsistent section status in the standard master, unverified listed attachments, exact copies of current internal records, pending reviews, unresolved markers and unreviewed price warnings. The validator checks recorded locations, file presence and structure. In technical drafts give 3.1 at least 10 words and 4.2 at least 60 words besides the table. Use traceable evidence and reciprocal PRB and OBJ links. Show each pair together in the retained solution, identify the deliverable in 5.3 and acceptance check in 13.2 and complete the measurement plan for each outcome in 4.3. Complete the delivery boundaries in 5.2, 10.4, 11.1, 14.1 and 16.2. Use `In scope`, `Optional` or `Out of scope` for every support row in 14.1. Unanswered [buyer clarifications](references/records.md#buyer-clarifications) block release. See the [mandatory register fields and exceptions](references/records.md#requirement-register). Unresolved marketing warnings in 3.1 and 4.2 block release. Preserve exact client and project names and quote genuine program names. Verify claims and quotations against their source. These checks cannot judge whether a problem is true or well evidenced. A reviewer still needs to assess claims, translation, required proof, diagrams and the exported files. Inspect attachments for older or reformatted copies of private material. See [review and clarification](references/review-and-clarification.md).
- Source reconciliation checks the register against the manifest. In technical proposals, the validator compares unambiguous clause, acceptance test and limit references across 4.3, 13.2, 13.5 and 18.1. Check `Rows for manual comparison` in the results for grouped clauses and measures that require judgment.
- Eight lists need a person and never fail a run. `Requirement items for manual review` finds items named in register column 3 that appear nowhere in the response outside section 18. `Requirement owners for manual review` finds register rows without an owner or proof due date. `Review time for manual review` finds deliverables due on or after the date of their approval milestone. `Author notes for manual review` finds wording that speaks to the author. `Schedule prerequisites for manual review` finds items in 11.2 and 11.3 with no matching row in 16.2. `Repeated content for manual review` finds 10 or more matching words in two subsections, or the same figures in three, outside section 18. `Buyer clarifications without markers for manual review` lists buyer questions with no marker. `Buyer columns with amounts for manual review` lists buyer questions that contain an amount with a currency. They match wording, not meaning, so expect false alarms and gaps.
- Compare the full tender with the register separately. See [register guidance](references/records.md#source-register).
- The default validation report is `internal/validation-results.json`. Use `--out <file>` for a separate report. Exit 0 means no failed mechanical check for that mode. Inspect partial and skipped checks. A successful release records the audience, role, path and file digest under `release_inventory`. Compare against the buyer copy. Combined mode requires the current merge. A submission mapping also requires its current submission draft. Archive all previews first.
- No file is submitted, signed or approved automatically. Keep the handoff outside both manifests and all client packages.

## Maintenance

For template changes, edit the full template and regenerate the numbered assets and proposal master. Keep the optional internal handoff outside the generated directory. For an older bid, review its schema and migrate a copy before running current checks. Preserve source IDs, approvals and original versions. Use the [upgrade guidance](references/chunking-and-parts.md) and [current schema](references/records.md).

```sh
python scripts/build_template_chunks.py
python scripts/build_template_chunks.py --check
python -B -m unittest discover -s tests -v
```

## Source basis

The template was consolidated from six recent proposals in a private sample corpus that is not shipped with the skill. This table is an authoring reference only; client names and file names are left out on purpose.

| Sample proposal | Main contribution |
| --- | --- |
| Managed services technical proposal | Project understanding, scope and quantities, architecture, transition, managed services, team capacity, risks, SLA, quality, company credentials, and acceptance. |
| AI customer experience analytics technical proposal | AI and analytics, data governance, integrations, delivery lifecycle, acceptance, training, deliverables, team profiles, and compliance traceability. |
| Data and AI platform technical proposal | Platform supply and configuration, architecture and technology stack, AI capabilities, operations, phased delivery, and requirement compliance. |
| Portal modernization technical proposal | Portal modernization, accessibility, execution methodology, lifecycle management, security, handover, exclusions, timeline, financial content, and CV appendices. |
| Offshore call-off business proposal | Call-off resource provisioning, hiring, onboarding, attendance, retention, replacement, workforce compliance, facility evidence, pricing methodology, and commercial terms. |
| Digital platform portfolio financial proposal | Standalone financial introduction, priced quantities, totals and taxes, validity, payment conditions, guarantees, and statutory attachments. |

The transformation workflow was studied on four RFP-to-proposal pairs (studies A to D); see [references/source-map.md](references/source-map.md). Tender preparation, lettered annex chunks and the validation checks come from two government tender runs (November 2026). The `from-sow` input was proven on a product BRD with a statement of work (December 2026).

## Version history

| Version | Date | Changes |
| --- | --- | --- |
| 0.6 | 2026-12-17 | Renamed from `rfp-to-proposal-unifier` to `proposal-unifier`. Input modes `from-rfp` and `from-sow` (statement of work or BRD, chunked or combined; `--input`, folder sources, manifest `input`). Client decks with `deck`: `scripts/deck.py outline` and `check`, and an anonymized default template in `assets/deck-template/`. Company and client names removed from the skill. The template stays v0.5; v0.5 manifests stay valid. |
| 0.5 | 2026-12-15 | Delivery boundaries: 5.2 renamed In Scope and Out of Scope with a table for each; responsibility matrix with standard activities in 10.4; T0 defined in 11.1; required support position for L1, L2, L3, operations, maintenance, enhancements and warranty in 14.1; dependency table with the effect on T0 or a milestone in 16.2; 16.3 renamed Qualifications. New validator check for these five subsections. It requires a T0 definition, an owner for every offered service and a measured effect for late dependencies, day for day by default. Open questions are pending in drafts. Template subsections can hold several tables. v0.4 upgrade steps, including Word and PowerPoint versions. Word contents list subsections. Six lists for manual review: requirement items missing from the response, requirements without an owner or proof due date, deliverables without review time, author notes, schedule prerequisites missing from 16.2 and repeated content. Register columns 11 (owner) and 12 (proof due). Figures the bidder sets itself are marked as proposed. The 13.2 table names the check, then its requirement and deliverable. Arabic Word templates added to the companion pack. Added 2026-12-17: buyer clarifications in `open-items.md` beside the master, checked by the validator, and `scripts/export_clarifications.py` for the buyer copy, with two more lists for manual review. |
| 0.4 | 2026-12-14 | Business problem first: 3.1 renamed Business Problem and Intended Outcomes; new 4.2 Problem Statement and Business Impact with a PRB table (old 4.2 to 4.4 become 4.3 to 4.5); OBJ IDs in 4.3; problem and objective column in 6.2; PRB to OBJ to solution checks, solution-as-problem, prose length and marketing-language checks; BRD handoff carries problems; version gate and v0.3 upgrade guidance. Added a linked proposal master with automatic project setup and link validation. |
| 0.3 | 2026-12-14 | Updated technical coverage and reusable tables, early evaluation mapping, optional internal BRD handoff, audience-specific response locations, draft and release checks, mapped Markdown export, `scripts/init_proposal.py` to scaffold the folder and manifest, `scripts/mark_not_applicable.py`, internal merge previews, and source-map paths as plain text. |
| 0.2 | 2026-12-14 | Single comment-based template (`proposal-template.md`) with generated chunks; outputs must match its headings in chunk and combined form; comments stripped; `Not applicable:` headings kept; tender preparation step (translate non-English sources only, business overview always, scanned-PDF handling); lettered extension chunks; output moved to `<RFP>/proposal/`; `internal/manifest.json` schema; bundled validate, merge, and template-build scripts; installed to the user skills folder. |
| 0.1 | 2026-11-10 | Draft skill from four sample studies and the 21-section unified template; chunks in parts by default; used for two tender drafts. |
