# Proposal Template

<!--
Proposal template v0.6. The numbered headings form the internal authoring structure for technical and financial drafts.
Keep the existing workflow and generation modes. Regenerate the numbered template chunks with scripts/build_template_chunks.py after template edits.

Authoring
- Retain all applicable audience headings exactly and in order in canonical chunks and merged Markdown. Use deeper headings for detail and lettered extensions for long product or annex schedules.
- Replace guidance with the answer from {service-provider}. Replace {service-provider} with the name once it is known. Remove all template comments. For each inapplicable heading write one line in the form "Not applicable: <reason>." Preserve IDs and numbering internally.
- Fill or adapt each applicable table using supported facts. Repeat data rows as needed and remove unused rows. When the buyer provides a form, use that form. Replace inapplicable tables with the reason under the original heading.
- Technical drafts use sections 1 through 18, 20 and 21. Keep 20.7 as a reasoned non-applicability line only. Financial drafts use 1, 2, 19, 20 and 21. Tailor shared sections to each file. Keep bid prices and priced schedules exclusively financial.
- Capture eligibility gates, scoring, formats, submission language and required evidence at intake. Complete the evaluator guide and executive summary from settled answers. Never infer weights, obligations, sign-off or credentials.
- Establish the business problem before the solution: current state (4.1), problem statement and business impact (4.2), objectives and success measures (4.3), then the proposed solution (5, 6) and measurable outcomes (4.3, 13). Trace each material problem (PRB) to an objective (OBJ), the requirements (REQ), the capabilities in 6, deliverables in 5.3, acceptance in 13 and success measures in 4.3, or mark it outside the proposed scope. Never fabricate problems, causes, losses, baselines or benefits.
- State the delivery boundaries in every technical proposal: in scope and out of scope (5.2), who does what (10.4), T0 (11.1), support levels, operations, maintenance and warranty (14.1), and dependencies with their effect on T0 or a milestone (16.2). These five are never “Not applicable”. When the tender is silent, ask the bid owner.
- For each material requirement connect the source clause and product to the response, method, rationale, dependencies, owner, timing, acceptance check and proof. Preserve mandatory wording, units and qualifiers. Address exceptions explicitly.
- Keep one authoritative value or table for each commitment. Reference it elsewhere. Use inline Mermaid and a short explanation where a diagram helps. Separate bid-time evidence from records to be produced during delivery.

Client publication
- The buyer's instructions govern. Map canonical content to the required order, forms, language, numbering, page limits and submission files in a separate publishing pass. A merged draft still needs that check.
- Omit inapplicable headings where permitted. Preserve required headings, negative declarations and disclosed deviations. Remove author notes, private records and internal questions. Resolve material gaps before release.
- Verify each mandatory response and required attachment in the actual package. Recheck quantities, dates, cross-references, pricing separation, searchability, diagrams, layout and the final contents list.
-->

## 1. Cover Page and Document Control

<!-- Identify the current submission and make its contents easy to navigate. Keep internal review history outside client files unless requested. -->

### 1.1 Proposal Identification

<!-- State the project title, client name, proposal type, tender reference, proposal reference, and submission date. -->

### 1.2 Service Provider and Contact Information

<!-- Identify the submitting legal entity, responsible department, authorized contact, and official contact details. -->

### 1.3 Version and Revision Record

<!-- Show the submitted version, date and any revision details the buyer requires. Keep internal review assignments in the working record. -->

### 1.4 Table of Contents

<!-- Use one automatic contents list for the final headings and appendices. Refresh page numbers, links and bookmarks after applying the required order. -->

## 2. Submission Letter and Confidentiality

<!-- Use the prescribed submission and confidentiality forms. Where one authorized form covers both sections 2 and 21, include it once and cross-reference it. -->

### 2.1 Proposal Submission Letter

<!-- Address the buyer, identify the tender and offer, and use the requested authorization or signature format. Leave signature fields unexecuted until genuinely signed. -->

### 2.2 Legal Disclaimer and Confidentiality

<!-- Conditional. Include only approved notices appropriate to the tender. Identify ownership, permitted use, confidentiality and disclosure obligations without introducing unapproved qualifications. -->

## 3. Executive Summary

<!-- Write this summary last. Connect the buyer's highest priorities to the proposed approach, measurable outcomes and verified reasons to choose {service-provider}. -->

### 3.1 Business Problem and Intended Outcomes

<!-- In the buyer’s terms, explain who is affected, what is happening, the impact of leaving it unresolved and the outcome sought. Summarize 4.2 and 4.3. State the evidence for urgency or identify the assumption. Introduce the solution after the need. -->

### 3.2 Proposed Solution and Delivery Model

<!-- Explain what changes for the client, how the main workstreams fit together and when the client can expect the principal results. -->

### 3.3 Value Proposition and Relevant Strengths

<!-- Link each differentiator to an evaluation priority and specific proof. Distinguish projected benefits from measured results and cite comparable evidence. -->

## 4. Understanding of the Project and Requirements

<!-- Demonstrate understanding before proposing a solution. Follow the progression current state, problem statement, business impact, objectives, then requirements. The proposed solution follows in 5 and 6 and the measurable outcomes in 4.3 and 13. -->

### 4.1 Business Context and Current State

<!-- Describe the current services, users, systems, operating environment and constraints. Explain the gap between current and target states and what should be retained. Describe what exists today without judging it against the proposed solution. -->

### 4.2 Problem Statement and Business Impact

<!-- State each material problem or unmet opportunity independently of the solution. Identify affected people, current limitations and consequences of inaction. Separate symptoms from supported causes. Quantify operational, customer, financial or risk impact only where supported. For each row cite the client's document and its clause or page, or label an assumption or inference while a clarification is open. Retain the buyer’s terms and time frame. Use one PRB-NNN per row. Link to 4.3 or write “Outside proposed scope: <reason>”. -->

| Problem ID | Problem / Pain Point | Affected Stakeholders | Business Impact | Evidence / Source | Related Objective |
| --- | --- | --- | --- | --- | --- |
|   |   |   |   |   |   |

### 4.3 Objectives and Success Measures

<!-- Give each objective an OBJ-NNN ID and link back to each related PRB-NNN in 4.2. This table is the only home for outcome measures. State the baseline, target, calculation, eligible population, source, frequency and owner. Where a value is unknown, say how and when it will be established and agreed instead of inventing one. Cite the acceptance check in 13.2 where one applies. Put review dates in 13.5. -->

| Objective ID and objective | Problems addressed | Baseline | Target | Measure, method and source | Frequency | Owner |
| --- | --- | --- | --- | --- | --- | --- |
|   |   |   |   |   |   |   |

### 4.4 Stakeholders and Beneficiaries

<!-- Identify beneficiaries, business owners, operational teams and external parties. Describe their goals, responsibilities, decisions and participation in acceptance. -->

### 4.5 Key Requirements and Constraints

<!-- Identify mandatory, scored and optional needs. Preserve exact limits, volumes, time triggers and constraints. Distinguish the buyer's obligations from proposed approaches. -->

## 5. Scope of Work and Deliverables

<!-- Define what {service-provider} will provide and the tangible outputs against which delivery will be assessed. -->

### 5.1 Included Services and Workstreams

<!-- Describe each workstream, its boundary and responsible party. Distinguish committed work from optional or callable services and identify any prerequisites for activation. -->

### 5.2 In Scope and Out of Scope

<!-- State both sides of the boundary by product, platform or service. For included items reference the source clause and the limits, such as channels, volumes and environments. For excluded items give the reason or boundary and who covers the item, or write “Not planned”. Include cancelled requirements, systems owned by others, and testing or licensing the offer leaves out. List each exclusion once, here. Keep support positions in 14.1 and reference them. -->

**In scope**

| Area | Included | Limits |
| --- | --- | --- |
|   |   |   |

**Out of scope**

| Excluded item | Reason or boundary | Who covers it |
| --- | --- | --- |
|   |   |   |

### 5.3 Deliverable Register

<!-- Give each output a stable deliverable ID and link it to the source requirement. Include unpriced quantities, timing, owner and accepting authority. Name the acceptance check by its AT-NNN ID. State the pass condition and record only in 13.2. Identify conditional work and its activation trigger. -->

| Deliverable ID and output | Requirement | Quantity and timing | Owner | Acceptance check | Approver |
| --- | --- | --- | --- | --- | --- |
|   |   |   |   |   |   |

### 5.4 Deliverable Acceptance and Approval

<!-- Refer to the register in 5.3. Explain review, correction, resubmission, approval records and any prescribed review periods. Use section 13 for shared quality and release rules. -->

### 5.5 Bill of Quantities and Scope Mapping

<!-- Map tender line items, units, quantities, and service periods to the proposed scope and deliverables without adding prices to a technical submission. -->

| Item | Unit | Quantity | Period | Deliverable ID |
| --- | --- | --- | --- | --- |
|   |   |   |   |   |

## 6. Proposed Solution and Technical Architecture

<!-- Conditional. Show how the solution fits the client's environment. Link each major capability to design decisions, constraints, ownership and a verifiable result. -->

### 6.1 Solution Overview and Design Principles

<!-- Explain the proposed approach and which problems (PRB) and objectives (OBJ) from 4.2 and 4.3 each major element addresses. Distinguish mandated choices from {service-provider} recommendations. Compare material alternatives, tradeoffs, compatibility and consequences for delivery and operation. -->

### 6.2 Functional Components and User Journeys

<!-- Connect each capability to the corresponding problem and objective IDs from 4.2 and 4.3. Explain the user goal, main flow, exceptions, rules, interfaces and outcome. State what will be reused, configured, built or integrated. Link the deliverable in 5.3 and the check in 13.2. -->

| Capability | User and outcome | Problems and objectives addressed | Approach | Dependency or exception | Verification |
| --- | --- | --- | --- | --- | --- |
|   |   |   |   |   |   |

### 6.3 Logical Architecture

<!-- Provide a context or logical diagram and a short explanation. Show actors, system boundaries, dependencies, ownership and information flows. Trace a critical journey across components. -->

### 6.4 Technology Stack and Product Selection

<!-- Identify each technology, its purpose, selection basis, lifecycle constraints, compatibility, licensing and supply owner. Use only confirmed versions and flag proposed substitutions. -->

### 6.5 Hosting, Environments, and Deployment

<!-- Show hosting, environment separation, deployment topology and ownership. State sizing inputs, assumptions, growth, dependencies and responsibility for provisioning, licenses and operation. -->

### 6.6 Nonfunctional Requirements

<!-- For each product and clause give the exact target, load, measurement window and boundary, and the design response. Cite the acceptance check. Its test, pass condition, owner and record are in 13.2. Put live service levels in 14.3 and reference them here. If 14.3 does not apply, keep those targets here. Cover performance, capacity, availability, scalability, maintainability and recovery as applicable. -->

| Requirement | Target and conditions | Design response | Acceptance check |
| --- | --- | --- | --- |
|   |   |   |   |

### 6.7 User Experience and Accessibility

<!-- Describe language and direction support, device coverage, client design standards and accessibility. Identify representative journeys, usability checks and acceptance evidence. -->

## 7. Data Management and Integrations

<!-- Conditional. Explain how data is acquired, governed, exchanged and made usable. Identify who supplies, validates and approves each critical input. -->

### 7.1 Data Sources and Ownership

<!-- Identify the required data sources, data categories, source owners, access dependencies, and expected update frequencies. -->

### 7.2 Data Processing, Storage, and Governance

<!-- Describe ingestion, transformation, storage, quality controls, metadata, lineage, retention, and data stewardship responsibilities. -->

### 7.3 Integration Scope and Controls

<!-- List interfaces with source, destination, owner, data, frequency or trigger, volume, access controls, failure handling, reconciliation and verification. Identify dependencies on other providers. -->

| Interface and direction | Data | Trigger or frequency | Owner | Controls and recovery | Verification |
| --- | --- | --- | --- | --- | --- |
|   |   |   |   |   |   |

### 7.4 Migration and Reconciliation

<!-- Conditional. Plan extraction, mapping, cleansing, trial runs, final migration and reconciliation. Define tolerances, exception ownership, sign-off and the link to rollback in 10.8. -->

## 8. Reporting, Analytics and AI

<!-- Conditional. Select reporting, analytics and AI independently. Describe required business decisions and outputs. Include models and model operations only when in scope. -->

### 8.1 Reporting and Analytics Use Cases

<!-- Identify the user, decision, inputs, expected outcome and success measure for each reporting, analytics or AI use case. Distinguish standard reports from model-based outputs. -->

### 8.2 AI Models, Language Coverage and Evaluation

<!-- Conditional. For AI, explain selection or configuration, language coverage, representative evaluation data, quality thresholds, limitations and handling of uncertain outputs. -->

### 8.3 Dashboards, Reports, and Decision Support

<!-- Conditional. Define audiences, indicator sources and calculations, refresh frequency, filters, access, drill-down, alerts and actions. Explain reconciliation and business approval. -->

### 8.4 AI Governance and Model Operations

<!-- Conditional. Define review by people, traceability, data protection, monitoring, escalation, model versioning, drift detection and rollback for in-scope AI. -->

## 9. Cybersecurity, Privacy, and Regulatory Compliance

<!-- Describe the safeguards and applicable obligations governing delivery, information handling, and service operation. -->

### 9.1 Applicable Standards and Client Policies

<!-- Map applicable tender controls and client policies to the proposed measure, accountable party and evidence. Distinguish proof supplied with the bid from proof due during delivery. -->

| Control and source | Applicability | Implementation | Owner | Evidence |
| --- | --- | --- | --- | --- |
|   |   |   |   |   |

### 9.2 Identity, Access, and Data Protection

<!-- Explain access controls, privileged access, encryption, confidentiality, and protection of sensitive information. -->

### 9.3 Secure Development and Security Assurance

<!-- Conditional. Describe security reviews, vulnerability assessment, penetration testing, remediation, and security approval before release. -->

### 9.4 Environment Security and Auditability

<!-- Describe environment protection, logging, audit evidence, monitoring, and the allocation of security responsibilities. -->

### 9.5 Personnel Security and Confidentiality

<!-- Conditional. Describe role-based screening, confidentiality commitments, security induction and removal of access. Refer to section 12 for workforce eligibility and localization. -->

### 9.6 Privacy Operations and Data Disposal

<!-- Conditional. Map data requests, incident notices, retention and transfers to triggers, deadlines, owners and records. Define return or deletion, backup treatment, exceptions and exit evidence in 15.4. -->

| Obligation | Trigger | Action and deadline | Owner | Evidence |
| --- | --- | --- | --- | --- |
|   |   |   |   |   |

## 10. Delivery Methodology and Project Governance

<!-- Explain how work will be organized, controlled, reviewed, and approved throughout the engagement. -->

### 10.1 Mobilization and Initial Transition

<!-- Describe access readiness, incumbent cooperation, inventory, baseline assessment and start conditions. Show how live services continue during takeover and refer to 10.8 for transition decisions. -->

### 10.2 Delivery Phases and Approval Gates

<!-- Define each applicable phase, its activities, outputs, dependencies, and approval or exit criteria. -->

### 10.3 Development and Release Lifecycle

<!-- Conditional. Explain backlog and change control, iterative delivery, repositories, build checks, deployment, release approval and rollback. Link the live transition plan in 10.8. -->

### 10.4 Governance and Responsibility Matrix

**Tag:** Decision Rights

<!-- Define governance forums, decision rights and escalation routes. Complete the responsibility matrix. Describe what each party does in its column and write “None” where a party has no duty. Add, split or remove rows to fit the scope. Fill the category in every row and keep the rows of one category together. The support, operations and maintenance rows must agree with 14.1. Put dated inputs in 16.2. -->

| Category | Activity | {service-provider} | Client | Third party |
| --- | --- | --- | --- | --- |
| Governance | Project management and reporting |   |   |   |
| Governance | Steering and escalation |   |   |   |
| Governance | Risks and issues |   |   |   |
| Governance | Change requests |   |   |   |
| Requirements and design | Requirements |   |   |   |
| Requirements and design | Solution architecture |   |   |   |
| Requirements and design | UX and UI design |   |   |   |
| Development and integration | Development |   |   |   |
| Development and integration | Integration with client systems |   |   |   |
| Development and integration | Data migration |   |   |   |
| DevOps and environments | Environments and access |   |   |   |
| DevOps and environments | Hosting, infrastructure and licences |   |   |   |
| DevOps and environments | Source control and CI/CD pipeline |   |   |   |
| DevOps and environments | Monitoring and logging setup |   |   |   |
| Security and compliance | Security controls and hardening |   |   |   |
| Security and compliance | Security testing and fixes |   |   |   |
| Security and compliance | Privacy and regulatory compliance |   |   |   |
| Testing and acceptance | System testing |   |   |   |
| Testing and acceptance | Performance testing |   |   |   |
| Testing and acceptance | User acceptance testing |   |   |   |
| Testing and acceptance | Deliverable acceptance |   |   |   |
| Deployment and release | Release approval (go or no-go) |   |   |   |
| Deployment and release | Production deployment |   |   |   |
| Deployment and release | Cutover and rollback |   |   |   |
| Deployment and release | Stabilization after go-live |   |   |   |
| Training and handover | Training |   |   |   |
| Training and handover | Documentation and knowledge transfer |   |   |   |
| Training and handover | Handover and exit |   |   |   |
| Support | L1 support |   |   |   |
| Support | L2 support |   |   |   |
| Support | L3 support |   |   |   |
| Support | Major incidents |   |   |   |
| Operations and maintenance | Operations |   |   |   |
| Operations and maintenance | Backup and recovery |   |   |   |
| Operations and maintenance | Preventive maintenance |   |   |   |
| Operations and maintenance | Corrective maintenance |   |   |   |
| Operations and maintenance | Enhancements |   |   |   |
| Operations and maintenance | Warranty |   |   |   |

### 10.5 Communication and Progress Reporting

<!-- Specify reporting frequency, meeting cadence, progress measures, action tracking, and stakeholder communication channels. -->

### 10.6 Change and Configuration Management

<!-- Describe how changes are assessed, authorized, recorded, and reflected in scope, schedule, deliverables, and commercial baselines. -->

### 10.7 Work Orders and Scope Activation

<!-- Conditional. Distinguish callable scope from authorized work. Show request, approval, capacity, start trigger, change control, prevention of double counting, acceptance and closure for each order. -->

### 10.8 Cutover, Stabilization and Service Transition

<!-- Conditional. Plan rehearsal, live-service continuity, go/no-go authority, cutover checks, rollback triggers, stabilization coverage, exit measures and transfer to the service owner. -->

| Stage | Entry criteria | Action | Decision owner | Exit or rollback criteria |
| --- | --- | --- | --- | --- |
|   |   |   |   |   |

## 11. Project Timeline and Milestones

<!-- Present a feasible delivery schedule linking activities, resources, dependencies, and client approvals. -->

### 11.1 Duration, Start Trigger, and Planning Basis

<!-- Define T0 once. T0 is the kickoff or agreed start date after signature, unless the tender sets another trigger. List what must be ready before kickoff and state that a late item moves T0. Give every later date as T0 plus a duration. Then state the engagement duration, working calendar and planning assumptions. -->

### 11.2 Phased Schedule and Dependencies

<!-- Show sequence, overlaps, critical dependencies, client review windows and resource demand. Reconcile dates and quantities with the deliverable register and team allocation. -->

### 11.3 Milestones and Client Approvals

<!-- Link each milestone to its date or trigger, prerequisites, deliverable, decision owner, required client inputs and approval evidence. Set each deliverable's due date in 5.3 earlier than its milestone, allowing for the review period in 5.4. -->

| Milestone | Timing | Prerequisite | Deliverable | Approval |
| --- | --- | --- | --- | --- |
|   |   |   |   |   |

### 11.4 Schedule Control and Closure

<!-- Explain how schedule variance is managed and when final handover, closure, and end-of-engagement transition occur. -->

## 12. Proposed Team and Resource Management

<!-- Demonstrate that the proposed team has the capacity, qualifications, organization, and continuity needed to deliver the scope. -->

### 12.1 Delivery Organization and Locations

<!-- Present the team structure, reporting relationships, delivery locations, and division between onsite and remote work. -->

### 12.2 Role Coverage and Qualifications

<!-- Map roles to duties, experience, qualifications, eligibility and certifications. Address applicable workforce localization and local content commitments with evidence in 20.6. -->

### 12.3 Staffing and Capacity Plan

<!-- Show role counts, effort, availability, locations, allocations by phase, concurrent work and continuity cover. Reconcile staffing and any localization targets with the schedule and supporting evidence. -->

| Role | Count | Allocation and period | Location | Evidence |
| --- | --- | --- | --- | --- |
|   |   |   |   |   |

### 12.4 Recruitment, Call-Off, and Candidate Approval

<!-- Conditional. Describe resource requests, sourcing, screening, interviews, client approval, and fulfillment of call-off assignments. -->

### 12.5 Onboarding and Working Arrangements

<!-- Conditional. Describe induction, access provisioning, working hours, attendance, leave cover, tools and workplace readiness where relevant to the staffing model. -->

### 12.6 Performance, Retention, and Replacement

<!-- Conditional. Explain performance reviews, development, retention, replacement approval, overlap and continuity where personnel obligations apply. -->

### 12.7 Team Profiles and Supporting CVs

<!-- Summarize proposed personnel or role profiles and reference the full CVs and qualifications, clearly identifying any pending nominations. -->

## 13. Quality Assurance, Testing, and Acceptance

<!-- Explain how deliverables and services will be verified against requirements and approved for use. -->

### 13.1 Quality Management and Responsibilities

<!-- Define quality ownership, review practices, quality gates, and the evidence maintained throughout delivery. -->

### 13.2 Verification and Test Coverage

<!-- Identify the acceptance check, requirement and deliverable. State the verification method, pass condition, owner and record. Give every deliverable in 5.3 a check here, including documents and handover. Distinguish technical checks, user acceptance and operational readiness. Post-launch outcomes are measured in 4.3. Cover relevant integration, accessibility, security, performance, data, model and service checks. -->

| Acceptance check | Requirement and deliverable | Verification | Pass condition | Owner | Record |
| --- | --- | --- | --- | --- | --- |
|   |   |   |   |   |   |

### 13.3 Test Execution and Defect Management

<!-- Describe test environments, data, automation, defect classification, remediation, and retesting where technical testing is required. -->

### 13.4 User Acceptance and Release Readiness

<!-- Identify acceptance participants, entry and exit criteria, unresolved-defect rules, retest requirements and release authority. Reference deliverable-specific criteria in 13.2. -->

### 13.5 Quality Evidence and Reporting

<!-- Distinguish bid evidence, future sign-off and results measurable only after launch. Say what a passed check proves and what only live results can show. Give the dates of the first and main outcome reviews, who decides and which records are kept. Reference the measures, targets and owners in 4.3 without repeating them. -->

## 14. Operations, Maintenance, Support, and Service Levels

<!-- Section 14.1 is required even when no ongoing support is offered. The rest is conditional. Define the actual service period and boundaries. Distinguish warranty or stabilization from ongoing managed services and identify who assumes support at each transition. -->

### 14.1 Service Scope and Support Boundaries

<!-- State a position for every row. Write “In scope”, “Optional” or “Out of scope” in Status, name the owner, and give the period, hours and limits. Confirm the position with the bid owner when the tender is silent. Add rows for split periods or extra services. Price optional items only in the financial proposal. Describe the handover between warranty and ongoing support. -->

| Service | Status | Owner | Period and coverage |
| --- | --- | --- | --- |
| L1 support |   |   |   |
| L2 support |   |   |   |
| L3 support |   |   |   |
| Operations |   |   |   |
| Preventive maintenance |   |   |   |
| Corrective maintenance |   |   |   |
| Enhancements |   |   |   |
| Warranty |   |   |   |

### 14.2 Service Desk and Ticket Lifecycle

<!-- Describe request intake, categorization, prioritization, assignment, resolution, closure, and associated communication. -->

### 14.3 Service-Level Agreement

<!-- This section is the home for live service levels. Give service, priority, coverage calendar, response, restoration and resolution targets. State measurement rules, start and stop events, exceptions, evidence and applicable remedies without bid prices. -->

| Service and priority | Coverage | Response | Restoration and resolution | Measurement | Exclusions |
| --- | --- | --- | --- | --- | --- |
|   |   |   |   |   |   |

### 14.4 Escalation and Major Incident Management

<!-- Explain operational escalation, emergency coverage, major incident coordination, and root-cause follow-up. -->

### 14.5 Monitoring, Maintenance, and Recovery

<!-- Describe monitoring, patching, backups, recovery objectives, restoration tests, continuity exercises, owners and evidence. Reconcile commitments with 6.6 and the approved service scope. -->

### 14.6 Service Reporting and Continuous Improvement

<!-- Define service dashboards, periodic reviews, SLA reporting, improvement actions, and coordination between operations and development teams. -->

## 15. Training, Knowledge Transfer, and Handover

<!-- Explain how client teams will gain the knowledge, documentation, and ownership needed to use and sustain the delivered services. -->

### 15.1 Training Audiences and Plan

<!-- For each audience give the learning goal, method, materials, date, practical exercise, pass condition and evidence. Show how participants demonstrate ability beyond attendance. -->

| Audience | Objective | Exercise | Timing | Pass condition | Evidence |
| --- | --- | --- | --- | --- | --- |
|   |   |   |   |   |   |

### 15.2 Technical and Operational Knowledge Transfer

<!-- Describe practical transfer activities for administrators, support teams, developers, and other designated service owners. -->

### 15.3 Adoption and Organizational Change

<!-- Conditional. Explain user communications, readiness assessment, stakeholder engagement, and measures supporting adoption of new ways of working. -->

### 15.4 Documentation, Ownership Transfer, and Exit

<!-- Specify the transfer inventory, manuals, runbooks, code, configurations, access, ownership and exit checks. Include continuity, recipient sign-off and applicable data return or deletion evidence. -->

## 16. Assumptions, Dependencies, Exclusions, and Risks

<!-- Make the proposal's delivery boundaries and uncertainties explicit so they can be evaluated and managed. -->

### 16.1 Proposal Assumptions

<!-- State the assumptions that affect scope, solution, resources and schedule. Identify their basis and effect. Resolve material questions before release and disclose relevant qualifications. Mark figures that {service-provider} sets itself as proposed, here and wherever they appear. -->

### 16.2 Client Responsibilities and External Dependencies

<!-- List each input the plan relies on, such as access, environments, approvals, designs, data and third-party interfaces. Name one owner and a date as T0 plus a duration. State whether a delay moves T0 or a named milestone, and by how much. A late input needed before kickoff moves T0. After kickoff T0 stays, and the affected milestone and later work move day for day unless the row states another effect. Record the new dates through change control in 10.6. -->

| Dependency | Owner | Needed by | Affects T0 or milestone | Effect on ETA if late |
| --- | --- | --- | --- | --- |
|   |   |   |   |   |

### 16.3 Qualifications

<!-- State each qualification, the affected clause, its consequence and any alternative. Link to 18.2 and distinguish a {service-provider} position from a buyer-approved change. Reference 5.2 for exclusions and 14.1 for support limits without repeating them. -->

### 16.4 Risk and Issue Register

<!-- Record key risks and issues with probability or status, impact, owner, mitigation, contingency, and escalation arrangements. -->

| Risk or issue | Likelihood or status | Impact | Mitigation and contingency | Owner |
| --- | --- | --- | --- | --- |
|   |   |   |   |   |

## 17. Company Profile, Relevant Experience, and Partnerships

<!-- Lead with evidence of comparable work and delivery capacity. Keep corporate history brief and include only relevant, permitted proof. -->

### 17.1 Company Overview and Delivery Capabilities

<!-- Summarize the legal identity, background, operating locations, relevant services, and delivery capacity of {service-provider}. -->

### 17.2 Relevant Projects and Case Studies

<!-- Describe comparable projects, the actual role of {service-provider}, dates, scale, verified outcomes and relevance to this tender. Link each case to evidence in 20.4. -->

### 17.3 Project Values, References, and Completion Evidence

<!-- Conditional. Include historical contract values only if requested and permitted in this file. Link references, contracts and completion evidence to the relevant cases. -->

### 17.4 Technology Partnerships and Authorizations

<!-- Identify relevant partners, certifications, product authorizations, and each partner's proposed contribution, supported by current evidence. -->

### 17.5 Facilities and Delivery Readiness

<!-- Conditional. Demonstrate required office availability, workspace capacity, security arrangements, and legal rights to use the proposed facilities. -->

## 18. Requirement Compliance and Response Matrix

<!-- Record eligibility, scoring and evidence needs at intake. Complete this matrix from the detailed response and check every reference in the final package. -->

### 18.1 Requirement-by-Requirement Response

<!-- For each product and clause give a substantive answer or point to the exact retained response and required proof. Follow the buyer’s status labels. Separate evidence due with the bid from future acceptance records. A link back to this row, an excluded section or an inapplicable schedule cannot satisfy an obligation. Check the buyer’s final copy. -->

| Clause and source | Response | Status | Section or page | Evidence |
| --- | --- | --- | --- | --- |
|   |   |   |   |   |

### 18.2 Deviations and Clarifications

<!-- Disclose partial compliance, deviations, formal clarifications and their effects. Cite authoritative decisions. Keep internal tasks separate and resolve material evidence gaps before release. -->

### 18.3 Submission Evidence Register

<!-- List the evidence due with the bid, the correct file, location, signature status and deadline. Recheck any attachment that changes after review. Identify future records separately. -->

| Document | Requirement | Submission file | Location | Status |
| --- | --- | --- | --- | --- |
|   |   |   |   |   |

### 18.4 Evaluation Criteria and Evidence Guide

<!-- Conditional. Separate pass/fail gates from scored criteria. Show published weights, concise answers, precise locations and supporting attachments. Derive one guide from 18.1 and place it where allowed. Omit internal scores. -->

| Criterion | Gate or weight | Answer | Page or table | Attachment |
| --- | --- | --- | --- | --- |
|   |   |   |   |   |

## 19. Financial Proposal and Commercial Terms

<!-- Conditional. Present the priced offer and commercial basis in the location and format required by the tender. -->

### 19.1 Financial Introduction and Offer Basis

<!-- Identify the scope, proposal version, currency and commercial model. Reconcile quantities, service periods and deliverables with the approved scope before pricing. -->

### 19.2 Pricing Methodology

<!-- Explain the basis for lump-sum, unit-rate, recurring service, resource-rate, or cost-plus pricing, including relevant cost inclusions. -->

### 19.3 Priced Bill of Quantities or Rate Card

<!-- Use the buyer's prescribed price form unchanged where supplied. Otherwise give descriptions, units, quantities, durations, approved unit prices and extended totals reconciled to scope. -->

| Item | Unit | Quantity | Period | Unit price | Total |
| --- | --- | --- | --- | --- | --- |
|   |   |   |   |   |   |

### 19.4 Price Summary and Taxes

<!-- Show subtotals, discounts if applicable, taxes, and the total offer value with explicit currency and tax treatment. -->

| Component | Currency | Amount | Basis |
| --- | --- | --- | --- |
|   |   |   |   |

### 19.5 Payment Terms and Invoice Evidence

<!-- Define payment milestones or billing periods, invoice approval evidence, payment timing, and attendance or service reconciliation where applicable. -->

| Milestone or period | Amount or share | Invoice evidence | Due date or trigger |
| --- | --- | --- | --- |
|   |   |   |   |

### 19.6 Commercial Assumptions and Price Adjustments

<!-- State the pricing boundaries, included expenses, licensing treatment, and agreed treatment of changes in scope, volume, or resource demand. -->

### 19.7 Offer Validity, Guarantees, and Other Terms

<!-- State the validity period, required guarantees or evidenced exemptions, and other tender-specific commercial conditions. -->

## 20. Appendices and Supporting Documents

<!-- Collect detailed evidence and supporting material that would interrupt the main proposal narrative, using consistent appendix identifiers. -->

### 20.1 Glossary and Acronyms

<!-- Define specialized terms and abbreviations used in the proposal, with bilingual equivalents where needed. -->

### 20.2 Detailed Team CVs and Role Profiles

<!-- Attach the full candidate CVs, role descriptions, qualifications, and certifications referenced in Section 12. -->

### 20.3 Corporate and Statutory Documents

<!-- Attach the required registrations, licenses, tax certificates, insurance or social insurance documents, and eligibility evidence. -->

### 20.4 Project References and Partner Evidence

<!-- Attach referenced completion certificates, permitted contract evidence, client references, and partnership or authorization documents. -->

### 20.5 Detailed Technical and Operational Schedules

<!-- Attach supporting designs, detailed plans, SLA reporting forms, and operational templates referenced by the main proposal. -->

### 20.6 Tender Forms and Declarations

<!-- Conditional. Include the required disclosure, confidentiality, workforce, local content and other prescribed forms in the correct file. Reference signed forms once without duplicating declarations. -->

### 20.7 Commercial Supporting Schedules

<!-- Conditional. Include required pricing forms, rate cards, invoice schedules and guarantee evidence here. Check each file against the approved offer. Recheck any replacement and confirm signature status before release. -->

## 21. Declaration and Proposal Acceptance

<!-- Conditional. Include only required declarations and authorization records. Cross-reference the prescribed submission letter where it covers the same obligation. -->

### 21.1 Service Provider Declaration and Authorized Signature

<!-- Provide the required statement of commitment, authorized representative details, signature, date, and company stamp where requested. -->

### 21.2 Client Acceptance

<!-- Conditional. Omit from publication unless the buyer explicitly requests a client acceptance block. When requested, identify the proposal version and provide fields for the authorized signatory and date. -->
