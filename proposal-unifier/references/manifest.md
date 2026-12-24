# Manifest and Submission Records

The manifest, BRD reconciliation, submission mapping and attachment records. Other records are in [records](records.md).

## Manifest (`internal/manifest.json`)

Create it with `scripts/init_proposal.py` (see [init_proposal.py](scripts-and-checks.md#init_proposalpy)) rather than by hand, then keep it in step with the master. Use project-relative paths from the proposal folder, UTF-8, a stable slug and a separate bid baseline. The skill version identifies the template and scripts, independent of the bid version.

This example shows a complete financial-only plan at intake. Replace the illustrative file, digest and identity values with verified inputs. For technical runs create one entry per chapter 1 to 18, 20 and 21 from the [chunk index](../assets/proposal-template-chunks/README.md). For `both` maintain both lists.

```json
{
  "skill_version": "0.8",
  "project": "Service renewal",
  "client": "Example authority",
  "service_provider": "",
  "slug": "renewal",
  "input": "from-rfp",
  "tender_ref": "<reference>",
  "baseline": "v0.1",
  "language": "English",
  "mode": "chunks",
  "generation": "parts",
  "proposal_type": "financial",
  "proposal_master_required": true,
  "brd_handoff": false,
  "status": "Draft",
  "updated_utc": "2026-12-14T12:00:00Z",
  "technical": [],
  "financial": [
    {"order": 1, "section": "1", "file": "financial/chunks/01-cover-page-and-document-control.md", "status": "Pending", "include": true},
    {"order": 2, "section": "2", "file": "financial/chunks/02-submission-letter-and-confidentiality.md", "status": "Pending", "include": true},
    {"order": 3, "section": "19", "file": "financial/chunks/19-financial-proposal-and-commercial-terms.md", "status": "Pending", "include": true},
    {"order": 4, "section": "20", "file": "financial/chunks/20-appendices-and-supporting-documents.md", "status": "Pending", "include": true},
    {"order": 5, "section": "21", "file": "financial/chunks/21-declaration-and-proposal-acceptance.md", "status": "Pending", "include": true}
  ],
  "submission_order": {},
  "source_register_required": true,
  "sources": [{"id":"SRC-001","path":"../tender.pdf","sha256":"<SHA-256>"}],
  "attachments": [],
  "price_reviews": []
}
```

- Setup sets `proposal_master_required` to `true` for new projects. The README must link the working master. The master must link the manifest, each included numbered section, the source register when required and the BRD handoff when requested. Missing links or a section status that conflicts with the manifest in the generated table are partial during drafting and block release. Older manifests without this flag retain their original checks.
- `input` is `from-rfp` for a tender package or `from-sow` for a statement of work or BRD. A manifest without it counts as `from-rfp`. `tender_ref` holds the tender, SoW or BRD reference.
- `service_provider` holds the name of the company that makes the offer. While it is empty the files keep `{service-provider}`. The proposal master keeps the placeholder for good, and `{client}` for the buyer, so read both names here. Fill it with [set_service_provider.py](scripts-and-checks.md#set_service_providerpy).
- `proposal_type` is `technical`, `financial` or `both`. Keep unused lists empty. Include all planned canonical chapters in ascending order from the first checkpoint. Use unique string IDs and increasing integer order. A lettered extension such as `20A` immediately follows its parent or previous sibling.
- Each file lives directly in its audience's `chunks/` directory. Use `Pending` for unwritten work, `Draft` for written work, `Needs decision` for unresolved commitments, `Reviewed` after actual review, and `Not applicable` for chapters with reasoned lines under every subsection. Reviewed is distinct from signed or approved.
- Keep `include` true for planned deliverables. Excluding a file requires an `exclusion_reason` before release. An excluded or pending file cannot substantiate a submitted response. Prefer the mapping below for presentation changes.
- Set `brd_handoff` true only for a requested or confirmed BRD input, at `internal/brd-handoff.md`. Its rules are in [optional BRD handoff](chunking-and-parts.md#optional-brd-handoff) and below.

### BRD reconciliation

Keep the handoff optional. Record the exact proposal baseline in the first section. For financial-only work, use the related technical proposal as the baseline for technical requirements, problems, objectives and tests. If the handoff covers only registered business obligations in the financial file, set an explicit `handoff_requirements` list. Keep amounts out and use only references supported by that baseline. By default include the technical obligations in the two requirement registers. For a narrower BRD set the optional manifest field `handoff_requirements` to a nonempty list such as `["REQ-001", "REQ-P-004-001"]`. Explain exclusions and list outstanding decisions with owners. Confirm the scope with the product owner before treating an item as authorized.

- Keep the template headings in order. Use one row per PRB in the business problems table, with the original SRC references in the impact cell and the same OBJ links or outside-scope reason as 4.2. Carry these objectives into the business need.
- In the scope table give each selected REQ and original SRC in column 1, the proposal location and applicable DEL and AT references in column 3, and the authorizing SRC, clause, date and limits in column 5. If approval is outstanding, write `Pending`. A bid, option or award alone cannot activate conditional work.
- Map each included requirement to a journey, shared expectation, technical mandate or open decision. For journeys retain the Traceability and Acceptance row labels and carry the REQ, PRB, OBJ and AT references into those rows. For an explicit exclusion write `Excluded: <reason>` in scope and timing. Follow each selected obligation through its personas, recovery paths, rules, acceptance, evidence and dependencies. Cross-check the decision record and open questions. Remove priced content. Replace all prompts and mark each of the five checks [x] only after verifying the corresponding statement. The script checks references and formatting. A reviewer verifies that the authority really covers the stated work.

### Tender-specific submission mapping

Leave `submission_order` empty for a canonical merge. To prepare a separate submission draft, set the key for each requested audience. This example is the **value** of `submission_order` for the financial plan above.

```json
{
  "financial": {
    "title": "Service renewal | Financial offer",
    "sections": [
      {"section":"1","heading":"1. Offer identification"},
      {"section":["2","21"],"heading":"2. Letter and declarations"},
      {"section":"19","heading":"3. Price and terms"},
      {"section":"20","heading":"4. Supporting schedules"}
    ],
    "headings": {"19.3":"3.3 Price schedule","21.1":"2.3 Authorized declaration"},
    "omit": {"21.2":"The buyer requests the service provider declaration only."}
  }
}
```

Provide a complete `submission_order` for each mapped audience. Map each included section or lettered extension once, or key its omission by ID with the tender-based reason. A grouped heading retains the bodies of all listed chapters. Use `headings` for every subsection that needs a new number, title or translation. Entries not renamed keep their working headings. Use `omit` for permitted removals. To preserve a buyer-required technical 20.7 non-applicability line, provide an explicit `headings` entry for it. Otherwise the technical submission omits 20.7 automatically. Keep a response home for each obligation after omissions. Never use omissions to hide exceptions.

Use inline Markdown links to retained chapters, headings or real audience attachments, and keep supporting files in the appropriate attachment directory. Examples from a technical chunk include `[Design](06-proposed-solution-and-technical-architecture.md#66-nonfunctional-requirements)` and `[Certificate](../attachments/certificate.pdf)`. Use the actual anchor in the original chunk. The merger updates supported links and headings. Check free-text references, numbering, body language, contents and forms separately.

### Attachment and warning records

For each file due with the bid, record one entry in `attachments` with its audience, evidence ID, relative path and verification flag. Keep pending evidence visible with an empty path and `verified` false. Reference required proof in the corresponding requirement row. Future test reports belong with deliverable acceptance. Only mark a supplied file as verified after inspecting it against the stated claim.

```json
{"id":"EV-001","audience":"technical","file":"technical/attachments/certificate.pdf","verified":true,"sha256":"<SHA-256 of the reviewed file>"}
```

After inspecting the actual attachment, record its SHA-256 with `Get-FileHash -Algorithm SHA256 -LiteralPath <file>` or an equivalent digest tool. A replacement invalidates verification. Review it again before updating the hash. Register every linked attachment even if it has no separate evidence requirement. Keep internal links, previews, handoffs and unverified files out of the buyer copy.

When technical price warnings occur, remove bid prices. Keep prices out of project titles and submission heading overrides. If every warning in a technical chunk is confirmed permissible, for example a required past contract value, record the exact section, digest reported by the validator and documented reason in `price_reviews`. The digest changes when the chunk text changes. Never whitelist real bid prices.

```json
{"section":"17","sha256":"<reported chunk digest>","reason":"<reviewer, date and source permitting this historical amount>"}
```
