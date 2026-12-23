# Study C, digital platforms portfolio: RFP to latest proposal

## Comparison basis

Compared the sole current technical DOCX, `Digital Platform Portfolio - Proposal - 2020816.docx`, and financial proposal dated `20260823`. The technical filename's date-like suffix was not interpreted as a reliable date. The older `20260817` financial proposal was skipped. English RFP v.06 supplies the page references below; Arabic v.06 is an available parallel source, not a separately proven identical translation. See [source map](../source-map.md), S14-S24.

## Observed transformations

| RFP input and locator | Latest proposal response and locator | Reusable instruction |
| --- | --- | --- |
| pp. 11-14: digital portfolio, authentication, Hameem collaboration, cross-platform applications, forms, AI monitoring, integration, operations, and demand implementation. | Scope section presents corresponding service workstreams and explains ownership, dependencies, transition, and ongoing operation. | Preserve all portfolio workstreams; avoid reducing a broad managed-service engagement to application development. |
| pp. 11-12 and 18: cloud-first, API-first, event-driven, modular architecture, and integration with the existing estate. | Scope and solution sections propose shared capabilities, components, and enterprise integration aligned to those principles. | Translate architectural principles into an understandable delivery design while distinguishing mandated products from service provider choices. |
| pp. 13, 17-18: L1/L2/L3, monitoring, releases, patches, support, and continued business-demand delivery. | Technical response covers the whole lifecycle throughout 24 months and describes a continuing demand intake and implementation stream. | Define concurrent change delivery and operations; do not treat every later business request as automatically outside scope. |
| p. 17: at least 20 days for the client's QA audit after vendor QA/SIT, including fixes and regression in a separate environment. | Scope and testing passages explicitly schedule the client audit and describe evidence and release gates. | Put client-owned audit/review windows into the schedule and dependency map. |
| pp. 25-30: deliverables and project planning requirements. | Deliverables and implementation methodology connect outputs to planning, architecture, testing, release, operation, and handover. | Maintain a deliverable register with acceptance and stage references, rather than repeating disconnected document lists. |
| pp. 33-34: role capacity, onsite location, mobilization, certification, continuity, and managed-service model. | Team and governance sections develop a resource and responsibility model for delivery and operation. | Reconcile the proposed team and cost assumptions with the required minimum capacity and access constraints. |
| p. 33: prescribed response order and a separate financial file. | A separate financial file exists, while the technical narrative uses the service provider's expanded structure. | Keep the reusable template internally but map final output to the client's mandatory sequence. |
| pp. 31-32: fourteen financial lines, including 24 monthly onsite-support units. | Latest financial proposal reproduces fourteen lines and the monthly support quantity. | Preserve the client's BOQ shape, units, and quantities; verify added descriptions against scope and team commitments. |

## Findings to detect rather than copy

- **SLA hierarchy is a decision:** the RFP's success measures include 99.99% availability, while the operating SLA uses at least 99.9%. The technical proposal labels 99.9% contractual and 99.99% a design goal. This is a service provider interpretation; do not generalize it as an authorized method of resolving conflicting targets without source or client confirmation.
- **Scope and price-description mismatch risk:** financial row 12 describes support by two employees. The RFP and technical proposal describe a wider managed-services team. Clarify whether those two staff are an additional dedicated support provision or a restriction; do not infer equivalence.
- **Payment basis is incomplete:** the financial terms state equal monthly payments (about SAR 1.5 to 2 million each) without specifying the number of payments. If applied to all 24 contract months, they total several million riyals more than the quoted pretax total (about SAR 30 to 40 million). This is a conditional calculation demonstrating why the payment count and basis must be clarified, not proof that 24 installments were intended.
- **Displayed total:** the pretax total plus tax differs by one halala from the displayed gross total (about SAR 35 to 45 million). Reconcile precision and rounding.
- **Sample prices do not reveal a general allocation rule:** many lump-sum lines have identical values. The inspected financial output does not establish why they were allocated equally or authorize that method for future tenders.
- **Response order matters:** a good narrative does not by itself demonstrate conformity with the mandatory sequence on RFP p. 33. The skill must verify the final assembled order explicitly.
- **Authoring format versus required deliverable format:** RFP pp. 27-28 prescribes Word documents and Visio diagrams for certain architectural deliverables. Markdown/Mermaid can support authoring, but must not be represented as fulfillment of those prescribed formats without the required conversion and checks.

## Pattern

The response organizes a broad portfolio tender into service workstreams and adds operational detail around each. Its strongest reusable method is connecting scope to ongoing ownership, quality gates, and deliverables. Its numerical and commercial ambiguities reinforce the need for a separate reconciliation pass.
