import argparse
import json
import re
import sys
from datetime import datetime, timezone
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))

from merge_proposal import chunk_path, read_manifest
from proposal_master import console, update_master_status
from proposal_template import COMMENT_RE, FENCE_RE, TAG_RE, parse_template
from validate_proposal import MANDATORY_HOMES, MARKER_RE, NA_DEFERRED_RE, REQUIRED_TECHNICAL, STOCK_REASON_RE, mandatory_requirements

TECHNICAL_PRICING_REASON = "this technical volume excludes priced schedules."
FIXED_REASONS = {("technical", "20.7"): TECHNICAL_PRICING_REASON}
HEADING_RE = re.compile(r"^(#{1,6}) (.+?)\s*#*\s*$")
NA_LINE_RE = re.compile(r"^Not applicable:\s*\S.*$")


def clean_reason(reason: str) -> str:
    reason = (reason or "").strip()
    if not re.search(r"\w", reason) or "\n" in reason or MARKER_RE.search(reason) or "<!--" in reason:
        raise ValueError("Give one plain-line reason without draft markers.")
    if NA_DEFERRED_RE.search(reason):
        raise ValueError("Give a settled reason. While the answer is pending, keep the subsection and add a "
                         "[NEEDS CLARIFICATION Q-NNN: question] marker instead.")
    if STOCK_REASON_RE.fullmatch(reason.strip(" .")):
        raise ValueError("Give the tender-based reason, not a stock word such as N/A.")
    return reason if reason[-1] in ".!?" else reason + "."


def heading_positions(lines):
    found, fenced = [], False
    for i, line in enumerate(lines):
        if FENCE_RE.match(line):
            fenced = not fenced
            continue
        match = None if fenced else HEADING_RE.match(line)
        if match:
            found.append((i, len(match.group(1)), match.group(2).strip()))
    return found


def remaining(body_lines, template_table):
    table_rows = {row.strip() for row in template_table.split("\n") if row.strip()}
    return [line for line in COMMENT_RE.sub("", "\n".join(body_lines)).split("\n")
            if line.strip() and line.strip() not in table_rows and not TAG_RE.match(line.strip())]


def is_untouched(body_lines, template_table):
    left = remaining(body_lines, template_table)
    return not left or (len(left) == 1 and NA_LINE_RE.match(left[0].strip()))


def subsection_spans(lines, section):
    positions = heading_positions(lines)
    subs = {s.number: s for s in section.subsections}
    spans = {}
    for n, (i, level, title) in enumerate(positions):
        key = title.split()[0]
        if level == 2 and key in subs:
            end = next((j for j, lvl, _ in positions[n + 1:] if lvl <= 2), len(lines))
            spans[key] = (i, end)
    return spans


def progress(text: str, section) -> dict:
    lines = text.split("\n")
    subs = {s.number: s for s in section.subsections}
    found = {}
    for key, (start, end) in subsection_spans(lines, section).items():
        left = remaining(lines[start + 1:end], subs[key].table)
        found[key] = "blank" if not left else "na" if len(left) == 1 and NA_LINE_RE.match(left[0].strip()) else "drafted"
    return found


def mark(text: str, section, targets, reason: str, whole: bool, fixed=None, replace=False) -> str:
    reason = clean_reason(reason)
    fixed = {key: clean_reason(value) for key, value in (fixed or {}).items()}
    lines = text.split("\n")
    subs = {s.number: s for s in section.subsections}
    unknown = set(targets) - set(subs)
    if unknown:
        raise ValueError(f"Unknown subsection(s) for section {section.number}: {', '.join(sorted(unknown))}. "
                         f"Use one of {', '.join(subs)}, or {section.number} for the whole section.")
    spans = subsection_spans(lines, section)
    missing = set(targets) - set(spans)
    if missing:
        raise ValueError(f"Headings not found for {', '.join(sorted(missing))}. Restore the template headings first.")
    first = min(start for start, _ in spans.values())
    preamble = [l for l in COMMENT_RE.sub("", "\n".join(lines[:first])).split("\n") if l.strip()]
    if whole and preamble != [f"# {section.heading}"]:
        raise ValueError(f"Drafted content found under the section {section.number} heading. Clear it by hand first.")
    drafted = [key for key in targets if not is_untouched(lines[spans[key][0] + 1:spans[key][1]], subs[key].table)]
    if drafted:
        raise ValueError(f"Drafted content found in {', '.join(sorted(drafted))}. Clear it by hand before marking Not applicable.")
    reasoned = {}
    for key in targets:
        left = remaining(lines[spans[key][0] + 1:spans[key][1]], subs[key].table)
        if left and left[0].strip() != f"Not applicable: {fixed.get(key, reason)}":
            reasoned[key] = left[0].strip()
    if reasoned and not replace:
        found = "; ".join(f"{key} {line!r}" for key, line in sorted(reasoned.items()))
        raise ValueError(f"Already marked with another reason: {found}. Pass --replace to change the reason, "
                         "or target only the other subsections.")
    for key in sorted(targets, key=lambda k: spans[k][0], reverse=True):
        start, end = spans[key]
        lines[start + 1:end] = ["", f"Not applicable: {fixed.get(key, reason)}", ""]
    result = "\n".join(lines)
    if whole:
        if COMMENT_RE.sub("", result).count("<!--"):
            raise ValueError("Unclosed author comment in the chunk. Close each <!-- with --> by hand, then run again.")
        result = re.sub(r"\n{3,}", "\n\n", COMMENT_RE.sub("", result)).strip() + "\n"
    elif "blank" not in progress(result, section).values():
        lines = result.split("\n")
        first = min(start for start, _ in subsection_spans(lines, section).values())
        head = re.sub(r"\n{3,}", "\n\n", COMMENT_RE.sub("", "\n".join(lines[:first]))).rstrip("\n") + "\n"
        result = head + "\n" + "\n".join(lines[first:])
    return result


def section_status(current: str, kinds: dict) -> str:
    if kinds and all(kind == "na" for kind in kinds.values()):
        return "Not applicable"
    if current == "Pending" and kinds and "blank" not in kinds.values():
        return "Draft"
    return current


def main() -> int:
    console()
    parser = argparse.ArgumentParser(description="Replace untouched template subsections with one reasoned Not applicable line.")
    parser.add_argument("proposal_dir")
    parser.add_argument("--audience", choices=["technical", "financial"], required=True)
    parser.add_argument("--target", action="append", required=True,
                        help="Section number (whole section) or subsection number such as 8.2. Repeat for several.")
    parser.add_argument("--reason", required=True, help="Tender-based reason, one line.")
    parser.add_argument("--replace", action="store_true", help="Replace an existing Not applicable reason.")
    args = parser.parse_args()
    root = Path(args.proposal_dir).resolve()
    try:
        manifest_path = root / "internal" / "manifest.json"
        if not manifest_path.is_file():
            raise ValueError(f"Missing {manifest_path}. Create the proposal with init_proposal.py first.")
        manifest = read_manifest(manifest_path)
        sections = {s.number: s for s in parse_template()}
        bases = {t.split(".")[0] for t in args.target}
        if len(bases) != 1:
            raise ValueError(f"The targets span sections {', '.join(sorted(bases, key=lambda k: k.zfill(3)))}. Mark one section per run.")
        base = bases.pop()
        entry = next((e for e in manifest.get(args.audience) or [] if e.get("section") == base), None)
        if not manifest.get(args.audience):
            raise ValueError(f"The manifest plans no {args.audience} proposal (proposal_type "
                             f"{manifest.get('proposal_type', 'not set')}). Use --audience for a planned audience.")
        if base not in sections:
            raise ValueError(f"Section {base} is not a template section. Use 1 to 21.")
        if entry is None:
            raise ValueError(f"Section {base} is not in the {args.audience} plan. Technical proposals use sections 1 to 18, "
                             "20 and 21; financial proposals use 1, 2, 19, 20 and 21.")
        whole = base in args.target
        targets = [s.number for s in sections[base].subsections] if whole else args.target
        if args.audience == "technical" and set(targets) & set(REQUIRED_TECHNICAL):
            required = ", ".join(sorted(set(targets) & set(REQUIRED_TECHNICAL), key=lambda n: [int(x) for x in n.split(".")]))
            raise ValueError(f"{required} must be answered in every technical proposal. Mark other subsections one by one.")
        locked = sorted(set(targets) & set(MANDATORY_HOMES), key=lambda n: [int(x) for x in n.split(".")])
        reqs = mandatory_requirements(root) if args.audience == "technical" and locked else []
        if reqs:
            shown = ", ".join(reqs[:5]) + (", ..." if len(reqs) > 5 else "")
            raise ValueError(f"{', '.join(locked)} must be answered while internal/requirement-register.md holds {len(reqs)} "
                             f"mandatory requirement(s) ({shown}). Draft the response instead, or mark other subsections one by one.")
        path = chunk_path(root, args.audience, entry)
        if not path.is_file():
            raise ValueError(f"Missing {path.relative_to(root).as_posix()}. Restore it from a copy of the proposal folder, then run again.")
        fixed = {key: value for (audience, key), value in FIXED_REASONS.items() if audience == args.audience}
        text = mark(path.read_text(encoding="utf-8-sig"), sections[base], targets, args.reason, whole, fixed, args.replace)
        path.write_text(text, encoding="utf-8", newline="\n")
        previous_status = entry.get("status")
        status = "Not applicable" if whole else section_status(previous_status, progress(text, sections[base]))
        if status != previous_status:
            entry["status"] = status
            manifest["updated_utc"] = datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")
            manifest_path.write_text(json.dumps(manifest, indent=2, ensure_ascii=False) + "\n", encoding="utf-8", newline="\n")
        update_master_status(root, manifest, entry)
    except (ValueError, OSError) as error:
        print(f"mark_not_applicable.py: error: {error}", file=sys.stderr)
        return 2
    print(f"Marked {', '.join(targets)} Not applicable in {path.relative_to(root).as_posix()}"
          + (f" and set its status to {status}." if status != previous_status else "."))
    return 0


if __name__ == "__main__":
    sys.exit(main())
