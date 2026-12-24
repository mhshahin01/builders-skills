# Scripts and checks

This page is the home of what each script does and what the validator checks. Run every script from the skill directory. Replace `<proposal>` with the proposal folder, usually `<RFP>/proposal`. The scripts do not create official forms or Office files. No file is submitted, signed or approved automatically.

Exit codes: 0 means no failed mechanical check for that mode. 1 means a failed check (`validate_proposal.py`, `deck.py check`). 2 means the script refused to run, for example a missing proposal folder or manifest, an existing file or a bad argument, and printed why. On a console that cannot show a character, such as an en dash in a path, the scripts replace it instead of failing; piped output is UTF-8.

## init_proposal.py

`python scripts/init_proposal.py <proposal> --type technical|financial|both --project "<name>" --client "<buyer>" [--service-provider "<name>"] [--input from-rfp|from-sow] [--source <file or folder>] [--tender-ref "<reference>"] [--slug <slug>] [--baseline v0.1] [--language English] [--mode chunks|combined] [--generation parts|whole] [--brd-handoff] [--dry-run]`

- Defaults: `--input from-rfp`, `--baseline v0.1`, `--language English`, `--mode chunks`, `--generation parts`. `--baseline` is the first version label used in merged file names. `--language` is the proposal language recorded in the manifest; keep `English` unless the user asked for a version in another language and the English one is complete. `--mode combined` also requires a current merge of each requested audience before release. `--generation` sets the [staged generation](chunking-and-parts.md#staged-generation): `parts` pauses at each checkpoint, `whole` runs on. Each value can be changed later in the [manifest](manifest.md#manifest-internalmanifestjson).

- `--service-provider` puts that name in place of `{service-provider}` in every file it creates except the proposal master, and records it in the manifest. Without it the placeholder stays.
- It creates `internal/manifest.json`, the requested audience `chunks/` with every planned section copied from the template as `Pending`, empty `attachments/` folders, a blank `open-items.md` for questions to the buyer, the [presales to-do](records.md#presales-to-do) `22-todo.md` and, with `--brd-handoff`, a blank `internal/brd-handoff.md`.
- It creates the project `README.md` and the working [proposal master](records.md#proposal-master) `<slug>-proposal-master.md` in the project root. The README links to the master. The master names no company: it holds `{client}` and `{service-provider}`.
- It hashes each `--source`, derives a Unicode slug from the project, including Arabic titles, unless `--slug` is given (it drops marks such as the hamza, so `إدارة` becomes `ادارة`; pass `--slug` to keep them), and refuses to overwrite any existing file. Use `--dry-run` to print the manifest only.
- With `--source` it also creates `internal/source-register.md` with IDs, paths and hashes, and sets `source_register_required` to `true`. Complete the rest as set out in the [source register](records.md#source-register).
- It also writes `internal/requirement-register.md`, `internal/open-items.md`, `internal/decision-log.md`, `internal/evidence-register.md` and `internal/review-checklist.md` with the table headers from [records](records.md), skipping any that already exist.
- `--input from-sow` records a statement of work or BRD, with an SDD when there is one, as the source and needs at least one `--source`. A `--source` folder registers each file in name order, skipping hidden folders.
- For technical runs it pre-fills 20.7 with `Not applicable: this technical volume excludes priced schedules.`

## set_service_provider.py

`python scripts/set_service_provider.py <proposal> --name "<name>"`

- It puts the name in place of `{service-provider}` in the chunks, the to-do and the internal records, records it in the manifest and lists the changed files. Merge again, and rebuild any deck, afterwards.
- It leaves the proposal master, merged files, buyer copies and deck outlines alone. It refuses to change a name that is already set.

## mark_not_applicable.py

`python scripts/mark_not_applicable.py <proposal> --audience technical|financial --target <N or N.M> --reason "<tender-based reason>" [--replace]`

- It replaces untouched template subsections with one `Not applicable: <reason>.` line. Target a whole section (`8`) or subsections (`8.2`, repeatable) within one section.
- A whole-section target removes the remaining guidance and updates the status in the manifest and the matching row of the standard working master. Update a custom index manually.
- It refuses any subsection or section preamble that already holds drafted text.
- When a subsection run leaves no blank subsection, it also removes the section guidance and moves a `Pending` status to `Draft`.
- Each run brings the matching master row in line with the manifest status.
- It refuses to change an existing reason unless `--replace` is given. It rejects reasons that the [Not applicable rule](chunking-and-parts.md#audience-mapping) does not allow.

## proposal_master.py

`python scripts/proposal_master.py sync <proposal>` copies every section's status, "Include in merge" and "Exclusion reason" from the manifest to the standard master after manual manifest edits. The validator's `Proposal master coverage` is Partial in draft and Failed in release while the master and the manifest differ, or an excluded section has no reason; run `sync` to fix it.

## merge_proposal.py

`python scripts/merge_proposal.py <proposal> --audience technical|financial|both [--submission | --preview]`, choosing one audience value.

- The canonical merge creates `<AUDIENCE>-<slug>-v<baseline>-MERGED.md` and preserves source chunks. The `*-MERGED.md` draft uses canonical headings demoted one level below the project title.
- `--submission` applies the recorded [submission mapping](manifest.md#tender-specific-submission-mapping) and creates a separate `*-SUBMISSION.md`.
- `--preview` merges only non-Pending chunks into `<AUDIENCE>-<slug>-v<baseline>-PREVIEW.md`, lists the pending sections at the top and marks links to them `(pending)`. It cannot be combined with `--submission`. A preview is internal: never send it, and archive it outside the delivery folder before release.

## export_clarifications.py

`python scripts/export_clarifications.py <proposal> --round N --title "<heading>" [--arabic | --headers "<four headers>"] [--amounts-checked]` writes the buyer copy of the `Open` questions. Its options, refusals and the send procedure are in [buyer clarifications](records.md#buyer-clarifications).

## deck.py

`deck.py outline`, `deck.py build` and `deck.py check` plan, build and check a client deck. Their behavior is in [presentation decks](decks.md#steps).

## validate_proposal.py

`python scripts/validate_proposal.py <proposal> [--release] [--out <file>]`

### Report and modes

- The default validation report is `internal/validation-results.json`. Use `--out <file>` for a separate report. The validator records mode, timestamp, baseline, checks, evidence and limitations. Record findings in the review checklist.
- Draft validation reports planned work, gaps and warnings separately from failures. Draft checks can return `Partial` with exit 0 for explicitly pending scope or warnings. Inspect partial and skipped checks. An unrequested merge can remain `Not run`.
- The validator checks recorded locations, file presence and structure. Source reconciliation checks the register against the manifest.

### Rules the checks enforce

The rules live in their own homes. The validator checks them mechanically:

- Headings, section status, `Not applicable` lines, master links and manifest: [chunking and parts](chunking-and-parts.md) and [records](manifest.md#manifest-internalmanifestjson).
- Problem framing, prose minimums for 3.1 and 4.2, PRB and OBJ links, the 4.3 measurement plan and marketing language: [business problems and objectives](records.md#business-problems-and-objectives).
- Delivery boundaries in 5.2, 10.4, 11.1, 14.1 and 16.2: [set the delivery boundaries](source-to-proposal.md#set-the-delivery-boundaries).
- Requirement register columns, response homes and DEL and AT pairs: [requirement register](records.md#requirement-register).
- Buyer clarifications, markers and buyer copies: [buyer clarifications](records.md#buyer-clarifications).
- Presales to-do: [presales to-do](records.md#presales-to-do). Company names in the master: [proposal master](records.md#proposal-master).
- Source register: [source register](records.md#source-register). Attachments and price warnings: [attachment and warning records](manifest.md#attachment-and-warning-records).
- Internal IDs and file names in client text: [identifier maintenance](records.md#identifier-maintenance). Em dashes fail in every mode.
- In technical proposals, the validator compares unambiguous clause, acceptance test and limit references across 4.3, 13.2, 13.5 and 18.1, as set out in the [requirement register](records.md#requirement-register).

### Release checks

Draft and release both fail `Responses to mandatory requirements` when the requirement register holds a mandatory row and 6.1 or 18.1 is `Not applicable` or left out; `mark_not_applicable.py` refuses those targets with exit 2.

`--release` also fails:

- incomplete responses and incomplete required checks;
- pending or unreviewed included chunks, and pending reviews;
- unresolved draft markers, and placeholders such as `[TBD]` or `{{client}}`;
- unverified listed attachments and proof;
- inconsistent section status in the standard master;
- exact copies of current internal records;
- internal file names, record names written as words (decision log, review checklist, evidence register, requirement register), and decision or check IDs in client text;
- explicit author notes in client text: `Note to self`, `Internal note:`, `Private note:`, `Reminder:`, `TODO`, `FIXME` (`Author notes in client text`);
- open steps 1 to 5 in `22-todo.md`, open actions in those steps, and open register items without an action (`Presales to-do awaiting completion`);
- the client or service provider name in the proposal master;
- open rows in `internal/open-items.md` whose owner is the client or whose recommendation is to ask the client, by role or by the manifest client name (`Buyer questions in the internal register`);
- rows in the root `open-items.md` written for the bid team, such as rows that name the bid owner or team, our margin or competitors, or ask in the first person ("do we", "should we", "we still need") (`Internal questions in the buyer register`);
- unresolved warnings, including unreviewed price warnings and marketing warnings in 3.1 and 4.2.

Also for release:

- Combined mode requires the current merge. A mapped release requires its current `*-SUBMISSION.md`. Release validation fails while a preview file exists: archive every root preview, including prior baselines.
- Only a successful release produces a populated `release_inventory`. Per audience it lists the current mapped file if requested, otherwise the current merge when available or the included chunks, plus verified attachments and SHA-256 hashes. It records the audience, role, path and file digest. Compare it against the buyer copy, as set out in the [release review](review-and-clarification.md#review-sequence).

### Check names and modes

Every check the report prints is in one of these groups:

- Failed in draft and release when the rule is broken: `Manifest schema`, `Manifest schema and audience separation`, `Input format and paths`, `Template chunks match proposal-template.md`, `Included chunk headings, content and applicability`, `Responses to mandatory requirements`, `Business problem framing and traceability`, `Delivery boundaries and dependencies`, `Audience attachment locations`, `Clarification IDs resolve`, `Internal documents in output headings`, `Internal review records`, `Markdown table column consistency`, `Presales to-do`, `Release inventory`, `No em dash`.
- Failed in both modes when the rule is broken, and Partial in draft (Failed in release) while their inputs are still pending: `Source integrity`, `Source register reconciliation`, `Requirement coverage`, `Business outcome verification`, `Proposal master coverage`, `Buyer clarifications`, `Local links and anchors resolve`, `Current merged and submission drafts`.
- Partial in draft and Failed in release, because the work is pending or the text must be cleaned before release: `Draft progress`, `Unfinished requirement mapping`, `Buyer clarifications awaiting answers`, `Presales to-do awaiting completion`, `Delivery boundaries awaiting decisions`, `Delivery boundaries awaiting sections`, `Problem evidence awaiting confirmation`, `Problem traceability awaiting solution sections`, `Generic language in problem framing`, `Missing or unverified bid evidence`, `Placeholders in client text`, `Unresolved markers in output headings`, `Internal record names and IDs in client text`, `Internal source and requirement IDs in client text`, `Internal question IDs in client text`, `Links to private registers in client text`, `Author notes in client text`, `Buyer questions in the internal register`, `Internal questions in the buyer register`, `Technical price warnings`, `Clause and acceptance cross-check`, `Internal BRD handoff`.
- Lists for manual review report `Not run` and never fail; see below.

### Lists for manual review

These lists need a person and never fail a run. They match wording, not meaning, so expect false alarms and gaps. Work through them as set out in [review and clarification](review-and-clarification.md#review-sequence).

| List | What it finds |
| --- | --- |
| `Rows for manual comparison` | Grouped clauses and measures that require judgment. |
| `Requirement items for manual review` | Items named in register column 3 that appear nowhere in the response outside section 18. |
| `Requirement owners for manual review` | Register rows without an owner or proof due date. |
| `Review time for manual review` | Deliverables due on or after the date of their approval milestone. |
| `Author notes for manual review` | Softer wording that speaks to the author, such as "confirm with the bid owner", "to be set" and "at release". Explicit note prefixes fail release instead. |
| `Open answers for manual review` | Client text that defers an answer, such as "pending the client's reply", "until the buyer confirms", "to be confirmed" or a bare TBC or TBD. |
| `Internal record columns for manual review` | `internal/decision-log.md`, `review-checklist.md`, `evidence-register.md` or `open-items.md` whose first table lacks a column from [records](records.md). |
| `Schedule prerequisites for manual review` | Items in 11.2 and 11.3 with no matching row in 16.2. |
| `Repeated content for manual review` | 10 or more matching words in two subsections, four words with two figures in three, or the same figure in four or more, outside section 18. |
| `Conflicting durations for manual review` | Durations attached to the same anchor (pilot, contract, phase, hypercare, warranty, stabilization, mobilization, T0 + N, go-live) that differ across subsections. Values are compared in days; days and weeks must match exactly, and a 10% tolerance applies when months, years or working days are involved. |
| `Buyer clarifications without markers for manual review` | Buyer questions with no marker. |
| `Buyer columns with amounts for manual review` | Buyer questions that contain an amount with a currency. |
| `Internal questions addressed to the buyer for manual review` | Open internal questions that ask what the client has or expects, by "the client", "the buyer" or the manifest client name. |

### Limits

These checks cannot judge whether a problem is true or well evidenced. A reviewer still needs to assess claims, translation, required proof, diagrams and the exported files. Inspect attachments for older or reformatted copies of private material. Inspect any Office and PDF conversions and unlabelled amounts separately. No script can certify proposal quality, genuine credentials, signatures or client acceptance.
