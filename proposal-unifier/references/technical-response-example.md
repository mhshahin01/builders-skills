# From a tender requirement to a technical response

**Worked example for proposal authors**  
This fictional example illustrates the level of detail an evaluator can verify. The reference numbers, roles and proposed approach belong to the example only.

## Tender clause 4.2 | Request tracking

Applicants must be able to view the current status and history of their own service requests in Arabic and English. Changes made by a case officer must appear within five minutes.

## Business problem behind the clause (§4.2)

Before proposing anything, the proposal states the problem the clause exists to solve, without naming a portal or any technology.

> Applicants cannot see where their service requests stand once submitted. They phone or visit the service centre to ask, and case officers interrupt casework to answer. The tender's background section (SRC-001, p. 3) reports that status enquiries are the largest category of inbound calls. *Verified fact.* The root cause is that status changes are recorded only inside the case management system and are not shared with applicants; long waiting times are a symptom. *Inferred from SRC-001 §2 and the buyer's published clarification answer 4.* If nothing changes, call volumes grow with demand and case officers keep losing time to enquiries. The tender gives no call-volume baseline, so the proposal records a clarification (Q-007) instead of estimating one.

| Problem ID | Problem / Pain Point | Affected Stakeholders | Business Impact | Evidence / Source | Related Objective |
| --- | --- | --- | --- | --- | --- |
| PRB-001 | Applicants cannot see the current status or history of their own requests | Applicants; case officers who answer status calls | Avoidable calls and visits, officer time lost to enquiries, lower applicant satisfaction | SRC-001 p. 3 (fact); call volume unknown, `[NEEDS CLARIFICATION Q-007: How many status enquiries did the service centre log in each of the last 12 months?](../../open-items.md)` | OBJ-001 |
| PRB-002 | Paper status letters are posted only at final decision | Applicants awaiting decisions | Postage cost and late awareness of missing documents | SRC-001 p. 4 (fact) | Outside proposed scope: letters remain a client process |

## Objective and business outcome (§§4.3 and 13.5)

| Objective ID and objective | Problems addressed | Baseline | Target | Measure, method and source | Frequency | Owner |
| --- | --- | --- | --- | --- | --- | --- |
| OBJ-001 Reduce the need to call about request progress | PRB-001 | First complete month before launch, collected under Q-007 | Agree at the baseline review | Status enquiries per 100 active requests. Divide logged status calls by distinct active requests in the same month and multiply by 100. Report months without active requests separately. | Monthly from the first full month after launch | Client service owner |

Section 13.5 gives only the review dates, the decision owner and the records kept.

The missing call volume goes to the buyer as Q-007 in `open-items.md`. Only the first four columns are sent.

| Clarification ID | Clarification category | Clarification description | Clarification details | Clarification answer | Answer source | Affected sections | Sent | Status |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| Q-007 | Scope & Requirements | How many status enquiries did the service centre log in each of the last 12 months? | Tender background section, page 3: status enquiries are the largest category of inbound calls. No volumes are given. | Pending | - | 4.2, 4.3 | Round 1, 2026-11-20, portal inquiry 4 | Sent |

The proposed metric uses case and contact logs. Check that both sources cover the same service and period before comparing results. A passing timing test establishes that updates appear within five minutes. The call records show whether applicants still need help.

## Proposed response

The tracking capability addresses PRB-001 and OBJ-001. Applicants sign in, select a request and see its current status and a dated history in their chosen language. The case management system remains the source of record. The portal checks ownership before showing a request, including when a user follows a direct link.

We propose to read the latest status and history from the existing case system when the applicant opens or refreshes a request. An open request page will also refresh automatically. This approach avoids maintaining a second case history, but increases read traffic and depends on the availability of the case system. If the source is unavailable, the portal will mark the information as unavailable and offer a retry. It will never present an old status as current.

The integration lead will verify that the case system exposes ownership, status history and change timestamps. The service owner will confirm the bilingual status labels. During design, the team will agree the refresh interval and check that source processing, refresh and display time together fit within the five-minute limit. These dependencies need confirmation before the bidder makes an unconditional commitment.

## Acceptance plan

For REQ-001, clause 4.2, the portal team supplies DEL-001, the request tracking feature. The service owner reviews AT-001 through AT-004 against the source records before accepting the feature.

| Obligation | Proposed check and pass condition | Evidence to produce during delivery |
|---|---|---|
| AT-001 Correct status and history | Compare a request with multiple changes against its source record. The current status, sequence and dates must match. | Source comparison and test record |
| AT-002 Owner-only access | Sign in as a second applicant and open the same request by direct link. No details or history may be disclosed. | Access test results using test accounts |
| AT-003 Arabic and English | Switch language on the same request. Both views must show the same history with the approved labels and correct reading direction. | Bilingual review checklist and sample screens |
| AT-004 Five-minute limit | Record the time of each saved change and its first correct display on an already-open page. Every measured change must appear within five minutes under the agreed test conditions. | Timestamped results, workload description and exceptions |

## How the proposal fits together

| Proposal location | What the evaluator finds |
|---|---|
| §§3.1, 4.2 and 4.3 Problem and objectives | PRB-001 with evidence and the Q-007 marker for the missing baseline, OBJ-001 with its measure, and a one-sentence summary in 3.1. |
| §5.3 Deliverable register | DEL-001 request tracking feature, owned by the portal delivery lead, due for user acceptance testing before launch. It cites AT-001 through AT-004. The client service owner accepts the feature. |
| §5.2 In scope and out of scope | Request status and history are in scope. Paper status letters are out of scope and stay with the client, as in PRB-002. |
| §10.4 Responsibilities | The bidder builds the feature and runs AT-001 through AT-004. The client confirms the status labels and accepts the feature. The case-system owner provides access and timestamps. |
| §§6.2, 6.6 and 7.3 Solution and integration | Request-tracking capability citing PRB-001 and OBJ-001, user journey, timing budget, source dependency, failure behavior and design tradeoff. |
| §§9.2 and 13.2 Access and verification | Ownership enforcement and the four acceptance checks above. |
| §13.5 Outcome review | Dates of the first and later reviews of OBJ-001, who decides and the records kept. The measure itself is in 4.3. |
| §11.1 T0 | T0 is the agreed kickoff date. Named client owners are needed before it, and a delay in naming them moves T0. |
| §14.1 Support position | A status, owner and period for each support level, operations, maintenance and warranty. The tender clause does not mention support, so the bid owner is asked first. |
| §16.2 Dependencies | Case-system access, timestamp availability and approved labels. Each has an owner, a date counted from T0, and moves the design or test milestone day for day if late. |
| §18.1 Compliance response | Clause 4.2, a short answer, the exact response and test references, and the status supported by the evidence. Use the buyer's status labels. |

**Evidence at bid time** includes the proposed design, ownership model and test plan. **Evidence at acceptance** includes the executed checks and the service owner's decision. If the tender requires a demonstration or proof of an existing capability at bid time, provide that evidence separately.
