# Client presentation decks (`deck`)

A deck presents one audience's combined proposal to the client. It adds no commitment, figure, date or claim that the proposal does not hold.

## Inputs

- **Content.** The current combined proposal, `<AUDIENCE>-<slug>-v<baseline>-MERGED.md`. Run `merge_proposal.py` first. The outline step refuses a missing or stale merge. In `parts` generation a deck cannot be planned from a preview merge: wait until no included section is `Pending` and run the canonical merge. When the client asked for a mapped submission, plan from the canonical merge and use the submission's headings on the slides.
- **Design.** When the client or bid owner supplies a sample deck, follow its layouts, fonts, colours, logo placement and slide size. Pass it with `--template` and record in the outline which sample layout serves each pattern. Without a sample, use the [default template](../assets/deck-template/proposal-deck-template.pptx). It is anonymous: seven pattern slides in a dark theme, with bracketed placeholders and no names or logos.

| Default slide | Pattern | Use |
| --- | --- | --- |
| 1 | cover | Project, client, audience, version, date and reference |
| 2 | key-figures | Three source-backed figures, two columns and one takeaway |
| 3 | process | Up to five steps, such as phases or next steps |
| 4 | six-cards | Up to six problems, risks or strengths |
| 5 | table | Rows from a proposal table, such as objectives or milestones |
| 6 | card-grid | Up to seven capabilities, roles or services |
| 7 | two-columns | A side-by-side comparison, such as in scope and out of scope |

## Steps

1. `python scripts/deck.py outline <proposal> --audience technical|financial [--template <sample.pptx>]` writes `internal/<audience>-deck-outline.md`: the slide plan, its pattern, the cited sections, the content found and a status for each slide.
2. Build the deck on a copy of the template with the host's PowerPoint tools. Duplicate a pattern slide for each planned slide, fill every placeholder, delete unused cards, then delete the pattern slides. Give each slide one message and a headline that states it, and show each fact on one slide only. Take words and figures from the cited sections. Cite those sections in the speaker notes. Leave out slides marked `Skip`. For `Check`, settle the decision or open question in that section and merge again before the slide is shared.
3. Save the deck as `<AUDIENCE>-<slug>-v<baseline>-DECK.pptx` beside the merged file. It is a companion file: release validation does not list it, so step 4 is its gate. Clear the author, company and title properties of a supplied sample.
4. `python scripts/deck.py check <proposal> <deck> --audience technical|financial --forbid "<name>"` reports placeholders, clarification markers, template notes, internal file names, question IDs never sent to the client, internal `SRC` and `REQ` IDs and, in a technical deck, amounts with a currency, quoting each amount. It also reads the file properties, masters, layouts, charts, embedded chart data, object names, alt text and comments for forbidden names and internal file names, and reports comments left in the deck. Repeat `--forbid` for each name that must not appear, such as the owner of a sample design or another client.
5. Render every slide and look at it: overflow, overlap, contrast and, for Arabic, right-to-left layout.
6. After a merge that changes a cited section, run the outline again and update the deck. The outline records the merged file's SHA-256.

## Rules

- Prices appear only in a financial deck, built from the financial merge after the prices are approved.
- Use the proposal's IDs, terms and figures unchanged. Leave out open questions, internal records and the BRD handoff.
- Keep the default template anonymous. Put the bidder's name and logo only where its placeholders ask, from approved inputs.
- The deck is a draft until the bid owner approves it. The scripts never send, sign or approve it.
