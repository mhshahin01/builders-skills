# Financial Proposal and Costing Rules

## Inputs and authority

Track tender pricing instructions, approved internal cost inputs, proposed selling prices and customer acceptance separately. Verify finance approval for this bid and version before representing prices as approved.

For a financial response, establish the following inputs before calculating.

- Scope baseline, BOQ rows, units, quantities, service periods, and pricing bands.
- Required currency, tax inclusion/exclusion, rounding, and exchange-rate basis.
- Approved rates, staffing allocations, salaries or loaded costs, licenses, cloud consumption, third-party costs, and expenses.
- Approved markup or margin, contingency, discounts, and allocation method.
- Billing triggers, payment timing, validity, guarantees, and restrictions on qualifications.

Ask for missing material values. Do not silently use a rate, percentage, salary, tax rule, or payment term from a sample. Mark pending inputs explicitly and retain draft status. Technical-only work can proceed with unpriced quantities and commercial dependencies recorded internally.

## Map costs to the customer's buying units

| Buying model | Required mapping | Common mistake to prevent |
| --- | --- | --- |
| Sprint plus support month | Approved delivery costs to sprint quantities and separately to support months. | Treating internal resource months as extra BOQ items or assuming all roles have identical allocation. |
| Implementation milestones plus support | Approved costs to each prescribed deliverable and service period. | Dividing the total equally across milestones because an example did so. |
| Resource cost-plus | Eligible cost base, exact margin base, band, fixed fees, actual-cost items, attendance, and tax treatment. | Applying salary-only markup to all charges, duplicating statutory costs, or assuming minimum headcount. |
| Framework or work order | Match callable units to the price form, volume assumptions, activation and approval rules in 10.7. | Turning forecast quantities into minimum commitments or charging for an activity in two units. |
| Cloud and subscriptions | Approved sizing, environments, users, usage, period, consumption estimate, currency, and quote date. | Pricing a few named products without showing coverage of the full required operating estate. |

For spreadsheet inputs, inspect formulas and cached values, input cells, sheet relationships, external links, and approval notes. Cached values can be stale. Do not treat an empty formula result as zero cost. If recalculation is unavailable, independently verify the critical arithmetic from approved inputs and state what was not recalculated.

## Arithmetic and reconciliation

Use decimal arithmetic and the tender's rounding policy. If a rounding convention is unspecified and changes amounts, ask for the commercial convention rather than silently forcing totals to agree.

- Check each applicable line as quantity × unit price × duration. Do not multiply duration again when the quantity already represents months.
- Check displayed line totals against displayed rates, then distinguish rounding differences from formula/input errors.
- Reconcile subtotal, discounts, tax, and final total. A tax-inclusive BOQ must not receive tax a second time.
- Reconcile installments and milestones to their corresponding totals. Where payment count or basis is unstated, flag the missing basis before calculating a final schedule.
- Separate services, licenses, subscriptions, and cloud costs where instructed. State whether they are included in or additional to the offer total to prevent double counting.
- Distinguish markup on cost from gross margin on selling price. Use only the approved method and base.
- Validate numeric amounts against amounts in words when required.
- Reconcile staffing duration/allocation, service start dates, support periods, quantities, and assumptions across technical and financial files.

Record calculations and discrepancies internally. Correct a mechanical error transparently only when the authorized inputs and calculation basis are unambiguous. Otherwise ask which approved input or total governs. Never alter supplied source workbooks without an explicit editing request.

## Commercial conformity

Compare the entire financial document to the RFP and technical proposal, including boilerplate after the price table. Check payment days and trigger, minimum billing, ramp-down notice, replacement conditions, taxes, audit rights, licenses, cloud overages, liability/guarantee statements, and pricing-form restrictions.

If a bidder proposes a departure, label it a qualification internally, identify the affected requirement and compliance status, and ask whether to retain, revise, or withdraw it. Do not present “fully compliant” alongside unresolved contradictory terms. Bidder approval to propose a departure is not client approval of that departure.

When the RFP forbids notes or modifications to its pricing form, preserve that form's structure. Raise conflicting assumptions separately for clarification. Do not hide them in a footnote or silently omit required cost lines.

Legal and tax wording in historical samples is not verified current advice. For a new proposal, use approved legal/finance inputs or verify current obligations through appropriate authoritative sources when the task requires such advice. Do not convert an unverified sample assertion into a universal skill rule.

## Output

Use financial sections 1, 2, 19, 20 and 21. Include only the forms, declarations and evidence required for that audience. Use the buyer's pricing form unchanged when prescribed. Otherwise populate the tables at 19.3, 19.4 and 19.5 for item pricing, price and tax summary, and payment evidence. Reconcile each item against the unpriced scope in 5.5 or, for a financial-only run, the approved source baseline.

Keep priced schedules in 20.7 of the financial file. In technical working files retain only a reasoned non-applicability line under 20.7. Omit that heading from a technical submission where permitted. Check attachments and cross-references for accidental price disclosure. Keep internal calculations and the optional BRD handoff out of both submissions.
