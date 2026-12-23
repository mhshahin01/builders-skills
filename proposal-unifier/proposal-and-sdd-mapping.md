<!-- SHARED: proposal-and-sdd-mapping.md | HOME: sdd-unifier | COPIES: proposal-unifier | Each skill reads only its own copy. Edit the HOME copy, then copy it byte for byte to every COPIES skill in the same change. _fixtures/checkers/check_shared.py compares the copies. -->
# Proposal and SDD mapping

An SDD answers "how does the whole system work?". A proposal answers "what do we offer the client, and on what terms?". The table below is read by `proposal-unifier`, when it writes a proposal from an SDD.

It maps one way only. A proposal never feeds an SDD directly: its technical commitments go word for word into the BRD's Technical Inputs for the SDD, which the Pre-SDD and the SDD read.

## SDD to proposal

SDD numbers are chunks. Proposal numbers are sections of the proposal template.

| SDD chunks | Proposal sections | How |
|---|---|---|
| 00 Cover and Changelog | Source register only | Record the SDD key, version, and approval state. |
| 01 Executive Summary, Scope, Assumptions, Risks, Glossary | 3.2, 16.1, 16.4, 20.1 | A short summary of the solution in 3.2, then the technical assumptions and risks. A glossary term only when the proposal uses it. The scope on offer comes from the BRD. |
| 02 Ecosystem Overview | 6.4 | Name a product or version only when its row is Locked. For a Proposed row, ask the bid owner and name no product until they confirm it. |
| 03 Users and Use Cases, 09 Services Summary, 13a onward Service Specs | 6.2, 6.3; 8.1, 8.3 (reports) | One capability per service or use case, with its outcome for the user. Leave out the internal detail of a service. |
| 04 Architecture Style, 05 Workflows, 06 Principles and Decisions | 6.1, 6.3 | The style, the main diagram, and the decisions that matter to the client, each with its reason. |
| 05a Infrastructure and Network, 15 Environments | 6.5, 16.2 | Leave out addresses and internal network detail. Hosting the client provides is also a dependency in 16.2. |
| 07 Cross-Cutting Concerns, 12 User Roles | 7.2, 9.2, 9.4, 9.6 | Data handling, access, security, and audit. Retention and deletion go to 9.6. |
| 08 Integrations, 10 Event Hub, 11 API Contracts | 7.3, 16.2 | One row per integration with an outside system, and one dependency on its owner. Events and internal contracts stay in the SDD. |
| 14 Performance and Capacity | 6.6, 14.3 | Keep every target and its conditions as written, once: a live service level in 14.3, any other target in 6.6. |
| 16 Operations Runbook | 14.5 | Monitoring, backup, and recovery commitments. The procedures stay in the SDD. |
| 17 Appendix and Wishlist | 5.2, 20.5 | A wishlist item is out of scope, or an option when the bid owner offers it. |
| 18 Open Items | Open items | Route each by who can answer it. The words of the SDD stay internal; a question to the client is written anew. |
| 19 End-to-End System Design | 6.3 | One overview diagram. |
| 20 Architecture Deck Brief | None | The client deck has its own rules. |

Rules:

- **With a BRD as well.** Business scope, users, and objectives come from the BRD. The technical solution comes from the SDD. Compare every number, period, phase, and role in the two, and check that the design covers every BRD requirement. The same target in two units is a disagreement unless the values are equal. When they disagree, write the BRD value with a marker beside it, and ask the bid owner.
- **With no BRD.** Ask the bid owner for the BRD first. Until it comes, write only the section files this table feeds. The use cases are provisional scope in 5.2, under a marker. Sections 4 and 18 stay `Pending`, and the requirement register stays empty. Never infer a problem or an objective from the design.
- **Open points stay visible.** A `[NEEDS CLARIFICATION: ...]` marker or a `TBD - external` contract in the SDD becomes an open item, never a commitment.
- **Client names and secrets.** Leave out names, addresses, and credentials that belong to another client's project.
