# Proposal master index

**Template v0.6 · Internal working file**

Start here. Select a section to open its template. Use a separate working copy for each proposal. Keep this index and the BRD handoff out of client files.

Follow the [presales to-do](../22-todo.md) for the next actions. Ask the buyer through [open items](../open-items.md). Keep internal questions in internal/open-items.md.

Name no company in this index. Keep `{service-provider}` and `{client}`.

## Section index

| No. | Section | Use in | Subsections |
| --- | --- | --- | --- |
| 01 | [Cover Page and Document Control](01-cover-page-and-document-control.md) | Both | 1.1 to 1.4 |
| 02 | [Submission Letter and Confidentiality](02-submission-letter-and-confidentiality.md) | Both | 2.1 to 2.2 |
| 03 | [Executive Summary](03-executive-summary.md) | Technical | 3.1 to 3.3 |
| 04 | [Understanding of the Project and Requirements](04-understanding-of-the-project-and-requirements.md) | Technical | 4.1 to 4.5 |
| 05 | [Scope of Work and Deliverables](05-scope-of-work-and-deliverables.md) | Technical | 5.1 to 5.5 |
| 06 | [Proposed Solution and Technical Architecture](06-proposed-solution-and-technical-architecture.md) | Technical | 6.1 to 6.7 |
| 07 | [Data Management and Integrations](07-data-management-and-integrations.md) | Technical | 7.1 to 7.4 |
| 08 | [Reporting, Analytics and AI](08-reporting-analytics-and-ai.md) | Technical | 8.1 to 8.4 |
| 09 | [Cybersecurity, Privacy, and Regulatory Compliance](09-cybersecurity-privacy-and-regulatory-compliance.md) | Technical | 9.1 to 9.6 |
| 10 | [Delivery Methodology and Project Governance](10-delivery-methodology-and-project-governance.md) | Technical | 10.1 to 10.8 |
| 11 | [Project Timeline and Milestones](11-project-timeline-and-milestones.md) | Technical | 11.1 to 11.4 |
| 12 | [Proposed Team and Resource Management](12-proposed-team-and-resource-management.md) | Technical | 12.1 to 12.7 |
| 13 | [Quality Assurance, Testing, and Acceptance](13-quality-assurance-testing-and-acceptance.md) | Technical | 13.1 to 13.5 |
| 14 | [Operations, Maintenance, Support, and Service Levels](14-operations-maintenance-support-and-service-levels.md) | Technical | 14.1 to 14.6 |
| 15 | [Training, Knowledge Transfer, and Handover](15-training-knowledge-transfer-and-handover.md) | Technical | 15.1 to 15.4 |
| 16 | [Assumptions, Dependencies, Exclusions, and Risks](16-assumptions-dependencies-exclusions-and-risks.md) | Technical | 16.1 to 16.4 |
| 17 | [Company Profile, Relevant Experience, and Partnerships](17-company-profile-relevant-experience-and-partnerships.md) | Technical | 17.1 to 17.5 |
| 18 | [Requirement Compliance and Response Matrix](18-requirement-compliance-and-response-matrix.md) | Technical | 18.1 to 18.4 |
| 19 | [Financial Proposal and Commercial Terms](19-financial-proposal-and-commercial-terms.md) | Financial | 19.1 to 19.7 |
| 20 | [Appendices and Supporting Documents](20-appendices-and-supporting-documents.md) | Both | 20.1 to 20.7 |
| 21 | [Declaration and Proposal Acceptance](21-declaration-and-proposal-acceptance.md) | Both | 21.1 to 21.2 |

Keep prices and the contents of 20.7 in the financial proposal. Use 21.2 only if the buyer requests it.

See the [writing guide](README.md) for the full instructions.

## Reading order by task

| Task | Start here | Then check |
| --- | --- | --- |
| Confirm the requested files | 1. Cover and version | 2. Letter, 20. Required forms and 21. Declarations |
| Explain the need | 4.2 Problem and impact | 4.3 Objectives, 6.2 Capabilities and 3.1 Summary |
| Check a commitment | 18.1 Buyer clause | 5.3 Deliverable, 6.2 Solution, 13.2 Test and 18.3 Evidence |
| Agree the boundaries | 5.2 In scope and out of scope | 10.4 Responsibilities, 11.1 T0, 14.1 Support and 16.2 Dependencies |
| Plan delivery | 10. Delivery plan | 11. Dates, 12. Team, 14. Support, 15. Handover and 16. Risks |
| Check results after launch | 4.3 Objectives | 13.5 Review dates, decisions and records |
| Check the price | 5.5 Quantities and 11.2 Schedule | 19.3 Rates, 19.4 Totals, 19.5 Payments and 20.7 Priced forms |

## How the sections connect

Follow the arrows to find what to recheck after a change. The buyer sets the final submission order.

```mermaid
flowchart TD
  Need["04 Problem and goals"] --> Scope["05 Scope and deliverables"]
  Scope --> Design["06 Solution"]
  Design --> Data["07 Data, 08 Reports and 09 Security"]
  Scope --> Plan["10 Delivery, 11 Timeline and 12 Team"]
  Plan --> Service["14 Support and 15 Training"]
  Design --> Tests["13 Tests and outcomes"]
  Data --> Tests
  Service --> Tests
  Tests --> Matrix["18 Compliance"]
  Risks["16 Assumptions and risks"] --> Matrix
  Experience["17 Experience"] --> Evidence["20 Supporting documents"]
  Matrix --> Evidence
  Matrix --> Summary["03 Executive summary"]
  Summary --> Forms["01 Cover, 02 Letter and 21 Declarations"]
  Scope --> Cost["19 Financial proposal"]
  Plan --> Cost
  Cost --> Evidence
  Evidence --> Forms
```

## Review progress

Update this table at each review. Record the evidence and date before marking a part complete.

| Part | Work to review | Status | Files written | Evidence and date | Waiting on | Next step |
| --- | --- | --- | --- | --- | --- | --- |
| 1. Scope and evidence | 1, 2, 4, 5 and 16. Start 18 now. | Pending | - | - | - | - |
| 2. Technical and delivery response | 6 to 15 and 17 | Pending | - | - | - | - |
| 3. Commercial response and consistency | 18, 20 and 21. Write 3 last. Check 1, 2, 19, 20 and 21 in the financial file if requested. | Pending | - | - | - | - |

## Working copy

| Project details | Current value |
| --- | --- |
| Project | - |
| Client | - |
| Tender reference | - |
| Proposal type and version | - |
| Language | - |
| Status | Pending |
| Updated (UTC) | - |
| Next action | - |

## Changes and decisions

Link each source or decision and list the sections that need another review.

| Date (UTC) | Source or decision | What changed | Sections to recheck | Owner |
| --- | --- | --- | --- | --- |
| - | - | - | - | - |

## Optional BRD handoff

Use the [BRD handoff](../internal/brd-handoff.md) only when a Business Requirements Document is needed. Give the BRD author the scope, sources, tests and open decisions. Keep it unpriced and separate from every combined proposal and client submission.
