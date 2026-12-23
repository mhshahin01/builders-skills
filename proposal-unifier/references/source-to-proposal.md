# Source Intake and Source-to-Proposal Transformation

## Establish what the sources can support

Prepare the sources first, as set out in [tender intake and translation](intake-and-translation.md). Work from the English working set and cite original pages. Inventory amendments, official clarifications, product annexes, service provider evidence and commercial inputs. Preserve document authority, versions, hashes, original clauses, exact quantities, triggers and qualifications. Do not infer approval from a filename, a sample or a previous offer.

Inventory documents by issuer, role, version, language, and relevance. A folder called `RFP` can contain office profiles, CVs, and response templates that the service provider wrote. Classify each document by content and provenance.

Read the relevant current RFP and annexes across scope, eligibility, evaluation, deliverables, quantities, staffing, SLAs, security, commercial conditions, and submission instructions. Use headings and search to locate relevant clauses, then read the complete requirements and tables.

For each source, retain its original path, version/date as stated inside the document, readable location references, and extraction limitations. For PDFs, cite the physical PDF page and section and distinguish printed page numbers when different. For workbooks, cite workbook, sheet, cells, and whether values are formulas, cached results, or entered inputs. For Word files, cite headings and a short identifying phrase. Pagination may change between renders.

Prefer a readable native file over a lossy conversion for analysis, but compare the submitted PDF when output parity matters. Do not assume DOCX and PDF versions match. Inspect archive contents without running code, macros, or embedded executables. Read only relevant members. Deduplicate verified identical copies while keeping their source aliases.

PDF extraction can reorder table cells, lose Arabic characters, or fail on long paths. Retry through a short local copy if appropriate, then verify ambiguous rows visually or through OCR when tools are available. Record unread or uncertain passages. Never reconstruct a mandatory value from a plausible interpretation of broken extraction.

## Resolve authority without inventing precedence

Use the tender's explicit order of precedence and identifiable official amendments when provided. Otherwise ask which conflicting documents govern. The latest filename, highest version number in another language, or newest folder name alone does not prove legal or procurement authority.

Classify disputed statements by authority.

| Category | Treatment |
| --- | --- |
| Current client requirement | Preserve the obligation and source locator. |
| Official clarification/amendment | Record which requirement it changes and evidence of its authority. |
| Commitment or price approved by the service provider | Record who approved it, its scope, and the source. |
| Existing proposal statement | Verify the statement independently before asserting compliance or acceptance. |
| Service provider capability claim | Require relevant and current supporting evidence. |
| Proposed approach or assumption | Present clearly for confirmation when it creates a material commitment. |
| Analyst-derived result | Record the calculation and inputs and distinguish it from a source-stated number. |

Do not decide that the stricter of two values automatically applies. For example, five versus ten business days, 99.9% versus 99.99%, or conflicting payment triggers require an explicit disposition.

## Build atomic requirements

Split compound clauses into independently checkable obligations. Pair each original clause ID with the product, source, version and locator. Assign stable internal `REQ-NNN` IDs using [records.md](records.md). Preserve the following details.

- Mandatory versus optional wording.
- Quantity, unit, duration, location, and allocation.
- Timing trigger, working versus calendar days, and timezone.
- Responsibility, dependency, acceptance authority, and evidence required.
- Exceptions, penalties, constraints, and approval prerequisites.

A monthly support unit is not a person-month unless the source says so. Twenty role types do not automatically mean twenty full-time resources throughout the contract. A duration is not a delivery phase allocation. A minimum is not a cap.

## Plan evaluation before drafting

Identify the engagement model and the buyer's submission rules before drafting; with `from-sow`, ask the bid owner for them. Record required language, mandatory forms, filing order, page limits, file constraints, eligibility gates and submission audience. Map pass/fail gates separately from scored criteria, including subcriteria, published weights, threshold definitions and required proof. Flag missing weights or ambiguous denominators for clarification. Do not assign the service provider a score.

Give each obligation a response owner (column 11), exact planned location (column 5) and evidence deadline (column 12). Separate documents required with the bid from records the team will produce at delivery. A future test plan cannot satisfy a request for an existing certificate. Start this map in Part 1 and complete the evaluator guide from settled responses in Part 3. Use 18.1 for exact responses and locations, 18.2 for deviations and clarifications, 18.3 for actual attachments and 18.4 for the evaluator guide.

## Frame the business problem

A technical proposal earns the right to propose a solution by showing that the service provider understands the client's problem, its impact and why change is justified. Follow the progression current state (4.1), problem statement and business impact (4.2), objectives and success measures (4.3), proposed solution (5, 6), measurable outcomes (4.3, 13). Draft 4.1 to 4.3 in Part 1 from the sources, and 3.1 last as a short executive summary of them. Write the executive summary last using substantiated, relevant differentiators. 3.1 and 4.2 are never `Not applicable` in a technical draft.

For each material problem record, in prose and in the 4.2 table:

| Element | Question to answer |
| --- | --- |
| Problem statement | What specific business problem must be solved, in the client's terms? |
| Affected stakeholders | Who experiences it and how? |
| Root causes | What underlying factors cause it, where known? Keep symptoms separate. |
| Current limitations and pain points | Which processes, systems, capabilities or operating-model limits are involved? |
| Business impact | Operational efficiency, financial, customer experience, productivity, scalability, compliance and business risk, as applicable. |
| Consequences of inaction | What happens if it stays unresolved? |
| Evidence and magnitude | Which metrics, volumes, observations, findings and source references support it? |

Rules:

- Describe each problem independently of the proposed technology. "Applicants cannot see the status of their requests" is a problem. "The agency needs a portal" restates a solution. A heading, marketing language or a restated solution is not a problem statement.
- Label each statement as a verified fact (citing the client's document and its clause or page), a stated assumption or an inferred problem. Never fabricate problems, root causes, financial losses, performance baselines or benefits. When the tender gives no figure, say so and raise a `Q-NNN` clarification or record the gap.
- Preserve the client's terminology, clause references and quoted figures. Avoid generic marketing language.
- Use one row per problem with a stable `PRB-NNN` ID, and link it to objectives, the solution and success measures as set out in [business problems and objectives](records.md#business-problems-and-objectives).
- If the tender is opportunity-driven rather than problem-driven, describe the unmet need, opportunity or mandate and its value without inventing deficiencies in the current environment.

| Engagement | Problem framing |
| --- | --- |
| Enhancement | Limits of the existing platform or process that the enhancements remove, and what already works and must be retained. |
| Modernization or migration | Constraints of the legacy estate: supportability, cost of change, risk, scalability and compliance exposure, evidenced from the sources. |
| Greenfield | The unmet business need, mandate or opportunity and the cost of the current workaround, if any. Do not invent a failing system. |
| Managed services | Service outcomes at risk: continuity, response and resolution, capacity, knowledge retention and operational risk. |
| Resource provisioning | Capacity, skills, time-to-hire, continuity or localization gaps the client must close and their delivery impact. |

## Set the delivery boundaries

Settle these five points in Part 1. They are required in every technical proposal, whatever the engagement type. These five are never `Not applicable`, and the validator fails a drafted section that leaves one out. Always ask when the tender does not settle the event that sets T0, a support position in 14.1 or a scope exclusion.

| Point | Home | Rule |
| --- | --- | --- |
| In scope and out of scope | 5.2 | List included and excluded items side by side. Give each exclusion its boundary and who covers it. State it once and reference it elsewhere. Keep qualifications in 16.3. |
| Responsibilities | 10.4 | Describe what the service provider, the client and any third party does for each activity. Fill the category in every row and keep the rows of one category together. Remove activities outside the scope and add missing ones. Name each party in its column heading. 14.1 decides whether a support, operations or maintenance service is offered; the 10.4 row only says who does what. |
| T0 | 11.1 | T0 is the kickoff or agreed start date after signature, unless the tender sets another trigger. If the tender is silent, draft with the kickoff date and raise a question to confirm it. List the prerequisites for kickoff. None of them may be the result of a later phase, such as a scope that discovery selects. |
| Support position | 14.1 | Mark L1, L2, L3, operations, preventive and corrective maintenance, enhancements and warranty as `In scope`, `Optional` or `Out of scope`. Name the owner. Give the period and coverage for anything offered. |
| Dependencies | 16.2 | Name one owner and the date needed. State whether a delay moves T0 or a milestone, and by how much. Include every prerequisite in 11.2 and 11.3 that the client or a third party supplies. |

A late input before kickoff moves T0 and every later date day for day. After kickoff T0 stays. The affected milestone and the work that depends on it move day for day, unless the row states another effect, such as a fixed number of days or no change because work can continue in parallel. Record the new dates through change control (10.6). Wording such as “possible delay” or “to be re-planned” does not state an effect. Follow the tender where it sets a different rule.

While an answer is pending, put `[NEEDS CLARIFICATION Q-NNN: question]` in the cell it concerns and register the question in the [buyer or internal register](records.md#buyer-clarifications). A cell that holds a registered clarification marker is pending in a draft and blocks release. Record decisions in `internal/decision-log.md`, citing the question ID.

There is no default support position. Never copy one from a sample or an earlier bid. If the tender is silent, ask the bid owner which levels are offered, for how long and during which hours. Describe an optional service in 14.1 and price it only in the financial proposal.

## Map to the established template

| Source content | Primary template home | Other required effects |
| --- | --- | --- |
| Tender identity, response format, submission letter | 1, 2, 21 | Packaging and signature register. |
| Background, current state, problems, pain points, objectives, strategic outcomes | 4.1 to 4.3 | Summarize the problem and outcomes in 3.1 after the detailed response is stable. Trace each problem into 5 to 15. |
| Scope, outputs, BOQ, service boundaries | 5 | Delivery plan, resources, acceptance, financial line mapping. |
| Existing platforms, architecture, named technologies | 6 | Data/integrations in 7, security in 9. |
| Data sources, governance, interfaces, migration | 7 | Required inputs, test evidence, operating responsibilities. |
| Reporting, analytics and AI | 8 | Use 8.1 and 8.3 for reporting. Add 8.2 and 8.4 for in-scope AI, with evaluation in 13 and operations in 14. |
| Security and privacy | 9 | Record personnel security in 9.5. Link data requests, transfer, incident notification and disposal in 9.6 to exit proof in 15.4. |
| Methodology, approvals, governance, releases | 10 | Use 10.7 for work orders and 10.8 for cutover and service transition. Reconcile deliverables, milestones, tests and support. |
| Contract duration, phase timing, dependencies | 11 | Resource periods and billable periods remain aligned. |
| Roles, qualifications, locations, hiring and workforce localization | 12 | Reconcile allocation and capacity by phase. Use 20.2 for CVs and 20.6 for required local content forms. |
| Testing, client audits, acceptance, release gates | 13 | Scheduled review windows and named acceptance evidence. |
| Support levels, operations, maintenance, warranty, incident categories, SLA, penalties | 14, with every position stated in 14.1 | Operational capacity, reporting, commercial exposure. |
| Training, documentation, transfer, exit | 15 | Deliverable register and closure milestones. |
| Included items, exclusions and limits | 5.2 | Reference from 16.3 and 18.2. Keep the price and schedule consistent with the boundary. |
| Duties of the client, the service provider and third parties | 10.4 | Dated inputs go to 16.2. |
| Contract start and commencement conditions | 11.1 | Define T0 once and count later dates from it. |
| Dependencies, assumptions, qualifications, unresolved conflicts | 16 | Effect on T0 or milestones in 16.2. Decision register and affected compliance status. |
| Qualifications, comparable work, facility/partner proof | 17 | Eligibility evidence and scoring coverage. |
| Every applicable requirement and evaluation criterion | 18 | Derive 18.4 from the specific answers in 18.1. Cite actual tables, pages and attachments without exposing financial data. |
| Pricing form, taxes, billing, validity, guarantees | 19 | Financial submission, separated from technical content. |
| Prescribed forms and supporting attachments | 20 | Actual filenames, attachment status, and correct audience. |

State each fact once, in its home section, and reference it elsewhere. Outcome measures belong in 4.3, pass conditions and records in 13.2, and live service levels in 14.3. Keep notes to the author in `internal/`. Keep each detailed table in one section. Reference it where needed and update any summary when the underlying commitment changes.

## Turn an obligation into a credible response

For each material obligation, explain the proposed method, its rationale and tradeoffs, owner, timing, dependencies, exceptions and acceptance evidence. Use a common method for multiple rows only when it genuinely applies. A repeated compliance label or a copied requirement alone cannot explain the method.

- In 4 and 5, connect current gaps and objectives to outcomes and authorized scope. In 5.3 use one deliverable register that names each acceptance check, with the deliverable, owner, quantity, timing, acceptance check and approver together. Keep pass conditions and records in 13.2. Reference it from 5.4 for approval procedures, review and correction, and from 5.5 for unpriced quantity reconciliation. Reconcile 5.5 with the schedule, staffing and financial quantities.
- In 6 and 7, show the solution for each major capability, material alternatives and tradeoffs, dependencies, sizing basis, interfaces and controls. Keep product and clause together. For systems, explain what will be retained, configured, built or integrated. Trace a critical journey through a diagram in 6.3. Document sizing inputs, design constraints and the interface inventory in 6.5 to 7.3.
- Write "proposed" next to every figure that no source or recorded decision sets, such as escalation times, review periods, staffing levels and test thresholds. Example: "Escalate to the delivery lead after 2 working days (proposed)." Remove the label once the client agrees the figure.
- Allow for review. Set each due date earlier than its approval milestone in 11.3 by at least that review period. A deliverable due at T0 + 6 weeks with a 5-day review cannot be approved at T0 + 6 weeks. Move the due date earlier or the milestone later, and keep both inside the contract period.
- Match each performance target to its source, metric, workload, time window, conditions, measurement boundary and pass condition, and pair it with its verification method and proof in 13. Preserve a stated maximum exactly. Use a suitable verification method in 13.2 for every material requirement. For instance, inspect audit events for logging and test translated journeys for language support.
- Give each matrix row a substantive answer and a precise route to supporting detail. For full quantity coverage, cite the deliverable register, quantity rows and associated schedule. A link back to the same matrix is insufficient.

Use the level of detail needed by an evaluator. A proposal can outline architecture and testing methodology without pretending that detailed design has already been approved or tests have already run.

| Transformation | Example | Boundary |
| --- | --- | --- |
| Direct commitment | If the RFP asks for 24 sprints, retain 24 in scope and schedule. | Preserve “at least” and the source's sprint duration. |
| Decomposition | A portal requirement becomes analysis, design, build, integration, testing, and deployment activities. | Do not add unrequested products or commercial limits. |
| Delivery planning | A requirement becomes an output with owner, phase, review, and acceptance evidence. | An unstated date, staffing allocation, or approval period needs confirmation. |
| Technical response | Data processing becomes source, ingestion, storage, analytics, and monitoring components. | Label product choices as service provider proposals unless mandated. |
| Evidence mapping | Experience criterion becomes case studies plus certificates and references. | A case-study narrative alone does not prove the claim. |
| Commercial mapping | Approved cost inputs are mapped to the customer's BOQ units. | Never infer equal cost allocation merely because a sample used it. |

Where a missing decision changes scope, price, service obligation, ownership, evidence eligibility, or compliance, ask. Draft unaffected content while that decision is pending.

## Writing rules

- Preserve the buyer's mandated stack and business calendar. Label proposed choices and explain their basis.
- Preserve exact client and project names. Verify claims and quotations against their source.
- Use precise prose without em dashes. Keep Arabic and English terms consistent.
- Use inline Mermaid with a short explanation when helpful. Use an online whiteboard only by explicit request.

## Tailor to the engagement

| Engagement | Tailoring |
| --- | --- |
| Existing platform or migration | Identify reuse, operating dependencies and continuity needs. Link reconciliation, cutover rehearsal, go/no-go decisions, rollback, stabilization and service ownership. |
| Managed services | Show concurrent operations and change, ticket ownership, coverage, escalation, reporting and improvement capacity. Distinguish limited warranty coverage from ongoing services. |
| Reporting or analytics | Identify decisions, audiences, indicator definitions, sources, refresh schedules, access and validation. A dashboard alone does not imply AI. |
| AI | Where requested, map each use case to data rights, model evaluation, language coverage, fallback, human review, monitoring and operating dependencies. |
| Framework or call-off | Separate eligible services from activated work. Trace authorization, capacity, changes, overlap checks, acceptance and closure. State quantity commitments only where supported. |
| Resource provisioning | Cover selection, approvals, mobilization, attendance, continuity and replacement. Keep personnel approval in 12.4 separate from work authorization in 10.7. |
| Mixed scope | Reconcile shared resources and approval gates while keeping deliverables, quantities and pricing attributable to the correct workstream. |
