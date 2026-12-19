# Study A, managed services: RFP to latest proposal

## Comparison basis

Compared the current technical and financial DOCX proposals, supported by the costing workbook v2.3, the team-sizing workbook and the BOQ workbook. The archived technical proposal and earlier costing versions were skipped. The source RFP is the tender booklet plus scope/work-program, team specifications, and evaluation annexes. See [source map](../source-map.md), S32-S40 and W01-W03.

This is an analysis of observable document transformations. The files do not establish the author's actual decision process, client acceptance, or finance approval.

## Observed transformations

| RFP input and locator | Latest proposal response and locator | Reusable instruction |
| --- | --- | --- |
| Scope/work-program annex, pp. 1-2: improve the existing digital platform and its public, services, 360, and integration portals. | Technical proposal, `فهمنا للمشروع وأهدافه` and `الحل المقترح`: explains the existing estate and a compatible enhancement approach. | Distinguish improvement of an existing estate from a new build; retain the component boundaries. |
| Scope annex, pp. 2-3 and 6: 15-month engagement, at least 24 two-week sprints averaging about 60 story points, and 12 months of support. | Executive summary, methodology, and schedule: initial transition followed by concurrent development and operation in months 4-15. | Carry contract quantities and timing into a phased plan; make concurrent work explicit. |
| Scope annex, pp. 3-5: story-point criteria based on screens, workflow levels, integration points, and complexity. | Methodology, `تقدير حجم الأعمال بالنقاط`: explains the four criteria and their use in sprint planning. | Reuse the client's estimation basis; do not substitute a generic velocity model. |
| Scope annex, pp. 7-8: .NET Core, SharePoint, Angular, Nintex K2, Drupal, mobile technologies, and existing integration estate. | Solution and architecture sections: maps technologies to the affected portals and integrations, including webMethods. | Show how mandated/existing technologies support the scope rather than presenting a detached technology catalogue. |
| Scope annex, pp. 8-10: L3 support, emergency coverage, and separate request/incident SLA tables. | Operations section: ticket lifecycle, escalation, reporting, service-request and incident targets, including 95% and 98% attainment. | Preserve distinct SLA categories and response/resolution meanings; explain the operating process around them. |
| Team specifications, pp. 3-15: development and operational roles with qualifications. | Proposed team section and role appendices; team sizing and costing workbooks turn roles into counts, periods, and allocation. | Keep source roles, proposed capacity, and internal cost assumptions distinguishable and reconcile them. |
| Evaluation annex, p. 1: scope 25%, methodology 10%, three similar projects 40%, team suitability 25%; technical threshold 75%. | Relevant experience section selects three project narratives, followed by wider company evidence and team profiles. | Use evaluation criteria to choose and substantiate relevant evidence. Never invent comparable experience. |
| Tender BOQ and supporting `BOQ.xlsx`, sheet `BOQ`, rows 5-8: 24 sprints and 12 support months, tax-inclusive totals. | Financial proposal keeps the two buying units; costing v2.3's `BOQ` sheet and summary contain corresponding selling values. | Convert approved internal costing to the client's units; do not expose the whole cost model as the bid schedule. |

## Findings to detect rather than copy

- **Template carryover:** the financial introduction refers to a digital-platform portfolio and repeatedly to “the ministry,” while the actual customer is a different body. The skill must check project and client terminology throughout commercial boilerplate, not only on the cover.
- **Displayed-price reconciliation:** the quoted sprint rate times 24 differs by a few halalas from the displayed line total (about SAR 6 to 7 million). The support line shows the same kind of gap: the monthly rate times 12 differs by a few halalas from the offer total (about SAR 8 to 9 million). These may arise from underlying precision; the displayed offer still requires an explicit rounding reconciliation.
- **Demand-volume inconsistency:** the scope annex's p. 6 extraction shows 300 monthly L3 tickets and 3,000 annual tickets. The technical proposal carries the monthly planning figure. Do not derive or silently replace the annual figure; verify the table and request clarification if it remains inconsistent.
- **Costing inputs are not approvals:** v2.3 includes allocations, reserves, margin calculations, and notes requesting finance/PMO verification. Its existence demonstrates a costing transformation, not authorization to reuse those assumptions.
- **Different units remain different:** the proposal itself explains that resource allocations are not additional contractual quantities beyond the 24-sprint and 12-month BOQ. Preserve that distinction in future drafts.

## Pattern

The proposal turns an existing-platform tender into an integrated development-and-operations offer: preserve the estate and quantities, explain delivery and transition, show capacity, demonstrate relevant experience, and price the prescribed buying units. Its financial carryover and rounding issues justify identity and arithmetic checks in the skill.
