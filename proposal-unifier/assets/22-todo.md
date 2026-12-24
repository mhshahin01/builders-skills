# Presales To-Do

<!-- CHUNK 22. The presales team's checklist: what still has to happen before this proposal can go out. Never merged and never sent to the buyer. Rules: "Presales to-do" in the skill's references/records.md. -->

**Internal working file.** It lists the next actions in order. Questions, evidence and findings stay in their own registers; the actions here point to them by ID.

| To-do details | Current value |
| --- | --- |
| Project | [Project] |
| Proposal version | [Version] |
| Questions to the buyer due | - |
| Submission due | - |
| Last updated (UTC) | - |
| Next action | Fill in both dates, then give each step an owner and a due date. |

## Steps

| Step | What to do | Owner | Due | Status | Evidence |
| --- | --- | --- | --- | --- | --- |
| 1 | Close open items and send the buyer questions | - | - | Not started | - |
| 2 | Collect proof and required forms | - | - | Not started | - |
| 3 | Check consistency | - | - | Not started | - |
| 4 | Challenge the key decisions | - | - | Not started | - |
| 5 | Get the prices approved | - | - | Not started | - |
| 6 | Approve, sign and submit | - | - | Not started | - |

Steps can overlap, but close them in this order. Steps 1 to 5 must be closed before the release check can pass. Step 6 comes after it.

## Actions

| ID | Step | Action | Source | Owner | Due | Status | Evidence |
| --- | --- | --- | --- | --- | --- | --- | --- |

## How to close each step

| Step | Start from | Closed when |
| --- | --- | --- |
| 1 | [Buyer questions](open-items.md) and `internal/open-items.md` | Every question is settled in its register and applied to the proposal. Buyer questions went out before their due date. |
| 2 | `internal/evidence-register.md`, 18.3 and section 20 | Every certificate, CV, partner letter, guarantee and form due with the bid is in place, valid and checked. |
| 3 | The validation report and `internal/review-checklist.md` | Scope, quantities, dates, team and service levels agree across the sections and, when both are requested, across the technical and financial files. Every finding is settled. |
| 4 | The prompt below, or a review meeting with the bid owner | A named person confirmed the scope, assumptions, duties, start date, support and deviations. Their changes are applied. |
| 5 | Section 19 and the approved cost inputs | A named person approved the prices, taxes, discounts and payment terms. A proposal without a financial part marks this step `Not applicable`. |
| 6 | The merged files and a passed release check | The authorized people approved and signed, and the submission receipt is recorded. |

## Prompt for step 4

Run it yourself. It needs the grill-me skill.

```text
/grill-me Challenge the key decisions of this proposal before it is released.
Read the proposal master first, then 22-todo.md.
Ask me one question at a time, in this order:
1. Open actions in 22-todo.md.
2. What is in and out of scope (5.2), and who does what (10.4).
3. The start date (11.1), support positions (14.1) and dependencies (16.2).
4. Assumptions (16.1), qualifications (16.3) and deviations (18.2).
5. Claims without proof in 3, 17 and 18.
For each decision I confirm, name the section it changes.
Do not edit any file. End with a numbered list of decisions.
```
