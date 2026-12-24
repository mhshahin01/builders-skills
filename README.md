# Product Documentation Skill Suite

Nine skills that take a product from an idea or a tender to built, audited code. Each skill acts as one employee: it reads the documents before it, writes its own, and hands over to the next. You make the decisions; the skills draft, check, and keep every document consistent with the others and with the code.

**On this page:** [The big picture](#the-big-picture) · [Skills by domain](#skills-by-domain) · [Use cases](#use-cases) · [How changes travel](#how-changes-travel) · [How documents stay consistent](#how-documents-stay-consistent) · [Quick start](#quick-start) · [Guides](#guides) · [More detail](#more-detail)

## The big picture

```mermaid
flowchart TB
    rfp(["Tender (RFP)"])
    sow(["Statement of work"])
    idea(["Idea or brief"])
    PR["<b>Presales</b><br/>proposal-unifier<br/><i>What do we bid?</i>"]
    PB["<b>Business development</b><br/>pre-brd-unifier (optional)<br/><i>Is it worth building?</i>"]
    BR["<b>Product management</b><br/>brd-unifier<br/><i>What and why?</i>"]
    PD["<b>Architecture and design</b><br/>pre-sdd-unifier<br/><i>Which numbers and shape?</i>"]
    SD["<b>Architecture and design</b><br/>sdd-unifier<br/><i>How does the system work?</i>"]
    LL["<b>Architecture and design</b><br/>lld-unifier<br/><i>How is each service built?</i>"]
    IM["<b>Development</b><br/>impl-unifier<br/><i>Does the code match?</i>"]
    RV["<b>Business review</b><br/>business-reviewer-unifier (optional)<br/><i>Do the documents hold up?</i>"]
    code(["Built, audited code"])
    rfp --> PR
    sow --> PR
    sow --> BR
    idea --> PB
    idea --> BR
    PR --> BR
    PB --> BR
    BR ==> PD ==> SD ==> LL ==> IM ==> code
    SD -.->|"optional"| RV
    RV -.-> LL
    classDef sales fill:#FFE3CC,stroke:#C2560A,color:#3B1A00
    classDef biz fill:#FFF2C2,stroke:#A67C00,color:#3A2C00
    classDef prod fill:#D9F2DD,stroke:#2E7D32,color:#0F3313
    classDef review fill:#FBD9D9,stroke:#B3261E,color:#410E0B
    classDef arch fill:#D6E8FC,stroke:#1F5FA8,color:#0B2747
    classDef dev fill:#E3DCF9,stroke:#5B3DB0,color:#22134A
    class PR sales
    class PB biz
    class BR prod
    class RV review
    class PD,SD,LL arch
    class IM dev
```

The thick arrows are the main chain. The dotted path is the optional review panel: it challenges the pre-BRD, BRD, Pre-SDD, and SDD. It applies the changes you decide, and hands Pre-SDD changes to `pre-sdd-unifier`. `tutorialize-unifier` sits outside the chain.

## Skills by domain

| Domain | Skill | You give | You get | It stops for you |
| ------ | ----- | -------- | ------- | ---------------- |
| 🟠 **Presales** | [`proposal-unifier`](proposal-unifier/README.md) | A tender with its annexes, a statement of work, or a BRD | Separate technical and financial proposals; a client deck or a BRD input on request | At its three review stages; it never submits, signs, or sends a bid |
| 🟡 **Business development** | [`pre-brd-unifier`](pre-brd-unifier/README.md) (optional) | An idea, notes, or an existing BRD | A pre-BRD: market, strategy, scores, and a Go, Conditional, or No-Go verdict | Before the Excel export |
| 🟢 **Product management** | [`brd-unifier`](brd-unifier/README.md) | A pre-BRD, proposal, statement of work, or notes | A BRD: use cases, rules, business expectations, test cases | After parts 1 and 2, on open items, at the delivery gate |
| 🔵 **Software architecture and design** | [`pre-sdd-unifier`](pre-sdd-unifier/README.md) | One or more finished BRDs | A Pre-SDD: capacity, availability, recovery, and hosting targets, locked by sign-off | At each gate; the last one (G3) is a sign-off |
| | [`sdd-unifier`](sdd-unifier/README.md) | The BRDs and their signed Pre-SDD | An SDD: services, APIs, events, security, decisions | On the architecture, after parts 1 and 2, on open items |
| | [`lld-unifier`](lld-unifier/README.md) | An SDD, a codebase, or both | An LLD: classes, tables, contracts, and tests per service | On the direction and stack, after parts 1 and 2, on open items |
| 🟣 **Development** | [`impl-unifier`](impl-unifier/README.md) | An approved LLD and the code repository | Ordered tasks, audits, gaps, and progress reports | On each plan and on every change of direction |
| 🔴 **Business review** | [`business-reviewer-unifier`](business-reviewer-unifier/README.md) (optional) | The documents to challenge | Review points and the changes you accepted | On every point, one at a time |
| ⚪ **Learning** | [`tutorialize-unifier`](tutorialize-unifier/README.md) (companion) | A scenario or a concept, in plain words | A spoken-style answer with interactive diagrams | Only when the question is unclear |

**BRD:** Business Requirements Document. **Pre-BRD:** the market and feasibility study before it. **SDD:** Solution Design Document. **Pre-SDD:** the sizing and hosting decisions before it. **LLD:** Low-Level Design. The documents are Markdown, each in its own folder, such as `brd-<name>/`. Extras have their own format: an Excel export, a PowerPoint deck, the Pre-SDD web form, and HTML diagrams.

## Use cases

### 1. Build a new product

```mermaid
flowchart LR
    A(["Idea"]) --> B["pre-BRD"]
    B -->|"you say go"| D["BRD"]
    D --> E["Pre-SDD"]
    E -->|"you sign"| G["SDD"]
    G --> H["LLD"]
    H -->|"you approve<br/>the plan"| I["Tasks"]
    I -->|"audit<br/>passes"| K(["Done"])
    I -->|"audit fails"| I
    classDef sales fill:#FFE3CC,stroke:#C2560A,color:#3B1A00
    classDef biz fill:#FFF2C2,stroke:#A67C00,color:#3A2C00
    classDef prod fill:#D9F2DD,stroke:#2E7D32,color:#0F3313
    classDef review fill:#FBD9D9,stroke:#B3261E,color:#410E0B
    classDef arch fill:#D6E8FC,stroke:#1F5FA8,color:#0B2747
    classDef dev fill:#E3DCF9,stroke:#5B3DB0,color:#22134A
    class B biz
    class D prod
    class E,G,H arch
    class I dev
```

A fresh, read-only auditor checks every task; the builder never grades its own work. Only you can waive an audit, and the waiver is logged. Already have a statement of work? Start at the BRD.

### 2. Answer a tender, then build what you won

```mermaid
flowchart LR
    A(["Tender and annexes"]) --> B["proposal-unifier<br/>from-rfp"]
    B --> C["Technical proposal"]
    B --> D["Financial proposal"]
    C --> E{"You review,<br/>approve, and submit"}
    D --> E
    E -->|"won"| F["brd-handoff<br/>no prices"]
    F --> G["brd-unifier"]
    G --> H(["The main chain"])
    classDef you fill:#FFF2C2,stroke:#A67C00,color:#3A2C00
    classDef sales fill:#FFE3CC,stroke:#C2560A,color:#3B1A00
    classDef prod fill:#D9F2DD,stroke:#2E7D32,color:#0F3313
    class E you
    class B,C,D,F sales
    class G prod
```

Technical and financial content stay in separate files, and prices never reach the BRD.

### 3. Start from a BRD you already have

```mermaid
flowchart LR
    A["Existing BRD"] -->|"is it worth it?"| B["pre-brd-unifier<br/>verdict and suggested changes"]
    B --> C{"You decide<br/>each change"}
    C -->|"accepted"| A
    A -->|"bid with it"| D["proposal-unifier<br/>from-sow"]
    S["SDD, if there is one"] -->|"technical solution"| D
    A -->|"build it"| E["pre-sdd-unifier"]
    classDef you fill:#FFF2C2,stroke:#A67C00,color:#3A2C00
    classDef prod fill:#D9F2DD,stroke:#2E7D32,color:#0F3313
    classDef biz fill:#FFF2C2,stroke:#A67C00,color:#3A2C00
    classDef sales fill:#FFE3CC,stroke:#C2560A,color:#3B1A00
    classDef arch fill:#D6E8FC,stroke:#1F5FA8,color:#0B2747
    class C you
    class A prod
    class B biz
    class D sales
    class E,S arch
```

An existing BRD is never overwritten. You see every difference in one list and decide each one.

### 4. Document code that already exists

```mermaid
flowchart LR
    A["Codebase"] -->|"from-code"| L["lld-unifier"]
    A -->|"hybrid"| L
    S["SDD"] -->|"hybrid"| L
    L --> O["LLD"]
    L -->|"hybrid"| R["Drift notes: where the<br/>design and the code differ"]
    classDef arch fill:#D6E8FC,stroke:#1F5FA8,color:#0B2747
    classDef dev fill:#E3DCF9,stroke:#5B3DB0,color:#22134A
    class S,L,O,R arch
    class A dev
```

These two directions have [no saved test run yet](_fixtures/known-gaps.md).

### 5. Get a fast first draft

```mermaid
flowchart LR
    A(["brd-unifier chunks light"]) --> B["No review stops"]
    B --> C["Questions take a source fact,<br/>an earlier answer, or the<br/>recommended option"]
    C --> D["Facts only you know<br/>stay open and listed"]
    D --> E(["A later full run<br/>restores every check"])
```

Six skills accept `light`: pre-BRD, BRD, Pre-SDD, SDD, LLD, and the review panel. A light run still asks for a fact it cannot start without, and whether to run the review panel before the LLD. A light Pre-SDD is not signed, so it can feed only a light SDD.

## How changes travel

A change is carried to every document it affects, in the same request, unless you say "later". **Forward**, a business change flows down to the code. **Back**, a finding in the code or the design climbs to the highest document it affects, then flows down again. Each step runs through the skill that owns the document.

```mermaid
flowchart LR
    BR["BRD"] ==>|"new version"| PD["Pre-SDD"]
    PD ==>|"signed again"| SD["SDD"]
    SD ==>|"new version"| LL["LLD"]
    LL ==>|"sync"| IM["Tasks and code"]
    IM -.->|"doc update"| LL
    LL -.->|"contract or<br/>design change"| SD
    SD -.->|"open item on a<br/>locked number"| PD
    SD -.->|"business rule or<br/>behaviour change"| BR
    classDef prod fill:#D9F2DD,stroke:#2E7D32,color:#0F3313
    classDef arch fill:#D6E8FC,stroke:#1F5FA8,color:#0B2747
    classDef dev fill:#E3DCF9,stroke:#5B3DB0,color:#22134A
    class BR prod
    class PD,SD,LL arch
    class IM dev
    linkStyle 0,1,2,3 stroke:#2E7D32,stroke-width:3px
    linkStyle 4,5,6,7 stroke:#C2560A,stroke-width:2px
```

🟩 Solid green: forward. 🟧 Dotted orange: back propagation.

### Forward: the business changes something

```mermaid
sequenceDiagram
    actor You
    participant BRD
    participant PSDD as Pre-SDD
    participant SDD
    participant LLD
    participant Code as Tasks and code
    You->>BRD: Change a rule or a use case
    BRD->>PSDD: BRD has a new version
    PSDD->>You: Sign again if the content changed
    PSDD->>SDD: Pre-SDD has a new version
    SDD->>LLD: Refresh only what the change reaches
    LLD->>Code: sync
    Code-->>You: Affected tasks turn stale and are planned again
```

### Back propagation: the code finds something

```mermaid
flowchart TB
    A(["Found while building, testing, or auditing"]) --> B{"Is a document<br/>wrong or silent?"}
    B -->|"no"| C["Fix the code"]
    B -->|"yes"| D["<b>Doc update</b><br/>goes to the highest<br/>document it affects"]
    D -.->|"what the user sees,<br/>or a business rule"| E["BRD<br/>you approve"]
    D -.->|"contract, service<br/>boundary, technology"| G["SDD"]
    D -.->|"internal<br/>design"| H["LLD"]
    E ==> P["Pre-SDD<br/>you sign again"]
    G -.->|"breaks a<br/>locked number"| P
    P ==> G
    G ==> H
    H ==> I["A fresh verifier<br/>checks the update"]
    I ==> J["sync: affected tasks<br/>are planned again"]
    J ==> K(["Documents and code agree"])
    classDef sales fill:#FFE3CC,stroke:#C2560A,color:#3B1A00
    classDef biz fill:#FFF2C2,stroke:#A67C00,color:#3A2C00
    classDef prod fill:#D9F2DD,stroke:#2E7D32,color:#0F3313
    classDef review fill:#FBD9D9,stroke:#B3261E,color:#410E0B
    classDef arch fill:#D6E8FC,stroke:#1F5FA8,color:#0B2747
    classDef dev fill:#E3DCF9,stroke:#5B3DB0,color:#22134A
    class E prod
    class G,H,P arch
    class C,I,J dev
    class D sales
    linkStyle 3,4,5,7 stroke:#C2560A,stroke-width:3px
    linkStyle 6,8,9,10,11,12 stroke:#2E7D32,stroke-width:3px
```

"The code already does it this way" is never a reason to change a document. Builders never edit documents: the skill that owns the document applies the update. A change you already decided is not asked again.

The rules for both directions are in the skills, but [no saved test run covers the full chain yet](_fixtures/known-gaps.md).

## How documents stay consistent

```mermaid
flowchart TB
    subgraph DOCS["Each skill owns its documents"]
        direction LR
        BR["BRD"] --- PD["Pre-SDD"] --- SD["SDD"] --- LL["LLD"] --- TR["Tracker"]
    end
    BOARD[("Status board<br/>who does what,<br/>hand-off requests")]
    MAP[("Traceability map<br/>each use case, from<br/>requirement to tests")]
    DOCS <-->|"state and requests"| BOARD
    DOCS -->|"BRD, SDD, LLD, and tracker<br/>fill their own columns"| MAP
    MAP -->|"GAP: fix the source,<br/>not the map"| DOCS
    classDef prod fill:#D9F2DD,stroke:#2E7D32,color:#0F3313
    classDef arch fill:#D6E8FC,stroke:#1F5FA8,color:#0B2747
    classDef dev fill:#E3DCF9,stroke:#5B3DB0,color:#22134A
    classDef shared fill:#FFF2C2,stroke:#A67C00,color:#3A2C00
    class BR prod
    class PD,SD,LL arch
    class TR dev
    class BOARD,MAP shared
```

The status board is `unifier-status.md` and the map is `traceability-map.md`, both in the project folder.

| Rule | What it means |
| ---- | ------------- |
| **One fact, one home** | A fact is written once. Other documents link to it by ID and add only their own detail. |
| **Stable IDs** | Use cases, APIs, decisions, and tasks keep their IDs, so a commit traces back to its requirement. |
| **Versions and lineage** | Each document records the versions it was built from, so an outdated one shows. |
| **Fresh review** | A reviewer that did not write the text checks each full build and each content update. |
| **Gaps are flagged** | A missing fact is marked and asked about, never invented. |
| **No silent change** | A hand-off names every document the change reached, with its new version or why it needed none. |

## Quick start

1. Copy or link the skill folders into your agent's skills folder: [setup for claude.ai, Claude Code, Codex, and Kimi Code](docs/setup.md#installation-and-usage). `pre-sdd-unifier` needs Node.js; `impl-unifier` needs git and Python.
2. Open the folder where the documents should be written. For `impl-unifier`, open the code repository instead.
3. Call a skill, or describe the task in plain words.

| Say this | Or call |
| -------- | ------- |
| "Draft the proposal for this tender" | `/proposal-unifier from-rfp` |
| "Validate this idea" | `/pre-brd-unifier chunks` |
| "Turn this statement of work into a BRD" | `/brd-unifier chunks parts` |
| "Run the Pre-SDD for this BRD" | `/pre-sdd-unifier full web` |
| "Derive the SDD from this BRD" | `/sdd-unifier chunks parts` |
| "Write the LLD from this SDD" | `/lld-unifier chunks` |
| "Review these documents from different angles" | `/business-reviewer-unifier panel` |
| "Plan this feature from its LLD", then "What should I build next?" | `/impl-unifier init`, then `plan KEY`, then `next` |
| "Explain this system design question" | `/tutorialize-unifier` |

The prefix is `/` in Claude Code, `$` in Codex, and `/skill:` in Kimi Code. `chunks` writes one file per section group, and `parts` stops for your review between parts. `full` runs the Pre-SDD through sign-off, and `web` takes your answers in a browser form. `KEY` is the short name of a feature, such as `REFUNDS`.

## Guides

Each skill has an English Word guide and a slide deck, in two sample designs.

| Domain | Skill | Design A | Design B |
| ------ | ----- | -------- | -------- |
| 🟠 Presales | `proposal-unifier` | [Full](proposal-unifier/guides/design-a/Proposal-Template-v0.6.docx) · [Financial](proposal-unifier/guides/design-a/Financial-Proposal-v0.6.docx) · [Technical](proposal-unifier/guides/design-a/Technical-Proposal-v0.6.docx) · [Deck](proposal-unifier/guides/design-a/Proposal-Template-Sections-v0.8.pptx) | [Full](proposal-unifier/guides/design-b/Proposal-Template-v0.6.docx) · [Financial](proposal-unifier/guides/design-b/Financial-Proposal-v0.6.docx) · [Technical](proposal-unifier/guides/design-b/Technical-Proposal-v0.6.docx) · [Deck](proposal-unifier/guides/design-b/Proposal-Template-Sections-v0.8.pptx) |
| 🟡 Business development | `pre-brd-unifier` | [Word](pre-brd-unifier/guides/design-a/Pre-BRD-Template-v1.0.docx) · [Deck](pre-brd-unifier/guides/design-a/Pre-BRD-Template-Sections-v1.0.pptx) | [Word](pre-brd-unifier/guides/design-b/Pre-BRD-Template-v1.0.docx) · [Deck](pre-brd-unifier/guides/design-b/Pre-BRD-Template-Sections-v1.0.pptx) |
| 🟢 Product management | `brd-unifier` | [Word](brd-unifier/guides/design-a/BRD-Template-v1.0.docx) · [Deck](brd-unifier/guides/design-a/BRD-Template-Sections-v1.0.pptx) | [Word](brd-unifier/guides/design-b/BRD-Template-v1.0.docx) · [Deck](brd-unifier/guides/design-b/BRD-Template-Sections-v1.0.pptx) |
| 🔵 Architecture and design | `pre-sdd-unifier` | [Word](pre-sdd-unifier/guides/design-a/Pre-SDD-Template-v1.0.docx) · [Deck](pre-sdd-unifier/guides/design-a/Pre-SDD-Template-Sections-v1.0.pptx) | [Word](pre-sdd-unifier/guides/design-b/Pre-SDD-Template-v1.0.docx) · [Deck](pre-sdd-unifier/guides/design-b/Pre-SDD-Template-Sections-v1.0.pptx) |
| 🔵 Architecture and design | `sdd-unifier` | [Word](sdd-unifier/guides/design-a/SDD-Template-v1.0.docx) · [Deck](sdd-unifier/guides/design-a/SDD-Template-Sections-v1.0.pptx) | [Word](sdd-unifier/guides/design-b/SDD-Template-v1.0.docx) · [Deck](sdd-unifier/guides/design-b/SDD-Template-Sections-v1.0.pptx) |
| 🔵 Architecture and design | `lld-unifier` | [Word](lld-unifier/guides/design-a/LLD-Template-v1.0.docx) · [Deck](lld-unifier/guides/design-a/LLD-Template-Sections-v1.0.pptx) | [Word](lld-unifier/guides/design-b/LLD-Template-v1.0.docx) · [Deck](lld-unifier/guides/design-b/LLD-Template-Sections-v1.0.pptx) |
| 🟣 Development | `impl-unifier` | [Word](impl-unifier/guides/design-a/IMPL-Template-v1.0.docx) · [Deck](impl-unifier/guides/design-a/IMPL-Template-Sections-v1.0.pptx) | [Word](impl-unifier/guides/design-b/IMPL-Template-v1.0.docx) · [Deck](impl-unifier/guides/design-b/IMPL-Template-Sections-v1.0.pptx) |
| 🔴 Business review | `business-reviewer-unifier` | [Word](business-reviewer-unifier/guides/design-a/Business-Review-Template-v1.0.docx) · [Deck](business-reviewer-unifier/guides/design-a/Business-Review-Template-Sections-v1.0.pptx) | [Word](business-reviewer-unifier/guides/design-b/Business-Review-Template-v1.0.docx) · [Deck](business-reviewer-unifier/guides/design-b/Business-Review-Template-Sections-v1.0.pptx) |
| ⚪ Learning | `tutorialize-unifier` | [Word](tutorialize-unifier/guides/design-a/Tutorial-Template-v1.0.docx) · [Deck](tutorialize-unifier/guides/design-a/Tutorial-Template-Sections-v1.0.pptx) | [Word](tutorialize-unifier/guides/design-b/Tutorial-Template-v1.0.docx) · [Deck](tutorialize-unifier/guides/design-b/Tutorial-Template-Sections-v1.0.pptx) |

## More detail

| Page | What it covers |
| ---- | -------------- |
| [The stages in detail](docs/stages.md) | Every file each skill writes, what it asks, and when it stops |
| [Conventions and mappings](docs/conventions-and-mappings.md) | Shared rules, who owns each fact, chunk-to-chunk mappings, and the full change flow |
| [Setup and workflow](docs/setup.md) | Installation per agent, all arguments, and the suggested order |
| [Known gaps](_fixtures/known-gaps.md) | What the saved test runs prove, and what they do not |
| [AGENTS.md](AGENTS.md) | How to change a skill: principles, versions, guides, and checks |
