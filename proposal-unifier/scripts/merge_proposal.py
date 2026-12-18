import argparse
import json
import re
import sys
from pathlib import Path
from urllib.parse import unquote

sys.path.insert(0, str(Path(__file__).resolve().parent))

from proposal_master import SECTIONS
from proposal_template import FENCE_RE, heading_anchor, headings, strip_comments

LINK_RE = re.compile(r"\]\((<[^>]+>|[^)\s]+)((?:\s+\"[^\"]*\")?)\)")
HANDOFF_RE = re.compile(r"brd-handoff\.md|proposal\s+to\s+BRD\s+handoff|proposal-master\.md|proposal\s+master\s+index", re.I)
TITLES = {"technical": "Technical Proposal", "financial": "Financial Proposal"}
PROBLEM_HOMES = ("3", "4", "3.1", "4.2")


def chunk_path(root: Path, audience: str, entry: dict) -> Path:
    if not isinstance(entry, dict):
        raise ValueError("Legacy chunk entry. Upgrade the manifest to named entries before merging.")
    section = entry.get("section")
    match = re.fullmatch(r"([1-9]\d?)[A-Z]?", section) if isinstance(section, str) else None
    if not match or int(match[1]) not in SECTIONS.get(audience, set()):
        raise ValueError(f"Invalid {audience} section {section!r}")
    raw = entry.get("file")
    root = Path(root).resolve()
    folder = root / audience / "chunks"
    if isinstance(raw, str) and not re.search(r'[:%]', raw) and not HANDOFF_RE.search(raw):
        path = Path(raw.replace("\\", "/"))
        if path.parent == Path(audience, "chunks") and path.suffix == ".md":
            source = root / path
            if source.resolve() == source and source.parent == folder and not source.is_symlink():
                return source
    raise ValueError(f"Expected a Markdown file directly in {audience}/chunks/, got {raw!r}")


def output_path(root: Path, manifest: dict, audience: str, submission=False, preview=False) -> Path:
    slug = manifest.get("slug")
    version = manifest.get("baseline")
    if audience not in TITLES or not isinstance(slug, str) or not re.fullmatch(r"[\w-]+", slug):
        raise ValueError("Expected a valid audience and a project slug containing letters, digits, underscores or hyphens.")
    if not isinstance(version, str) or not re.fullmatch(r"[vV]?\d+(?:\.\d+)*(?:-[\w-]+)?", version):
        raise ValueError("Invalid baseline. Use a version such as v0.1.")
    suffix = "PREVIEW" if preview else "SUBMISSION" if submission else "MERGED"
    path = Path(root).resolve() / f"{audience.upper()}-{slug}-v{version.lstrip('vV')}-{suffix}.md"
    if path.is_symlink() or (path.exists() and (not path.is_file() or path.stat().st_nlink != 1)):
        raise ValueError(f"Unsafe output path {path}")
    return path


def selected_chunks(root, manifest, audience, preview=False):
    entries = manifest.get(audience)
    if not isinstance(entries, list) or manifest.get("proposal_type", "both") not in ("both", audience):
        raise ValueError(f"No {audience} proposal requested in this manifest.")
    selected, skipped = {}, {}
    paths = set()
    for entry in entries:
        if not isinstance(entry, dict) or not isinstance(entry.get("include"), bool):
            raise ValueError("Use current manifest objects with an explicit boolean include flag.")
        if not entry["include"]:
            continue
        path = chunk_path(root, audience, entry)
        section = entry["section"]
        if preview and entry.get("status") == "Pending":
            skipped[path] = section
            continue
        if section in selected or path in paths:
            raise ValueError(f"Duplicate {audience} section or file: {section}, {path.name}")
        status = entry.get("status")
        if status not in ("Draft", "Reviewed", "Needs decision", "Not applicable") or not path.is_file():
            raise ValueError(f"Pending, missing or invalid {audience} chunk: {path.name}")
        if path.stat().st_nlink != 1:
            raise ValueError(f"Expected a standalone file: {path.name}")
        text = strip_comments(path.read_text(encoding="utf-8-sig")).strip()
        if HANDOFF_RE.search(unquote(text)):
            raise ValueError(f"{path.name}: keep the proposal master and BRD handoff outside proposal chunks.")
        titles = [t for level, t in headings(text) if level == 1]
        if len(titles) != 1 or not text.startswith(f"# {section}. ") or not titles[0].startswith(f"{section}. "):
            raise ValueError(f"{path.name}: expected one '# {section}. Title' heading")
        paths.add(path)
        selected[section] = (path, text)
    if not selected:
        raise ValueError(f"No drafted {audience} chunks to preview." if preview else f"No included {audience} chunks.")
    return selected, skipped


def label(value, field):
    if (not isinstance(value, str) or not value.strip() or HANDOFF_RE.search(unquote(value))
            or re.search(r"[\r\n]|<!--|^\s*#|\]\(|<(?:a|img)\s", value, re.I)):
        raise ValueError(f"Expected one plain line for {field}.")
    return value.strip()


def layout(manifest, audience, selected, submission):
    if not submission:
        title = label(manifest.get("project"), "project") + " - " + TITLES[audience]
        return title, [([key], None) for key in selected], {}, {}
    mapping = manifest.get("submission_order")
    plan = mapping.get(audience) if isinstance(mapping, dict) else None
    if not isinstance(plan, dict) or not isinstance(plan.get("sections"), list) or not plan["sections"]:
        raise ValueError(f"Provide submission_order.{audience} with an ordered sections list.")
    omit, names = plan.get("omit", {}), plan.get("headings", {})
    if not isinstance(omit, dict) or not isinstance(names, dict):
        raise ValueError("omit and headings must be objects keyed by section or subsection ID.")
    groups, used = [], set()
    for group in plan["sections"]:
        keys = group.get("section") if isinstance(group, dict) else None
        keys = [keys] if isinstance(keys, str) else keys
        if not isinstance(keys, list) or not keys:
            raise ValueError("Each submission group needs a section ID or list of IDs.")
        for key in keys:
            if not isinstance(key, str) or key not in selected or key in used or key in omit:
                raise ValueError(f"Unknown, duplicate or omitted section in submission order: {key!r}")
            used.add(key)
        groups.append((keys, label(group.get("heading"), "submission heading")))
    missing = selected.keys() - used - omit.keys()
    if missing:
        raise ValueError(f"Map or explain omitted sections: {sorted(missing)}")
    subsections = {t.split()[0] for key in used if key.isdigit()
                   for level, t in headings(selected[key][1]) if level == 2}
    if omit.keys() - selected.keys() - subsections or names.keys() - subsections or names.keys() & omit.keys():
        raise ValueError("Unknown or conflicting omission or subsection heading override.")
    if audience == "technical" and (set(PROBLEM_HOMES) & omit.keys() or not {"3", "4"} <= used):
        raise ValueError("Keep the business problem (3.1 and 4.2) in the technical submission. Rename or regroup it instead.")
    if not all(isinstance(reason, str) and reason.strip() for reason in omit.values()):
        raise ValueError("Every omitted section or subsection needs a written reason.")
    if audience == "technical" and "20.7" not in names:
        omit = {**omit, "20.7": "Financial only"}
    return label(plan.get("title"), "submission title"), groups, omit, names


def unique_anchor(title, counts):
    base = heading_anchor(title)
    n = counts.get(base, 0)
    counts[base] = n + 1
    return f"{base}-{n}" if n else base


def chunk_body(text, section, group_anchor, counts, omit, names, audience):
    anchors, original, lines = {"": group_anchor}, {}, []
    fenced = skip = False
    pricing = None
    for line in text.splitlines():
        if FENCE_RE.match(line):
            fenced = not fenced
        heading = None if fenced or not line.startswith("#") else next(headings(line), None)
        if heading:
            if pricing is not None:
                raise ValueError("Unexpected heading after technical 20.7.")
            level, title = heading
            anchor = unique_anchor(title, original)
            if level == 1:
                anchors[anchor] = group_anchor
                continue
            if level == 2 and section.isdigit():
                key = title.split()[0]
                skip = key in omit
                if key in names:
                    title = label(names[key], key)
                if section == "20" and audience == "technical" and key == "20.7":
                    pricing = []
            if not skip:
                anchors[anchor] = unique_anchor(title, counts)
                line = "#" * min(level + 1, 6) + " " + title
        elif pricing is not None and line.strip():
            pricing.append(line.strip())
        if not skip:
            lines.append(line)
    if pricing is not None and (len(pricing) != 1 or not re.fullmatch(r"Not applicable:\s*\S.+", pricing[0])):
        raise ValueError("Technical 20.7 requires only one Not applicable line with a reason.")
    return anchors, "\n".join(lines).strip()


def rewrite_links(text, path, root, targets, audience, skipped=None):
    def replace(match):
        raw, title = match.groups()
        url = raw.strip("<>")
        if re.match(r"^(https?://|mailto:|tel:)", url, re.I):
            return match.group(0)
        local, _, fragment = url.partition("#")
        local = unquote(local).replace("\\", "/")
        if ":" in local or Path(local).is_absolute():
            raise ValueError(f"Unsupported link in {path.name}: {url}")
        dest = (path.parent / local).resolve() if local else path
        if skipped and dest in skipped:
            return "] (pending)"
        if dest in targets:
            anchor = targets[dest].get(unquote(fragment).lower())
            if not anchor:
                raise ValueError(f"Missing or omitted anchor in {path.name}: {url}")
            return f"](#{anchor}{title})"
        folder = root / audience / "attachments"
        if (folder not in dest.parents or not dest.is_file() or dest.stat().st_nlink != 1
                or HANDOFF_RE.search(dest.name)):
            raise ValueError(f"Link in {path.name} must target a retained chunk or packaged {audience} attachment: {url}")
        target = dest.relative_to(root).as_posix() + ("#" + fragment if fragment else "")
        if " " in target or raw.startswith("<"):
            target = f"<{target}>"
        return f"]({target}{title})"

    lines, fenced = [], False
    for line in text.splitlines():
        if FENCE_RE.match(line):
            fenced = not fenced
        if not fenced and re.search(r"^\s*\[[^\]]+\]:\s|<(?:a|img)\s+[^>]*(?:href|src)\s*=", line, re.I):
            raise ValueError(f"Use inline Markdown links in {path.name} so the merge can check destinations.")
        lines.append(line if fenced else LINK_RE.sub(replace, line))
    return "\n".join(lines)


def render(root, manifest, audience, submission=False, preview=False):
    root = Path(root).resolve()
    if not isinstance(manifest, dict) or audience not in TITLES:
        raise ValueError("Expected a proposal manifest and technical or financial audience.")
    if preview and submission:
        raise ValueError("Preview applies to the canonical order only. Drop --submission.")
    selected, skipped = selected_chunks(root, manifest, audience, preview)
    title, groups, omit, names = layout(manifest, audience, selected, submission)
    targets, counts, chunks = {}, {}, []
    unique_anchor(title, counts)
    for keys, heading in groups:
        heading = heading or next(headings(selected[keys[0]][1]))[1]
        group_anchor = unique_anchor(heading, counts)
        chunks.append((None, "## " + heading))
        for section in keys:
            path, text = selected[section]
            targets[path], body = chunk_body(text, section, group_anchor, counts, omit, names, audience)
            if body:
                chunks.append((path, body))
    parts = ["# " + title]
    if preview:
        pending = ", ".join(skipped.values()) or "none"
        parts.append(f"> Internal preview of drafted sections only. Not for submission. Pending sections: {pending}.")
    for path, body in chunks:
        parts.append(rewrite_links(body, path, root, targets, audience, skipped) if path else body)
    return "\n\n".join(parts) + "\n"


def write_drafts(root, manifest, audiences, submission, preview=False):
    drafts = {}
    for audience in audiences:
        text = render(root, manifest, audience, submission, preview)
        drafts[output_path(root, manifest, audience, submission, preview)] = text
    for path, text in drafts.items():
        path.write_text(text, encoding="utf-8", newline="\n")
    return list(drafts)


def merge(root: Path, manifest: dict, audience: str, submission=False, preview=False) -> Path:
    return write_drafts(root, manifest, [audience], submission, preview)[0]


def main() -> int:
    parser = argparse.ArgumentParser(description="Combine manifest-listed chunks into one Markdown draft per audience.")
    parser.add_argument("proposal_dir")
    parser.add_argument("--audience", choices=["technical", "financial", "both"], required=True)
    parser.add_argument("--submission", action="store_true", help="Apply the explicit submission_order mapping.")
    parser.add_argument("--preview", action="store_true", help="Write an internal *-PREVIEW.md of drafted sections, skipping Pending ones.")
    args = parser.parse_args()
    root = Path(args.proposal_dir).resolve()
    audiences = ["technical", "financial"] if args.audience == "both" else [args.audience]
    try:
        path = root / "internal" / "manifest.json"
        if not path.is_file():
            raise ValueError("Expected internal/manifest.json. Migrate any legacy manifest before merging.")
        manifest = json.loads(path.read_text(encoding="utf-8-sig"))
        for output in write_drafts(root, manifest, audiences, args.submission, args.preview):
            print(output)
    except (ValueError, OSError) as error:
        print(f"merge_proposal.py: error: {error}", file=sys.stderr)
        return 2
    return 0


if __name__ == "__main__":
    sys.exit(main())
