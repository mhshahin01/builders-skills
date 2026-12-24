# Internal Records and Stable Identifiers

The records below support traceability and resuming work. They are internal authoring artifacts and are excluded from merged client documents.

## Proposal master

Open `README.md` at the project root. Setup links it to `<slug>-proposal-master.md`, a working copy tailored to the requested audiences. See the [template index](../assets/proposal-template-chunks/proposal-master.md) for the full section map. Keep the master's links, section status, decisions and next step in sync with `internal/manifest.json` at every checkpoint, and maintain the decision log at each pause. Exclude the master, README, to-do and BRD handoff from all client files.

**The master names no company.** Write `{client}` and `{service-provider}` in it, and roles such as "partner" for others. The client and service provider names stay in the manifest. Setup writes the placeholders, also where the project title or tender reference holds one of the two names. The validator reports either name in the master (Partial in draft, Failed in release). It skips a name that is also a word of the standard index, such as "Data", and it cannot know other company names. Check for those by eye.

Record project and tender identity, language, technical and financial baseline version, mode, generation option, overall status, source-baseline decisions, last update in UTC, and the next action.

Record progress at each review.

| Part | Work to review | Status | Files written | Evidence and date | Waiting on | Next step |
| --- | --- | --- | --- | --- | --- | --- |

Use a separate table for each requested audience. In the section file column, link the canonical number and title to the working file.

| Order | Section file | Submission heading | Status | Include in merge | Exclusion reason |
| --- | --- | --- | --- | --- | --- |

Link the registers and all existing section files, including Pending starters. Use plain text for planned files until they exist. Link the optional BRD handoff only when requested. For every substantive baseline update, record what changed and which technical and financial sections need reconciliation. Do not fill an approver field without actual authorization evidence.

## Presales to-do

`init_proposal.py` creates `22-todo.md` beside the master from the [blank form](../assets/22-todo.md). It tells the presales team what to do next and serves both audiences. It stays out of every merge, preview, deck and client file.

- **Steps.** Six rows, always in this order: 1 open items and buyer questions, 2 proof and forms, 3 consistency, 4 challenge of the key decisions, 5 price approval, 6 approval, signature and submission. Steps can overlap, but close them in order. Step 5 is `Not applicable` when there is no financial proposal. The team does step 6 itself, except the merge.
- **Step statuses.** `Not started`, `In progress`, `Blocked`, `Complete`, `Not applicable`. `Complete` needs its proof in Evidence, `Blocked` its reason. Never set a step `Complete` on your own judgment when it needs a person: steps 4, 5 and 6 need the name of who confirmed or approved, and the date.
- **Actions.** One row per action, with an ID `TODO-NNN` that is never reused. Cite the item it settles in Source, such as `Q-012`, `CF-003` or `EV-007`. Do not copy the question or answer here; it stays in its register. Give every open question, finding and evidence item an action. Statuses are `Open`, `In progress`, `Blocked`, `Done` and `Dropped`. `Done` needs proof, `Dropped` a reason. Drop an evidence item only when it is not due with the bid, and a `Deferred` internal question only when no commitment in the bid depends on it. Any other open question must be settled in its register.
- **Details.** Fill in the buyer's deadlines for questions and submission, or `Not applicable: <reason>`. Next action is one sentence: what happens next, and who does it.
- **When to refresh.** At setup, after each part, after each buyer answer and after each review. Update the date, the statuses, the actions and the next action. Leave owners and due dates empty until someone gives them, and ask.
- **Checks.** `Presales to-do` fails in both modes when the file breaks these rules, for example a step closed while its items are open. `Presales to-do awaiting completion` lists what is left in steps 1 to 5, and steps closed out of order: Partial in draft, Failed in release. Step 6 comes after the release check, so it never blocks it; its faults are listed as `step_6_notes`. The checks read statuses and IDs. They cannot tell whether the work was done well.

## Validation results (`internal/validation-results.json`)

The report, its modes, the release checks and `release_inventory` are described in [validate_proposal.py](scripts-and-checks.md#validate_proposalpy).

## Deck outline and deck

The internal outline and the companion deck file are described in [presentation decks](decks.md#steps).

## Proposal README (`README.md`)

Name the project and link the working master. Identify the drafting language, confirm the required submission language with the buyer (with the bid owner for `from-sow`) and state that internal records stay out of client files.

## Source register

| Source ID | File or archive member | Issuer/role | Stated version/date | Language | Authority status | Read status and locators | Use or exclusion reason | SHA-256 |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |

When you supply `--source`, setup writes `internal/source-register.md` and sets `source_register_required` to `true`. Complete the six `Pending` cells from the file and your review. Explain unknowns and exclusions. Keep the nine columns in order. Match each source ID, file path and SHA-256 to the manifest. Record each source once. Missing entries, extra entries, duplicate IDs, blank or pending fields and changed hashes block release. Earlier projects without the flag can still open without this file. Validation checks any register it finds. If you add the first source later, update the manifest, create the source register, set `source_register_required` to `true` and link the register in the working master.

Use `SRC-NNN` in project runs. Record each working source and its original; a translation's authority status names the original it was made from. Copy the hashes into the manifest `sources` list so the validator can detect changed sources. Match the verified file to its SHA-256 digest before relying on it. Hashes are useful for duplicates and version checks; file timestamps alone do not determine the current business version. Record source conflicts rather than burying them in a general note.

## Requirement register

| Requirement ID | Original ID and source locator | Exact obligation/value | Type and mandatory status | Primary response home | Deliverable/acceptance reference | Commercial effect | Coverage/evidence | Open item | Problem and objective IDs | Owner | Proof due |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |

Keep the twelve columns in order. Use stable `REQ-NNN` IDs in the first column of a pipe table. Preserve product, original clause ID and source location. Long annex rows use `REQ-P-004-001` style IDs in `internal/product-requirements.md` with the same first five columns. Keep exact quantities, units and timing. In column 3 list every item the clause names, separated by commas, so each can be checked against the response. Call a requirement answered only when each item in its column 3 appears in the response. Record scope commitments and any commercial effects without exposing private costing.

For reliable comparison, write the source ID, page and clause in column 2, such as `SRC-001 p.1 Clause 3`, and the client's document title with the same page and clause in the first cell of 18.1, such as `Terms of reference p.1 Clause 3`. A shared page can also appear in the matrix header. Check that any acceptance ID in the response belongs to that requirement in column 6. Keep client numbering intact.

The validator compares single percentages and durations in milliseconds, seconds, minutes or hours in the response (18.1), pass condition (13.2) and target (4.3, or 13.5 in older drafts) when it can link the row to the obligation. For a 15-minute maximum, 900 seconds meets the limit and 45 minutes fails. Review the exact wording, triggers, approvals for tighter commitments and compound targets separately. A clause omitted from both the matrix and register requires a source review.

**Column 5** contains only the exact response homes, separated by commas. List each required destination for the requested audiences. Use a subsection, a lettered schedule or an evidence ID. Add a real heading anchor after `#` when a precise location within a long response is needed.

| Example | Meaning |
| --- | --- |
| `technical:6.6, technical:13.2` | Both the performance design and its verification method must be present. |
| `technical:20A#load-testing` | The product schedule must contain this heading anchor. |
| `technical:12.2, technical:EV-001` | A substantive staffing response and the actual packaged certificate are both required. |
| `technical:5.5, financial:19.3` | Reconcile unpriced quantities and the priced schedule in a two-audience run. |

For mandatory technical responses in the main register, put the deliverable DEL-NNN and acceptance check AT-NNN in column 6. Define those aliases in 5.3 and 13.2 alongside any buyer IDs. Keep a single authoritative 5.3 row per deliverable. Show the DEL and AT pair together in a substantive row or paragraph in at least one of those locations. Put the linked PRB-NNN and OBJ-NNN in column 10. If a relationship genuinely does not apply, give a specific reason in that cell, for example `Not applicable: supplier registration is an administrative condition.` A row whose only problem is outside the proposed scope also needs a reason, for example `Not applicable: PRB-004 is outside the proposed scope beyond the handover.` Financial-only and evidence-only rows do not require a manufactured business linkage. Include only relevant IDs. The compact product register can keep its first five columns.

In column 11 name the person or role on the bid team who owns the answer. In column 12 write `Bid` when the proof goes in with the proposal. Otherwise give the delivery milestone or check that produces it. Both columns stay internal. Older registers with ten columns still validate, and the missing cells are listed under `Requirement owners for manual review`.

| Requirement ID | Original ID and source locator | Exact obligation/value | Type and mandatory status | Primary response home | Deliverable/acceptance reference | Commercial effect | Coverage/evidence | Open item | Problem and objective IDs | Owner | Proof due |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| REQ-001 | SRC-001 clause 4.2 | Show a saved status change within five minutes | Mandatory | technical:6.6, technical:13.2 | DEL-001 AT-004 | Included | Timed comparison at acceptance | None | PRB-001 OBJ-001 | Solution architect | Acceptance, AT-004 |

Use precise response locations in published section 18, not a reference to the same matrix row. Record any unrequested audience's impact in the commercial effect column. Pending homes are reported separately. For older registers, translate narrative links or general section references into verified locations on a working copy. Never infer coverage from a matching ID. A cover page or letter alone cannot answer a delivery obligation. Record the exact governing clause or source locator in column 2. For each mandatory row include the original registered SRC ID together with the clause, page, row or form locator. In column 8 use registered evidence IDs from the same audience. Qualify them as `technical:EV-001` or `financial:EV-002` where the requirement spans both. Each response needs substantive content, with at least three words beyond IDs. If 18.1 is itself the only response location, give the register’s page and clause in its first column. Give a direct answer or cite a live destination in the fourth column. Check the actual retained answer even when the address resolves.

## Business problems and objectives

Problems and objectives are client-facing and live in the proposal, not in a separate register. The 4.2 table is authoritative for `PRB-NNN` problems and the 4.3 table for `OBJ-NNN` objectives. Keep one row per problem. Record each problem's evidence as the client's document and its clause or page, a stated assumption or a `Q-NNN` clarification during drafting. Before release cite the verified answer or explicitly label the assumption or inference. An unresolved question alone cannot establish a fact.

| Link | Where it is recorded |
| --- | --- |
| Problem to objective | 4.2 Related Objective column, or `Outside proposed scope: <reason>` |
| Objective to success measure | 4.3 table: baseline, target, measure, method and source, frequency, owner |
| Problem or objective to requirement | Last column of the requirement register |
| Problem to capability or service | 6.2 Problems and objectives addressed column, or the section of 5 to 15 that addresses it |
| Requirement to deliverable and acceptance | 5.3 names the check, 13.2 holds its pass condition and record |
| Acceptance to success measure | 4.3 cites the check where one applies. 13.5 gives the review dates after go-live |

Open with the affected people and their business need before describing the service provider’s offer. Use at least 10 words in 3.1 and 60 words of explanatory prose in 4.2 in addition to the table. Each 4.2 row needs a stable ID, a problem statement of at least five words, affected people, impact of at least three words, evidence and an objective or an outside-scope reason. Each 4.3 row has seven complete fields including the reverse PRB links. Quote official program names exactly.

Link each problem to at least one `OBJ-NNN` objective in 4.3, or write `Outside proposed scope: <reason>`. Link back from each objective to the same problems in 4.3. Write each in-scope PRB and OBJ pair together in a substantive solution paragraph or table row in 5 to 15, typically 6.2, excluding 13.2 and 13.5. A reference in an assumption, risk or company profile cannot establish solution coverage. An acceptance test or metric alone cannot stand in for a solution. Reference 4.2 elsewhere instead of repeating it.

In 4.3 give the measurement method, eligible population, observation window, baseline or collection plan, target or approval process, frequency and owner. Use the seven-field 4.3 table for predictable validation and keep the frequency in its own column. Section 13.5 gives review dates and decisions. The validator still accepts an older draft, or a buyer form, that keeps the complete plan in 13.5 as a table or as prose with an explicit cadence such as monthly. Do not keep the plan in both places. Keep technical checks, user acceptance, operational readiness and post-launch results distinct. Measure adoption from completed eligible journeys. An access test establishes who can perform a task; a passing access test cannot demonstrate adoption. Check the result after any omission or regrouping. Reviewers verify root causes, quoted sources and proposed metrics.

When the user has asked for an Arabic version, its working tables can use these labels. Retain the stable Latin IDs and the canonical numbered working headings. Apply translated headings with the submission mapping. For an Arabic-only mapped draft, replace every retained English template heading. A language reviewer still checks the complete text.

| Section | Column labels in order |
| --- | --- |
| 4.2 | معرف المشكلة، المشكلة، الأطراف المتأثرة، الأثر، المصدر، الهدف المرتبط |
| 4.3 | معرف الهدف والهدف، المشكلات، خط الأساس، المستهدف، المقياس والطريقة والمصدر، دورية القياس، المسؤول |
| 5.2, in scope | المجال، المشمول، الحدود |
| 5.2, out of scope | البند المستبعد، السبب أو الحد الفاصل، الجهة التي تتولاه |
| 10.4 | الفئة، النشاط، مقدم الخدمة، العميل، طرف ثالث |
| 13.2 | فحص القبول، المتطلب والمخرج، طريقة التحقق، شرط النجاح، المسؤول، السجل |
| 14.1 | الخدمة، الحالة، المسؤول، المدة والتغطية |
| 16.2 | الاعتمادية، المسؤول، مطلوب بحلول، يؤثر في T0 أو في معلم رئيسي، الأثر في المواعيد عند التأخر |

The companion Word templates ending in `-AR` carry Arabic headings and table labels for every section.

## Deliverables and evidence

Keep prescribed buyer identifiers alongside the stable deliverable and test aliases when the tender supplies its own IDs. The authoritative deliverable descriptions live in Section 5; the internal register references them.

| Evidence ID | Requirement or claim | Required evidence | Actual file/member and locator | Supplied/verified status | Owner or next action | Submission audience |
| --- | --- | --- | --- | --- | --- | --- |

Use `EV-NNN`. Distinguish `Not supplied`, `Supplied, not verified`, `Verified for stated claim`, and `Insufficient or conflicting`. A document's presence does not prove that it covers the named entity, period, role, capacity, or contractual right.

## Buyer clarifications

`init_proposal.py` creates `open-items.md` beside the master from the [blank register](../assets/open-items.md). It is the working register of questions for the buyer. It stays out of every merge and is never sent as it is. Internal decisions, service provider tasks and consistency findings go in [internal open items](#open-items). Define each `Q-NNN` in one of the two files only. Delete an unsent row that the original tender already answers; record an answer from a numbered addendum or a numbered published answer as `Answered`. Every other row keeps its final status. The decision log may cite the ID.

| Clarification ID | Clarification category | Clarification description | Clarification details | Clarification answer | Answer source | Affected sections | Sent | Status |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| Q-012 | Network & Connectivity | Will the team have remote access for out-of-hours incidents? | Tender Data, place of execution: the Authority provides the workplace and system permissions. Remote access is not mentioned. | Pending | - | 9.2, 12.5, 14.4 | - | Open |

- **Buyer columns.** The first four columns go to the buyer and never carry comments or the bid price. Write the description and details in English; markers repeat the description. When the buyer accepts questions only in another language, offer that version and write it when the user asks, after the English one. Ask about one subject per row; parts that one answer settles may share a row. Name the service provider or the client, never "we". Cite the buyer's own document and clause. Leave out internal IDs, such as `SRC-001`, `REQ-P-004-001` or another `Q-NNN`, and the service provider's reasoning. The validator flags these formats; write a tender's own ID in the same format with a space, such as `REQ 001`.
- **Before asking.** Check the tender documents, the portal page and any addenda. Ask only what they do not answer. Fix your own copy problems, such as a clipped download, by downloading again before asking. Keep a question that waits for such a check in internal open items until the check fails.
- **Affected sections.** List every subsection the answer changes, such as `5.2`, `20A` or `financial:19.4`, including financial ones when it can change quantities, price or terms. In a technical-only proposal, still list the financial subsections, such as `financial:19.4`; the validator accepts them, and the financial proposal owner applies the answer. Put at least one `[NEEDS CLARIFICATION Q-NNN: question]` marker where the text waits for the answer, and only in listed sections. Repeat the description as the question. A marker may link to `open-items.md`; the merge keeps the marker text and drops the link. Remove every marker before setting `Applied`, `Closed without answer` or `Superseded`.
- **Sent.** Record the round, the date as YYYY-MM-DD and the buyer's reference, separated by commas, such as the portal inquiry number.
- **Answer source.** Record the reply or addendum and its date. `None` or `N/A` is a valid answer when its source is recorded. Register it in the source register and cite it in 18.2 when it changes the offer.

| Status | Meaning |
| --- | --- |
| `Open` | Drafted, not yet sent. Sent and answer are empty. |
| `Sent` | Sent to the buyer. Sent is filled, answer is empty. |
| `Answered` | The buyer's words and their source are recorded. Sent is filled, or the source names a numbered addendum or published answer. The sections are not yet updated. |
| `Applied` | Every listed section is updated and its markers are removed. |
| `Closed without answer` | A sent question got no answer in time. The answer cell names the subsection, usually 16.1, that states the assumption used, marked proposed, and cites the ID. |
| `Superseded` | A later question in this register, not itself superseded, or a numbered addendum replaces this one. Answer source names it. |

`Open`, `Sent` and `Answered` rows are pending in a draft and block release. Client text may cite a buyer question ID once it is sent; an unsent one, an internal question ID, or a link to a register outside a marker, blocks release. Run `python scripts/export_clarifications.py <RFP>/proposal --round N --title "<heading in the language of the questions>"` to write `open-items-round-N-BUYER.md` with the four buyer columns of every `Open` row. Add `--arabic` for an Arabic heading, column headers and category names once the buyer columns are in Arabic, or `--headers "<four headers separated by |>"` for another language. It does not translate the questions. The validator accepts either name for a category. The Arabic names still need a native reviewer. The export refuses bad or duplicate IDs, invalid buyer columns and rows already in an earlier copy. It also stops at any amount with a currency; keep only amounts the buyer published, then add `--amounts-checked`. Send every row in a copy. To hold a question back, move it to internal open items before exporting; if it is already in an unsent copy, delete that copy first. Send the copy, then set the rows to `Sent`. The validator fails a copy that no longer matches the register.

Choose the category by what the question asks about, using the Covers column. A request for a document the tender names or relies on but does not include goes in Tender Documents, Submission & Eligibility, and so does a question on which document prevails. A question on what the documents allow goes in the topic's category. Use Scope & Requirements only when no other category names the subject; a request for past business volumes as a baseline stays there. If two others still fit, take the one higher in the table. Usual sections are a guide only; list the sections the answer really changes.

| Category | Covers | Usual sections |
| --- | --- | --- |
| Scope & Requirements | What is included or excluded, what a requirement means, and business baselines for success measures | 3, 4, 5, 18 |
| Solution & Architecture | Products, versions, design, capacity and performance | 6 |
| Infrastructure & Hosting | Servers, environments, workstations, hosting location and licenses | 6, 14 |
| Network & Connectivity | Links, remote access, VPN, bandwidth and network zones | 6, 7 |
| Data, Integration & Reporting | Data sources, data volumes, data quality, interfaces, migration, business reports, dashboards and AI | 7, 8 |
| Security & Privacy | Data classification, confidentiality, access, vetting, incident procedure and disposal | 9 |
| Compliance & Regulatory | Laws, regulator controls, policies, local content and certifications | 9, 17, 18 |
| Transition & Governance | Takeover from the current supplier, governance, quality and risk management, and change control | 10, 16 |
| Delivery & Timeline | Start trigger, phases, milestones and deliverable dates | 11 |
| Team & Staffing | Roles, numbers, workplace, start and presence of each member, qualifications, replacement and subcontracting | 12 |
| Testing & Acceptance | Review periods, approvers, acceptance records and tests | 5, 13 |
| Operations & Support (SLA) | Support hours, service levels and their reports, backup and recovery targets | 14 |
| Training & Handover | Training audiences, language, knowledge transfer and exit | 15 |
| Commercial & Contractual | Pricing form, payments, taxes, bank guarantees, warranty, penalties and contract terms | 19 |
| Tender Documents, Submission & Eligibility | Missing or unreadable documents, precedence, addenda, bid language, submission forms, evaluation criteria and eligibility | 1, 2, 17, 20, 21 |

## Open items

`init_proposal.py` titles the internal file `# Internal open items` with the line "Internal questions, decisions and findings for the bid team. Never sent to the buyer." Keep that heading. It holds internal decisions, service provider tasks and consistency findings.

| Item ID | Type | Source and affected section | Specific question or finding | Options and tradeoffs | Recommendation and reason | Owner | Status | Decision reference |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |

Use `Q-NNN` for internal decisions and evidence questions and `CF-NNN` for consistency findings. When a question must go to the buyer, move it to `open-items.md` under the same ID. The validator reports open internal rows whose owner is the client or whose recommendation is to ask the client as `Buyer questions in the internal register`: Partial in a draft, Failed in a release. Statuses: `Open`, `Deferred`, `Decided, pending application`, `Resolved`, or `Rejected with reason`. Deferred is still unresolved for any dependent commitment.

## Decision log

Record each decision in one row. State the selected answer in concrete terms and the rationale if given.

| Question ID | Original question | Options | Selected answer | Decision source or person | Decided at UTC | Rationale | Affected requirements and chunks | Supersedes | Application status | Verification result |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |

Do not replace the user's answer with a broader interpretation. If the user accepts a qualification for submission, record service provider approval separately from any later client acceptance.

## Review checklist

| Check ID | Area and scope | Files/sections checked | Result and evidence | Finding IDs | Checker | Checked at UTC |
| --- | --- | --- | --- | --- | --- | --- |

Use `CHK-NNN`. A check result is `Passed`, `Failed`, `Partial`, or `Not run`. Record calculation inputs/results for financial checks, not just “totals checked.” State limits such as unverified PDF parity, unread scans, or unrecalculated workbook formulas.

## Identifier maintenance

Use stable IDs across all parts and revisions, including `PRB-NNN` and `OBJ-NNN`. Keep `SRC-NNN` and `REQ-NNN` in the registers: client text cites the client's own document title with its clause or page, such as `Terms of reference, section 3.2, p. 12`. The validator flags `SRC` and `REQ` IDs in included chunks, and `deck.py check` flags them in decks. Decision IDs such as `D-NNN`, check IDs `CHK-NNN` and internal file names such as `internal/decision-log.md` stay internal too, and both tools flag them; state the decision itself in client text. Decision and check IDs are matched in any case (`d-004`, `[Chk-012]`) and with any hyphen or an en dash, and the words "source register" and "BRD handoff" in client text count as internal file names. Append new IDs; never renumber existing requirements or reuse deleted IDs. Record `Superseded by` or `Removed by decision` with a reference. A changed clause retains its source lineage.

Use UTF-8 Markdown, pipe tables, relative links, and UTC for record timestamps. The project's required service timezone remains its source-defined value; UTC recordkeeping does not change a client's working calendar.
