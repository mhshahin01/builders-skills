import argparse
import json
import re
import sys
from pathlib import Path
from urllib.parse import unquote

sys.path.insert(0, str(Path(__file__).resolve().parent))

from proposal_master import SECTIONS, console
from proposal_template import FENCE_RE, heading_anchor, headings, strip_comments

LINK_RE = re.compile(r"\]\((<[^>]+>|[^)\s]+)((?:\s+\"[^\"]*\")?)\)")
MARKER_LINK_RE = re.compile(r"(\[NEEDS CLARIFICATION:?\s*Q-\d{3,}:?\s*(?:[^\[\]]|\[[^\[\]]*\])*\])"
                            r"\(<?([^<>)\s]*?)>?(?:\s+\"[^\"]*\")?\)", re.I)
LINK_TEXT_RE = re.compile(r"\[((?:[^\[\]]|\[[^\[\]]*\])*)\]$")
HANDOFF_RE = re.compile(r"brd-handoff\.md|proposal\s+to\s+BRD\s+handoff|proposal-master\.md|proposal\s+master\s+index", re.I)
TITLES = {"technical": "Technical Proposal", "financial": "Financial Proposal"}
PROBLEM_HOMES = ("3", "4", "3.1", "4.2")


def read_manifest(path: Path) -> dict:
    try:
        value = json.loads(path.read_text(encoding="utf-8-sig"))
    except json.JSONDecodeError as exc:
        raise ValueError(f"{path} is not valid JSON ({exc.msg} at line {exc.lineno}, column {exc.colno}). "
                         "Fix the file or restore it from a copy.") from None
    if not isinstance(value, dict):
        raise ValueError(f"{path} must hold one JSON object. Restore it from a copy of the proposal folder.")
    return value


def chunk_path(root: Path, audience: str, entry: dict) -> Path:
    if not isinstance(entry, dict):
        raise ValueError("Legacy chunk entry in internal/manifest.json. Migrate it to named entries per references/manifest.md, "
                         "then merge again.")
    section = entry.get("section")
    match = re.fullmatch(r"([1-9]\d?)[A-Z]?", section) if isinstance(section, str) else None
    if not match or int(match[1]) not in SECTIONS.get(audience, set()):
        raise ValueError(f"Invalid {audience} section {section!r} in internal/manifest.json. "
                         f"Use a section number of the {audience} template, such as {min(SECTIONS.get(audience, {1}))}.")
    raw = entry.get("file")
    root = Path(root).resolve()
    folder = root / audience / "chunks"
    if isinstance(raw, str) and not re.search(r'[:%]', raw) and not HANDOFF_RE.search(raw):
        path = Path(raw.replace("\\", "/"))
        if path.parent == Path(audience, "chunks") and path.suffix == ".md":
            source = root / path
            if source.resolve() == source and source.parent == folder and not source.is_symlink():
                return source
    raise ValueError(f"Expected a Markdown file directly in {audience}/chunks/, got {raw!r}. "
                     f"Fix the file entry of section {section} in internal/manifest.json.")


def output_path(root: Path, manifest: dict, audience: str, submission=False, preview=False) -> Path:
    slug = manifest.get("slug")
    version = manifest.get("baseline")
    if audience not in TITLES:
        raise ValueError(f"Unknown audience {audience!r}. Use technical or financial.")
    if not isinstance(slug, str) or not re.fullmatch(r"[\w-]+", slug):
        raise ValueError(f"Invalid project slug {slug!r}. Use only letters, digits, underscores or hyphens.")
    if not isinstance(version, str) or not re.fullmatch(r"[vV]?\d+(?:\.\d+)*(?:-[\w-]+)?", version):
        raise ValueError("Invalid baseline. Use a version such as v0.1.")
    suffix = "PREVIEW" if preview else "SUBMISSION" if submission else "MERGED"
    path = Path(root).resolve() / f"{audience.upper()}-{slug}-v{version.lstrip('vV')}-{suffix}.md"
    if path.is_symlink() or (path.exists() and (not path.is_file() or path.stat().st_nlink != 1)):
        raise ValueError(f"Unsafe output path {path}. Remove the link or folder at that path, then merge again.")
    return path


def selected_chunks(root, manifest, audience, preview=False):
    entries = manifest.get(audience)
    if not isinstance(entries, list) or manifest.get("proposal_type", "both") not in ("both", audience):
        raise ValueError(f"No {audience} proposal requested in this manifest. Pass the --audience it plans, "
                         "or plan that proposal with init_proposal.py.")
    selected, skipped = {}, {}
    paths = set()
    for entry in entries:
        if not isinstance(entry, dict) or not isinstance(entry.get("include"), bool):
            raise ValueError(f"A {audience} entry in internal/manifest.json has no true or false include flag. "
                             "Set include to true, or to false with an exclusion_reason.")
        if not entry["include"]:
            continue
        path = chunk_path(root, audience, entry)
        section = entry["section"]
        if preview and entry.get("status") == "Pending":
            skipped[path] = section
            continue
        if section in selected or path in paths:
            raise ValueError(f"Duplicate {audience} section or file: {section}, {path.name}. "
                             "Keep one internal/manifest.json entry per section and file.")
        status = entry.get("status")
        if not path.is_file():
            raise ValueError(f"Missing {audience} chunk: {path.name}. Restore it from a copy, or set include to false "
                             "with an exclusion_reason in internal/manifest.json.")
        if status == "Pending":
            raise ValueError(f"Pending {audience} chunk: {path.name}. Draft it and set its status to Draft in internal/manifest.json, "
                             "set include to false with an exclusion_reason, or run with --preview to leave Pending sections out.")
        if status not in ("Draft", "Reviewed", "Needs decision", "Not applicable"):
            raise ValueError(f"Invalid status {status!r} for {audience} chunk {path.name}. "
                             "Use Pending, Draft, Reviewed, Needs decision or Not applicable in internal/manifest.json.")
        if path.stat().st_nlink != 1:
            raise ValueError(f"Expected a standalone file: {path.name} is a hard link. Replace it with a plain copy, then merge again.")
        text = strip_comments(path.read_text(encoding="utf-8-sig")).strip()
        if HANDOFF_RE.search(unquote(text)):
            raise ValueError(f"{path.name} names the proposal master or the BRD handoff. Remove that text or link; "
                             "keep both outside proposal chunks.")
        titles = [t for level, t in headings(text) if level == 1]
        if len(titles) != 1 or not text.startswith(f"# {section}. ") or not titles[0].startswith(f"{section}. "):
            raise ValueError(f"{path.name}: expected one '# {section}. Title' heading. Make it the first line and the only level-1 heading.")
        paths.add(path)
        selected[section] = (path, text)
    if not selected:
        raise ValueError(f"No drafted {audience} chunks to preview. Draft a section and set its status to Draft first." if preview
                         else f"No included {audience} chunks. Set include to true for at least one section in internal/manifest.json.")
    return selected, skipped


def label(value, field):
    if (not isinstance(value, str) or not value.strip() or HANDOFF_RE.search(unquote(value))
            or re.search(r"[\r\n]|<!--|^\s*#|\]\(|<(?:a|img)\s", value, re.I)):
        raise ValueError(f"Expected one plain line for {field}. Write it as one line without markers, links or headings.")
    return value.strip()


def layout(manifest, audience, selected, submission):
    if not submission:
        title = label(manifest.get("project"), "project") + " - " + TITLES[audience]
        return title, [([key], None) for key in selected], {}, {}
    mapping = manifest.get("submission_order")
    plan = mapping.get(audience) if isinstance(mapping, dict) else None
    if not isinstance(plan, dict) or not isinstance(plan.get("sections"), list) or not plan["sections"]:
        raise ValueError(f"internal/manifest.json has no submission_order.{audience} with an ordered sections list. "
                         "Add one, or merge without --submission.")
    omit, names = plan.get("omit", {}), plan.get("headings", {})
    if not isinstance(omit, dict) or not isinstance(names, dict):
        raise ValueError(f"In submission_order.{audience}, omit and headings must be objects keyed by section or subsection ID. "
                         "Write them as {\"5.4\": \"reason or heading\"}.")
    groups, used = [], set()
    for group in plan["sections"]:
        keys = group.get("section") if isinstance(group, dict) else None
        keys = [keys] if isinstance(keys, str) else keys
        if not isinstance(keys, list) or not keys:
            raise ValueError("Each submission group needs a section ID or list of IDs.")
        for key in keys:
            if not isinstance(key, str) or key not in selected or key in used or key in omit:
                raise ValueError(f"Unknown, duplicate or omitted section in submission order: {key!r}. "
                                 "List each included section once, and not in omit.")
            used.add(key)
        groups.append((keys, label(group.get("heading"), "submission heading")))
    missing = selected.keys() - used - omit.keys()
    if missing:
        raise ValueError(f"Sections missing from submission_order.{audience}: {', '.join(sorted(missing, key=lambda k: k.zfill(3)))}. "
                         "Add them to sections, or give a reason for each in omit.")
    subsections = {t.split()[0] for key in used if key.isdigit()
                   for level, t in headings(selected[key][1]) if level == 2}
    if omit.keys() - selected.keys() - subsections or names.keys() - subsections or names.keys() & omit.keys():
        raise ValueError("Unknown or conflicting omission or subsection heading override. Use subsection IDs of included "
                         "sections, and do not both omit and rename one.")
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
                raise ValueError("Unexpected heading after technical 20.7. Keep 20.7 as the last subsection of section 20.")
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
        raise ValueError("Technical 20.7 requires only one Not applicable line with a reason. "
                         "Leave only that line under its heading and keep prices in the financial proposal.")
    return anchors, "\n".join(lines).strip()


def register_marker(match):
    local = unquote(match[2].partition("#")[0]).replace("\\", "/")
    if ":" in local or Path(local).is_absolute() or Path(local).name.lower() != "open-items.md":
        return match[0]
    return match[1]


def rewrite_links(text, path, root, targets, audience, skipped=None):
    def replace(match, line):
        raw, title = match.groups()
        url = raw.strip("<>")
        found = LINK_TEXT_RE.search(line[:match.start() + 1])
        name = f"[{found[1]}]" if found else "link"
        if re.match(r"^(https?://|mailto:|tel:)", url, re.I):
            return match.group(0)
        local, _, fragment = url.partition("#")
        local = unquote(local).replace("\\", "/")
        if ":" in local or Path(local).is_absolute():
            raise ValueError(f"Unsupported link {name} in {path.name}: {url}. Link to a retained chunk heading "
                             "or a packaged attachment with a relative path, or remove the link.")
        dest = (path.parent / local).resolve() if local else path
        if skipped and dest in skipped:
            return "] (pending)"
        if dest in targets:
            anchor = targets[dest].get(unquote(fragment).lower())
            if not anchor:
                raise ValueError(f"Missing or omitted anchor for {name} in {path.name}: {url}. "
                                 "Link to a heading that the merge keeps, or remove the anchor.")
            return f"](#{anchor}{title})"
        folder = root / audience / "attachments"
        if (folder not in dest.parents or not dest.is_file() or dest.stat().st_nlink != 1
                or HANDOFF_RE.search(dest.name)):
            raise ValueError(f"Link {name} in {path.name} must target a retained chunk or packaged {audience} attachment: {url}. "
                             f"Move the file into {audience}/attachments/ as a plain copy, or remove the link.")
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
        if not fenced:
            line = MARKER_LINK_RE.sub(register_marker, line)
            line = LINK_RE.sub(lambda m, line=line: replace(m, line), line)
        lines.append(line)
    return "\n".join(lines)


def render(root, manifest, audience, submission=False, preview=False):
    root = Path(root).resolve()
    if not isinstance(manifest, dict) or audience not in TITLES:
        raise ValueError("Expected a proposal manifest and technical or financial audience. Pass --audience technical or financial.")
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
    console()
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
            raise ValueError(f"Missing internal/manifest.json in {root}. Create the proposal with init_proposal.py, "
                             "or migrate a legacy manifest per references/manifest.md.")
        manifest = read_manifest(path)
        for output in write_drafts(root, manifest, audiences, args.submission, args.preview):
            print(output)
    except (ValueError, OSError) as error:
        print(f"merge_proposal.py: error: {error}", file=sys.stderr)
        return 2
    return 0


if __name__ == "__main__":
    sys.exit(main())
