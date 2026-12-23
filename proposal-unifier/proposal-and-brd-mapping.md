<!-- SHARED: proposal-and-brd-mapping.md | HOME: brd-unifier | COPIES: proposal-unifier | Each skill reads only its own copy. Edit the HOME copy, then copy it byte for byte to every COPIES skill in the same change. _fixtures/checkers/check_shared.py compares the copies. -->
# Proposal and BRD mapping

A proposal answers "what do we offer the client, and on what terms?". A BRD answers "what are we building, and why?". This file maps each onto the other:

- **§ Proposal to BRD** is read by `brd-unifier`, when it builds a BRD from a proposal.
- **§ BRD to proposal** is read by `proposal-unifier`, when it writes a proposal from a BRD (`from-sow`).

The two tables have the same rows in the same order, keyed by the headings of the proposal's hand-off file, `internal/brd-handoff.md`. Change a row in both tables together. Proposal numbers are sections of the proposal template; BRD numbers are chunks. File names in a section are those of the skill that reads it.

## Proposal to BRD

| Hand-off heading | Proposal sections | BRD home | How |
|---|---|---|---|
| Baseline and sources | 1.1, 1.3 | 00 Changes Log | Name the proposal, its version, and its status (draft, submitted, awarded, or signed) in the first row. |
| Business problems | 3.1, 4.2 | 01 Background and Context / Problem Statement; 02 Facts, Challenges | Keep each `PRB` ID and its evidence. A problem outside the proposed scope is background, not scope. |
| Business need | 4.1, 4.3, 16, 20.1 | 01 Executive Summary, Business Objectives; 02 Glossary, Assumptions / Constraints, Challenges, Dependencies; 03 | Each `OBJ` keeps its measure, baseline, and target. The risks in 16.4 become challenges. |
| Scope and authority | 3.2, 4.5, 5.1, 5.2, 5.3, 5.5, 10.7, 11.1 to 11.3, 14.1, 18.1, 18.2 | 04 Project Scope; 12 Wishlist | Keep requirement IDs, quantities, and limits. From 11, take only the phase of each item. An optional item goes to the wishlist, with no marker, until the client takes it. |
| Personas and journeys | 4.4, 5.4, 6.2, 13.2, 13.4 | 04 Personas; 05 to 07 | A stakeholder who uses the system becomes a persona; the others stay owners or stakeholders. Each user goal becomes a use case. The checks in 13.2 give its acceptance criteria. |
| Shared expectations | 6.6, 6.7, 7.3, 8.1, 8.3, 14.3 | 08 to 11 | The business expectation goes here. A rule of one use case goes to that use case (06), and a technical target to 12. |
| Technical inputs for the SDD | 6.1, 6.3 to 6.5, 7.1, 7.2, 7.4, 8.2, 8.4, 9, 14.5, 20.5 | 12 Technical Inputs for the SDD | Word for word, with the section it came from, and whether the client requires it or the service provider proposes it (in its Relevant To cell). That label is enough: no marker here. |
| Decisions and unresolved questions | `open-items.md`, internal open items, decision log | Clarification markers; 14; `decision-log.md` | An open question becomes a marker where its content sits. A settled one goes to the decision log. |
| Never enters the BRD | 1.2, 1.4, 2, 3.3, 10.1 to 10.6, 10.8, 11.4, 12, 13.1, 13.3, 13.5, 14.2, 14.4, 14.6, 15, 17, 18.3, 18.4, 19, 20.2 to 20.4, 20.6, 20.7, 21 | None | The service provider, its team, its delivery method, and the commercial offer. |

Rules:

- **Reading order.** Read `internal/brd-handoff.md` first when it exists, then every proposal section the table names, cited there or not, and the sources it cites. With no hand-off file, read the proposal through the table.
- **Prices stay out.** No price, rate, payment term, or internal cost enters the BRD, wherever it stands in the source. Do not open the financial volume.
- **Unsigned offers.** What the client's own tender or SoW requires enters as stated, with the details of an item that cites it. What traces to no client requirement is the service provider's offer, settled once an award, a signed contract, or an activated work order covers it. A line that names no signed item stays unsigned. Until then it is a proposal: `**[NEEDS CLARIFICATION: proposed <commitment> (proposal <section>, not signed); confirm or replace]**`. Mark it once, in the BRD home the table gives; content that follows from it carries no second marker.
- **Source IDs.** Keep the proposal's `PRB`, `OBJ`, `REQ`, `DEL`, and `AT` IDs in a `Source-ref` note, and link each cited section.
- **Disagreement.** When the hand-off file and a proposal section disagree, name both versions in one marker and propose neither.
- **Light run.** It leaves open the marker of an unsigned offer, of a disagreement, and of a question already put to the client. Each is a fact only a person can give.
- **A BRD already exists.** This table then updates it and never builds it again: `transform-detection.md` § "A pre-BRD or a proposal arrives and the BRD already exists".

## BRD to proposal

| Hand-off heading | BRD source | Proposal sections | How |
|---|---|---|---|
| Baseline and sources | 00 | Source register only | Record the BRD key, version, and approval state. |
| Business problems | 01 Background and Context / Problem Statement; 02 Facts, Challenges | 3.1, 4.2 | One `PRB` per current problem, citing the BRD chunk. A challenge that only may happen is a risk, in 16.4 alone. A problem with no objective gets one marked `(proposed)`, with its target as a question. |
| Business need | 01 Executive Summary, Business Objectives; 02 Glossary, Assumptions / Constraints, Challenges, Dependencies; 03 | 4.1, 4.3, 16, 20.1; 6.2 (business rules from 03); 9.6 (retention) | One `OBJ` per objective, with its measure as written. A constraint that is an obligation goes to the section it governs, not to 16. |
| Scope and authority | 04 Project Scope; 12 Wishlist | 4.5, 5.1 to 5.3, 11.2, 18.1 | Keep each item's phase. Derive the deliverables in 5.3 from the scope items. A wishlist item is out of scope, or an option when the bid owner offers it. |
| Personas and journeys | 04 Personas; 05 to 07 | 4.4, 6.2, 9.2 (from 07), 13.2, 15.1 | A stakeholder named in any other chunk also goes to 4.4. Acceptance criteria give the checks in 13.2; a mandatory requirement without one gets a check marked `(proposed)`. Personas give the training audiences in 15.1. |
| Shared expectations | 08 to 11 | 7.3 (from 08); 8.1, 8.3 (from 09); 6.6, 14.3 (from 10); 6.7 (from 11) | Keep every measure as written, once: a live service level in 14.3, any other target in 6.6. |
| Technical inputs for the SDD | 12 Technical Inputs for the SDD | 6.3 to 6.5, 9 | A mandate stays a mandate. The rest of the solution is the service provider's. |
| Decisions and unresolved questions | 13, 14, `decision-log.md`, clarification markers | `open-items.md`, internal open items, decision log | Route each question by who can answer it. |
| Never enters the BRD | None | The sections the first table names in this row, except 15.1 | Written from the service provider's inputs, like any section no row names, unless the BRD states its content. |
