import argparse
import json
import re
import sys
from datetime import datetime, timezone
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))

from merge_proposal import chunk_path
from proposal_master import update_master_status
from proposal_template import COMMENT_RE, FENCE_RE, parse_template
from validate_proposal import MARKER_RE, NA_DEFERRED_RE, REQUIRED_TECHNICAL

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


def is_untouched(body_lines, template_table):
    table_rows = {row.strip() for row in template_table.split("\n") if row.strip()}
    remaining = [line for line in COMMENT_RE.sub("", "\n".join(body_lines)).split("\n")
                 if line.strip() and line.strip() not in table_rows]
    return not remaining or (len(remaining) == 1 and NA_LINE_RE.match(remaining[0].strip()))


def mark(text: str, section, targets, reason: str, whole: bool, fixed=None) -> str:
    reason = clean_reason(reason)
    fixed = {key: clean_reason(value) for key, value in (fixed or {}).items()}
    lines = text.split("\n")
    positions = heading_positions(lines)
    subs = {s.number: s for s in section.subsections}
    unknown = set(targets) - set(subs)
    if unknown:
        raise ValueError(f"Unknown subsections for section {section.number}: {sorted(unknown)}")
    spans = {}
    for n, (i, level, title) in enumerate(positions):
        key = title.split()[0]
        if level == 2 and key in subs:
            end = next((j for j, lvl, _ in positions[n + 1:] if lvl <= 2), len(lines))
            spans[key] = (i, end)
    missing = set(targets) - set(spans)
    if missing:
        raise ValueError(f"Headings not found for {sorted(missing)}. Restore the template headings first.")
    first = min(start for start, _ in spans.values())
    preamble = [l for l in COMMENT_RE.sub("", "\n".join(lines[:first])).split("\n") if l.strip()]
    if whole and preamble != [f"# {section.heading}"]:
        raise ValueError(f"Drafted content found under the section {section.number} heading. Clear it by hand first.")
    drafted = [key for key in targets if not is_untouched(lines[spans[key][0] + 1:spans[key][1]], subs[key].table)]
    if drafted:
        raise ValueError(f"Drafted content found in {sorted(drafted)}. Clear it by hand before marking Not applicable.")
    for key in sorted(targets, key=lambda k: spans[k][0], reverse=True):
        start, end = spans[key]
        lines[start + 1:end] = ["", f"Not applicable: {fixed.get(key, reason)}", ""]
    result = "\n".join(lines)
    if whole:
        if COMMENT_RE.sub("", result).count("<!--"):
            raise ValueError("Unclosed author comment in chunk.")
        result = re.sub(r"\n{3,}", "\n\n", COMMENT_RE.sub("", result)).strip() + "\n"
    return result


def main() -> int:
    parser = argparse.ArgumentParser(description="Replace untouched template subsections with one reasoned Not applicable line.")
    parser.add_argument("proposal_dir")
    parser.add_argument("--audience", choices=["technical", "financial"], required=True)
    parser.add_argument("--target", action="append", required=True,
                        help="Section number (whole section) or subsection number such as 8.2. Repeat for several.")
    parser.add_argument("--reason", required=True, help="Tender-based reason, one line.")
    args = parser.parse_args()
    root = Path(args.proposal_dir).resolve()
    try:
        manifest_path = root / "internal" / "manifest.json"
        manifest = json.loads(manifest_path.read_text(encoding="utf-8-sig"))
        sections = {s.number: s for s in parse_template()}
        bases = {t.split(".")[0] for t in args.target}
        if len(bases) != 1:
            raise ValueError("Mark one section per run.")
        base = bases.pop()
        entry = next((e for e in manifest.get(args.audience, []) if e.get("section") == base), None)
        if base not in sections or entry is None:
            raise ValueError(f"Section {base} is not a template section planned for the {args.audience} audience.")
        whole = base in args.target
        targets = [s.number for s in sections[base].subsections] if whole else args.target
        if args.audience == "technical" and set(targets) & set(REQUIRED_TECHNICAL):
            required = ", ".join(sorted(set(targets) & set(REQUIRED_TECHNICAL), key=lambda n: [int(x) for x in n.split(".")]))
            raise ValueError(f"{required} must be answered in every technical proposal. Mark other subsections one by one.")
        path = chunk_path(root, args.audience, entry)
        fixed = {key: value for (audience, key), value in FIXED_REASONS.items() if audience == args.audience}
        path.write_text(mark(path.read_text(encoding="utf-8-sig"), sections[base], targets, args.reason, whole, fixed),
                        encoding="utf-8", newline="\n")
        if whole:
            previous_status = entry.get("status")
            entry["status"] = "Not applicable"
            manifest["updated_utc"] = datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")
            manifest_path.write_text(json.dumps(manifest, indent=2, ensure_ascii=False) + "\n", encoding="utf-8", newline="\n")
            update_master_status(root, manifest, entry, previous_status)
    except (ValueError, OSError) as error:
        print(f"mark_not_applicable.py: error: {error}", file=sys.stderr)
        return 2
    print(f"Marked {', '.join(targets)} Not applicable in {path.relative_to(root).as_posix()}"
          + (" and set its status to Not applicable." if whole else "."))
    return 0


if __name__ == "__main__":
    sys.exit(main())
