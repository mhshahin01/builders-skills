import argparse
import re
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))

from proposal_master import console
from clarifications import STATUSES, BUYER_HEADERS, BUYER_HEADERS_AR, CATEGORIES_AR, CATEGORY_KEYS, FILE, STATUS_KEYS, amount_rows, buyer_copies, buyer_errors, empty, id_errors, internal_register_ids, key, register_rows


def cell(value):
    return re.sub(r"(?<!\\)\|", r"\\|", value)


def export(root: Path, round_no: int, title: str, headers=BUYER_HEADERS, arabic=False, amounts_checked=False) -> tuple:
    if round_no < 1:
        raise ValueError(f"--round must be 1 or more, not {round_no}. Number clarification rounds from 1.")
    if len(headers) != len(BUYER_HEADERS):
        raise ValueError(f"Give {len(BUYER_HEADERS)} column headers in --headers, separated by |, not {len(headers)}.")
    if not (root / FILE).is_file():
        raise ValueError(f"Missing {FILE} in {root}. Pass the proposal folder that holds it, or create the proposal with init_proposal.py.")
    rows, errors = register_rows((root / FILE).read_text(encoding="utf-8-sig"))
    chosen = [r for r in rows if STATUS_KEYS.get(key(r[8])) == "Open"]
    errors += id_errors(rows, internal_register_ids(root / "internal" / "open-items.md"))
    errors += [f"{r[0] or 'Row'}: status {r[8]!r} is not one of: {', '.join(STATUSES)}." for r in rows if STATUS_KEYS.get(key(r[8])) is None]
    errors += [f"{r[0]}: Sent is filled. Set the status to Sent, or clear Sent if it was never sent." for r in chosen if not empty(r[7])]
    errors += [e for r in chosen for e in buyer_errors(r)]
    if arabic:
        errors += [f"{r[0]}: --arabic needs the description and details in Arabic. Write them in Arabic first."
                   for r in chosen if not re.search(r"[\u0600-\u06ff]", r[2]) or not re.search(r"[\u0600-\u06ff]", r[3])]
    if not amounts_checked:
        errors += [f"{qid}: amount in the buyer columns. Keep only amounts the buyer published, then add --amounts-checked."
                   for qid in amount_rows(chosen)]
    copies, copy_errors = buyer_copies(root)
    errors += copy_errors
    sent = {cells[0]: name for name, copied in copies.items() for cells in copied}
    errors += [f"{r[0]}: already in {sent[r[0]]}. Set it to Sent, or delete that copy if it was never sent."
               for r in chosen if r[0] in sent]
    if errors:
        raise ValueError(" ".join(errors))
    if not chosen:
        raise ValueError(f"No Open rows in {FILE}, so nothing was written. Add each question for the buyer as an Open row first.")
    out = root / f"open-items-round-{round_no}-BUYER.md"
    lines = [f"# {title}", "", "| " + " | ".join(headers) + " |", "| " + " | ".join("---" for _ in headers) + " |"]
    for r in chosen:
        category = CATEGORIES_AR[CATEGORY_KEYS[key(r[1])]] if arabic else CATEGORY_KEYS[key(r[1])]
        lines.append("| " + " | ".join(cell(v) for v in (r[0], category, r[2], r[3])) + " |")
    with out.open("x", encoding="utf-8", newline="\n") as stream:
        stream.write("\n".join(lines) + "\n")
    return out, len(chosen)


def main() -> int:
    console()
    parser = argparse.ArgumentParser(description="Write the Open buyer questions as a buyer copy without internal columns.")
    parser.add_argument("proposal_dir")
    parser.add_argument("--round", type=int, required=True, help="Clarification round number")
    parser.add_argument("--title", help="Heading in the language of the questions")
    parser.add_argument("--headers", help="Four column headers in the bid language, separated by |")
    parser.add_argument("--amounts-checked", action="store_true", help="Every amount in the buyer columns is the buyer's own")
    parser.add_argument("--arabic", action="store_true", help="Write Arabic column headers and category names")
    args = parser.parse_args()
    default = BUYER_HEADERS_AR if args.arabic else BUYER_HEADERS
    title = args.title or ("طلبات الاستيضاح" if args.arabic else "Clarification requests")
    headers = tuple(h.strip() for h in args.headers.split("|")) if args.headers else default
    try:
        out, count = export(Path(args.proposal_dir).resolve(), args.round, title, headers, args.arabic, args.amounts_checked)
    except (ValueError, OSError) as error:
        print(f"export_clarifications.py: error: {error}", file=sys.stderr)
        return 2
    print(f"Wrote {count} question(s) to {out.name}. After sending, set each row to Sent with the round, date and buyer reference.")
    return 0


if __name__ == "__main__":
    sys.exit(main())
