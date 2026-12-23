# Review, clarification and submission readiness

## Clarification loop

Ask only for unresolved decisions that affect scope, source authority, commitments, eligibility, price or submission. Ask the bid owner in small batches of up to three focused questions. Ask a precise question when the answer changes source authority, scope, design, staffing, duration, service level, price, contractual obligations, eligibility or submission format. Reuse settled facts. Register each question with the exact answer needed in the [buyer or internal register](records.md#buyer-clarifications). Keep options and tradeoffs in the internal register or the decision log, never in the buyer columns. Preserve the competing sources and the decision's precise scope.

Record decisions with their source and UTC time. Update every affected chunk, matrix, schedule and requested BRD handoff. Preserve superseded history internally. A draft may contain linked questions. State the resulting commitment in the client copy and retain material deviations in 18.2.

## Review sequence

1. Run `python scripts/validate_proposal.py <RFP>/proposal` at each checkpoint and after every merge or mapped export. Correct failures, review partial results and distinguish planned later work from missing material in completed sections.
2. Review the actual sources and response afresh. If an independent reviewer participated, identify that review accurately. Otherwise label the pass as self-review.
3. Before a submission-ready claim, run `python scripts/validate_proposal.py <RFP>/proposal --release` and inspect the actual submission files for completeness, authorized claims, evidence, privacy, searchable text, RTL layout where applicable, diagrams and price separation. Recheck affected items and revalidate after any change or correction. A mechanical pass cannot establish that an answer is accurate, convincing or approved. Compare the governing source against the register line by line, including annexes. Inspect `Rows for manual comparison` in the validation results. Record the governing clause and your finding in the existing review checklist for grouped clauses, ranges and compound measures. Check exact quantities and time limits in the solution and tests. Verify the specific acceptance scenario for each requirement even when several checks share one deliverable.
4. Check every `Rows for manual comparison` and `for manual review` list ([lists](scripts-and-checks.md#lists-for-manual-review)) against the sources. Record the files, scope, result and evidence of each check in the [review checklist](records.md#review-checklist). The manual review lists keep the result `Not run` after you review them, so record your finding for each in the checklist. Explain every warning or skipped check that affects readiness. Never treat an unperformed check as a pass.

## What the reviewer must verify

| Area | Check |
| --- | --- |
| Sources and identity | Confirm versions, precedence, amendments, language, unread passages, client identity, service provider entity, tender reference, dates and submission file requirements. |
| Eligibility and scoring | Follow each pass/fail condition and scored criterion from the tender to a specific answer and actual proof. Verify published weights, thresholds and denominators. Check that the guide in 18.4 matches 18.1. |
| Problem framing | Check 3.1 and 4.2 against the sources. Each problem is stated without the solution, separates symptoms from causes, labels facts, assumptions and inferences, cites evidence or an answered clarification, and links to an objective or an explicit out-of-scope reason. Reject invented baselines, losses or benefits, generic marketing claims and problems that merely restate the requested solution. Follow each in-scope problem to the solution sections, deliverables, acceptance and success measures. |
| Technical completeness | For each material obligation, locate the answer in an included section or attachment for the correct audience. Check the method, design basis, tradeoff, owner, timing, dependency, exceptions and acceptance evidence. Work through `Requirement items for manual review`: add each missing item to the response, or note where different words already cover it. The list compares words only, so also read the numbers and conditions. Reject circular references and ID-only coverage. |
| Scope and delivery | Reconcile 5.3 and 5.5 with the schedule, staffing and tests. Work through `Review time for manual review`, so that every deliverable is due early enough for its review and correction. Check that each figure the service provider sets itself is marked as proposed. Distinguish activated work from options. Check work-order approval, migration rehearsal, rollback and transition ownership where applicable. |
| Delivery boundaries | Read 5.2, 10.4, 11.1, 14.1 and 16.2 together. Each exclusion appears once, in 5.2, and no other section promises it. Every support position comes from the tender or a recorded decision. The L3, operations and maintenance positions agree with the team, service levels and price. The support, operations and maintenance rows of 10.4 give no party a duty that 14.1 puts out of scope. T0 has one definition, and dates are counted from it. Nothing needed before T0 is produced by a later phase. Every client or third-party prerequisite in 11.2 and 11.3 has a row in 16.2. Resolve each item under `Schedule prerequisites for manual review`, or note that it is the service provider's own work. Each dependency names one owner and how far it moves T0 or a milestone if late, and matches the schedule in 11.2 and the risks in 16.4. |
| Repetition and author notes | Work through `Repeated content for manual review`. Keep each fact in its home section and reference it elsewhere. Check that outcome measures appear only in 4.3, pass conditions in 13.2 and live service levels in 14.3. Repeat a fact only where the reader needs it there, such as 3.2 or a limit in a 13.2 pass condition. Then remove each passage under `Author notes for manual review` that speaks to the author instead of the client. Both lists rely on wording, so also look for reworded repeats and notes. |
| Data, privacy and analytics | Check interfaces, source ownership, data requests, incident deadlines and disposal evidence. Verify the reporting scope independently from AI controls. |
| Service and acceptance | Compare performance and service targets, measurement windows, calendars, response, restoration, resolution and exclusions. Check acceptance criteria, release authority and practical handover evidence. |
| Bid evidence | Confirm the actual file, entity, validity, scope, approved use and required signatures for each mandatory attachment. Distinguish evidence due now from future test reports or completion certificates. |
| Commercial | Where requested, reconcile approved inputs, quantities, periods, prices, taxes, payment triggers and qualifications. Investigate every price warning in technical content, including amounts written without currency. |
| Internal records | Fill the gaps under `Requirement owners for manual review`. Verify that no client file includes internal costings, decision history, authoring guidance, draft markers or BRD material. When requested, check the internal handoff against the current baseline and authorization. |

Start with `release_inventory` in the successful release report. Compare each listed path, audience and digest with the selected files, and confirm that every retained response still answers its obligation. For converted documents, compare content and references after conversion. Inspect charts, text in scans, file names and attachments for bid prices in either language. Stop for a missing answer, an unauthorized commitment or any bid price in the technical package. Recheck replacement evidence against its source and record the new digest after review.

Open a copy containing only the proposed submission files. Check the buyer's order, language, numbering, headings, page limits and required forms. Refresh the contents and follow every cited page, attachment, bookmark and link after reordering. Confirm that the package is searchable where required. Inspect exported tables, diagrams, headers, Arabic direction and rendering in the required formats. Record any formats or external portal steps still unverified.

## Finding disposition

| Finding | Action |
| --- | --- |
| Mechanical error | Fix an unambiguous typo, numbering issue, broken link or arithmetic error from approved inputs. Record and verify the correction. |
| Source conflict | Retain both clauses, ask which governs and identify dependent content. |
| Evidence gap | Locate or request the proof. Keep the affected status unresolved until verified. |
| Service provider proposal or qualification | Obtain a decision on material departures. Show their effect on compliance, delivery and price. |
| Optional improvement | Keep suggestions optional unless adopted. |

Map internal coverage states to the tender's required labels. If the choice is Met, Partially Met or Not Met, explain any unresolved proof gap and avoid claiming Met without support. Disclose required exceptions even if a separate review note has been resolved internally.

## Readiness states

| State | Meaning |
| --- | --- |
| Draft | Open decisions, incomplete evidence or unapproved commitments may remain. |
| Ready for owner review | Draft checks ran and findings are explicit. Owner approval remains separate. |
| Submission-ready draft | All applicable mandatory content, forms and evidence are verified. Material questions are resolved, commercial inputs approved where required, and release and content checks complete. |
| Approved | An actual named approver explicitly approved the identified version. Record that evidence. |

If required checks fail, a relevant mandatory source remains unread, required proof is missing or material conflicts remain unresolved, deliver the usable draft with a precise blockers list. Keep signature fields unexecuted unless a genuine authorized signed artifact is supplied. Never infer approval from drafting, merging or review.
