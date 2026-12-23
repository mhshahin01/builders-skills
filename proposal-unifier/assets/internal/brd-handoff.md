# [Project or product] | Proposal to BRD handoff

**Optional internal handoff.** If a Business Requirements Document (BRD) is needed, save a copy at `proposal/internal/brd-handoff.md`. Complete that copy and give it to the BRD author with the referenced sources. Keep this file out of combined proposals and client submissions.

**For the BRD author.** Use this handoff as the starting point for the requested BRD scope. Verify each commitment against the governing documents. Preserve source IDs, mark unconfirmed inputs and carry unresolved questions into the open items. A bid or an award alone does not activate a conditional work order.

## Baseline and sources | BRD 00

| Field | Value |
| --- | --- |
| Client, project and tender | [Names, reference, product or work order covered] |
| Proposal baseline | [Technical proposal file, version, date and draft or approval status] |
| Governing baseline | [Bid, award, signed contract or work order, with version, effective date, stated precedence and any changes to the proposal] |
| BRD request | [Create or update, intended scope, existing BRD link and version if any] |
| Handoff | [Prepared by, product manager, business owner and UTC update time] |
| Source material | [Relative links to source and requirement registers, relevant annexes, amendments, decisions and pre-BRD if available] |
| Changes since last handoff | [Changed or superseded requirements and affected business outcomes] |

## Business problems | BRD 01 and 02

Carry each problem from proposal §4.2 into the BRD "Background and Context / Problem Statement", "Challenges" and "Facts" sections. Keep each PRB ID and its original evidence and objective links. Mark each statement as a verified fact with its source, an assumption or an inferred problem. Problems marked outside the proposed scope stay listed with their reason.

| Problem ID and statement | Affected personas | Current-state limitations and root causes | Business impact and evidence | Consequences of inaction | Related objectives | Assumptions and open questions |
| --- | --- | --- | --- | --- | --- | --- |
| [PRB ID and problem in the client's terms, independent of the solution] | [Personas from BRD 04 and how each experiences the problem] | [Process, system, capability or operating-model limitations; known causes as distinct from symptoms] | [Operational, financial, customer, productivity, scalability, compliance or risk impact with metric, magnitude and SRC locator] | [What happens if unresolved, with source or marked as inferred] | [OBJ IDs from §4.3, or outside proposed scope with reason] | [Assumption IDs, Q IDs and what evidence is still missing] |

## Business need | BRD 01 to 03

- **Current situation** [Current services, users, systems and journey from proposal §4.1, with evidence]
- **Desired outcome** [OBJ ID, business objective, problems addressed, measure, baseline, target, measurement period, owner and source from §4.3]
- **Business vocabulary** [Term, meaning, key states and permitted transitions]
- **Facts and assumptions** [Separate verified facts from planning assumptions, constraints and risks in §16. Cite sources and owners]
- **Dependencies** [Required input or approval from §16.2, hard or soft dependency, owner, status, affected goal, when needed, effect on T0 or a milestone, and source]

## Scope and authority | BRD 04 and 12

Use one row per selected requirement. Give its REQ ID and original SRC locator in the first column, and the DEL and AT references in the proposal column where applicable. Retain the product name with the original clause ID, even if the same ID appears in another annex. Keep exact quantities, units, dates, triggers and exceptions. Flag conflicts with references to both sources.

| Requirement and original source | Business capability or boundary | Proposal reference | Scope and timing | Delivery authorization |
| --- | --- | --- | --- | --- |
| [REQ ID, product, SRC ID, version, original clause and page] | [What the user must be able to do or what is excluded] | [§, DEL and AT IDs and any deviation] | [Included, excluded, conditional or future, with stated phase or period] | [Authorizing SRC ID, clause, date and scope, or Pending] |

Separate tender obligations, {service-provider} proposals and client decisions. For call-off services, identify which work orders activate which scope. Carry exclusions from §5.2 and support positions from §14.1. Record exclusions and future options separately from work the client has authorized.

## Personas and journeys | BRD 04 to 07

Repeat the following block for each distinct user goal, grouped by primary persona. Link related requirement IDs. Keep existing BRD use case IDs where available. Use the same persona order in the journey overview (05), individual persona files (06a onward) and actor matrix (07).

### [Persona] | [Goal]

| Input | Business detail |
| --- | --- |
| Traceability | [PRB and OBJ IDs, requirement IDs, existing use case ID if any, source or decision for exceptions] |
| Actors and purpose | [Primary role, access rights, supporting roles, external parties and benefit] |
| Start | [Trigger and preconditions] |
| Main flow | [Ordered user actions and observable service responses through completion] |
| Alternatives and failures | [Branch point, user-visible outcome and recovery or escalation] |
| Business rules | [Eligibility, limits, approvals, exceptions and resulting state] |
| Acceptance | [AT ID, starting condition, action, observable result, pass condition, evidence and accepting role] |
| Planning inputs | [Source-stated phase, priority and complexity. Preserve any roadmap period. Mark estimates as proposed] |
| Future enhancements | [Deferred ideas and their source, separate from committed scope] |
| User experience | [Approved screens or references, required channels and user-visible constraints for this journey] |

## Shared expectations | BRD 08 to 11

| Destination | Input | Affected requirement IDs and source |
| --- | --- | --- |
| 08 Integrations | [Partner, purpose, information, direction, criticality and owner] | [IDs and locator] |
| 09 Reporting | [Report, business question, audience, frequency and format] | [IDs and locator] |
| 10 Service quality | [Business expectation, measurable limit, measurement window, exceptions and evidence] | [IDs and locator] |
| 11 User experience | [Channels, languages, accessibility, device needs and design references] | [IDs and locator] |

## Technical inputs for the SDD | BRD 12

Keep technical mandates in the appendix for the Solution Design Document (SDD). Preserve the original wording and distinguish mandates from {service-provider} design options. Leave proposal pricing and internal costing out of the handoff.

| Verbatim mandate or link to a proposed design | Source version and location | Status and related requirement IDs |
| --- | --- | --- |
| [Statement or reference] | [Document, page and clause] | [Mandated or proposed, IDs] |

## Decisions and unresolved questions | BRD 13, 14 and decision log

Link prior decisions to their evidence. Keep one unanswered question per row. Carry unresolved matters into the BRD without inferring approval.

| Proposal item and affected requirements | Confirmed decision or precise question | Owner and status | Evidence or next action |
| --- | --- | --- | --- |
| [Q or CF ID, requirement IDs] | [Decision or question and impact on the journey] | [Decider, status and date if settled] | [Decision reference or evidence needed and by when] |

## Handoff check

- [ ] Every business problem in the selected scope maps to an objective and at least one requirement or journey, or is recorded as outside the proposed scope.
- [ ] Every business requirement in the selected scope maps to a journey, shared expectation, explicit exclusion or open question.
- [ ] Source links open for the BRD author. The source and proposal versions match the scope being handed over.
- [ ] Every outcome has an owner, a measurement plan and an acceptance reference where applicable. No pricing or internal costing is included.
- [ ] The handoff distinguishes mandatory obligations, proposed choices, authorized work and items awaiting a decision.
