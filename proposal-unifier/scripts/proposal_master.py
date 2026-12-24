import argparse
import html
import re
import sys
from pathlib import Path
from urllib.parse import quote, unquote


SECTIONS = {"technical": set(range(1, 19)) | {20, 21}, "financial": {1, 2, 19, 20, 21}}
SECTION_HEADER = "| Order | Section file | Submission heading | Status | Include in merge | Exclusion reason |"
STATUSES = ("Pending", "Draft", "Reviewed", "Needs decision", "Not applicable")


def cell(value):
    text = html.escape(" ".join(str(value).split()))
    return text.replace("|", "&#124;").replace("[", "&#91;").replace("]", "&#93;").replace("\u2014", "-")


def master_name(manifest):
    return f"{manifest['slug']}-proposal-master.md"


def name_patterns(manifest):
    found = {}
    for field, placeholder in (("service_provider", "{service-provider}"), ("client", "{client}")):
        full = " ".join(str(manifest.get(field) or "").split())
        if not full or full.startswith("{"):
            continue
        short = [part.strip() for group in re.findall(r"\(([^)]*)\)", full) for part in re.split(r"[/,;]", group)]
        for name in (full, " ".join(re.sub(r"\([^)]*\)", " ", full).split()), *(s for s in short if len(s) > 2)):
            if name:
                found.setdefault(name, placeholder)
    patterns = []
    for name, placeholder in sorted(found.items(), key=lambda n: -len(n[0])):
        prefix = "[\u0648\u0641\u0628\u0643\u0644]{0,2}" if re.match("[\u0600-\u06ff]", name) else ""
        body = r"\s+".join(re.escape(word) for word in name.split())
        patterns.append((re.compile(rf"(?<!\w)({prefix}){body}(?!\w)", 0 if len(name) < 4 else re.I), placeholder))
    return patterns


def anonymous(value, manifest):
    text = str(value)
    for pattern, placeholder in name_patterns(manifest):
        text = pattern.sub(lambda m, p=placeholder: m[1] + p, text)
    return text


def named_line(text, manifest, sections):
    entries = {a: [{"order": 1, "section": s.number, "file": s.filename, "status": status}
                   for s in sections if int(s.number) in numbers for status in STATUSES] for a, numbers in SECTIONS.items()}
    fixed = html.unescape(render_master(sections, {
        "project": "-", "tender_ref": "-", "proposal_type": "both", "baseline": "-", "language": "English", "mode": "chunks combined",
        "generation": "parts whole", "status": " ".join(STATUSES), "updated_utc": "-", "sources": ["-"], "brd_handoff": True, **entries}))
    patterns = [p for p, _ in name_patterns(manifest) if not p.search(fixed)]
    return next((line.strip() for line in text.splitlines() if any(p.search(line) for p in patterns)), None)


def section_rows(lines):
    active = False
    for index, line in enumerate(lines):
        if line.strip() == SECTION_HEADER:
            active = True
        elif not line.startswith("|"):
            active = False
        elif active:
            cells = re.split(r"(?<!\\)\|", line)
            if len(cells) != 8 or not cells[1].strip().isdigit():
                continue
            link = re.fullmatch(r"\[[^\]]+\]\(([^)]+)\)", cells[2].strip())
            if link:
                target = unquote(link[1].strip("<>").partition("#")[0]).removeprefix("./")
                yield index, target, cells


def inclusion(entry, manifest=None):
    if entry.get("include", True) is not False:
        return "Yes", "-"
    return "No", cell(anonymous(entry.get("exclusion_reason") or "", manifest or {})) or "-"


def update_master_status(root, manifest, entry, previous_status=None):
    if not manifest.get("proposal_master_required") or not re.fullmatch(r"[\w-]+", manifest.get("slug", "")):
        return False
    master = root / master_name(manifest)
    if not master.is_file() or master.is_symlink() or master.stat().st_nlink != 1:
        return False
    text = master.read_bytes().decode("utf-8")
    lines = text.splitlines(keepends=True)
    matches = [(i, cells) for i, target, cells in section_rows(lines) if target == entry["file"].replace("\\", "/")]
    if len(matches) != 1 or not text.lstrip("\ufeff").startswith("# Proposal master index | "):
        return False
    index, cells = matches[0]
    current = cells[4].strip()
    changed = False
    if current != entry["status"] and current in ((previous_status,) if previous_status else STATUSES):
        cells[4] = cells[4].replace(current, entry["status"])
        changed = True
    include, reason = inclusion(entry, manifest)
    for position, value in ((5, include), (6, reason)):
        if cells[position].strip() != value:
            cells[position] = f" {value} "
            changed = True
    if not changed:
        return False
    lines[index] = "|".join(cells)
    updated = "".join(lines)
    if manifest.get("updated_utc"):
        updated = re.sub(r"(?m)^\| Updated \(UTC\) \| \d{4}-\d\d-\d\dT\d\d:\d\d:\d\dZ \|(?=\r?$)",
                         f"| Updated (UTC) | {manifest['updated_utc']} |", updated, count=1)
    master.write_bytes(updated.encode("utf-8"))
    return True


def project_pointer(manifest):
    return (
        f"# {cell(manifest['project'])}\n\n"
        f"Start with the [proposal master]({master_name(manifest)}) for the section files and review progress. "
        f"The drafting language is {cell(manifest['language'])}. Confirm the submission language "
        f"{'with the bid owner' if manifest.get('input') == 'from-sow' else 'in the tender'}.\n\n"
        "See the [presales to-do](22-todo.md) for the next actions.\n\n"
        "Keep this README, the to-do, the master and all internal records out of client files.\n"
    )


def reading_order(technical, financial):
    lines = [
        "## Reading order by task", "",
        "| Task | Start here | Then check |",
        "| --- | --- | --- |",
        "| Confirm the requested files | 1. Cover and version | 2. Letter, 20. Required forms and 21. Declarations |",
    ]
    if technical:
        lines += [
            "| Explain the need | 4.2 Problem and impact | 4.3 Objectives, 6.2 Capabilities and 3.1 Summary |",
            "| Check a commitment | 18.1 Buyer clause | 5.3 Deliverable, 6.2 Solution, 13.2 Test and 18.3 Evidence |",
            "| Agree the boundaries | 5.2 In scope and out of scope | 10.4 Responsibilities, 11.1 T0, 14.1 Support and 16.2 Dependencies |",
            "| Plan delivery | 10. Delivery plan | 11. Dates, 12. Team, 14. Support, 15. Handover and 16. Risks |",
            "| Check results after launch | 4.3 Objectives | 13.5 Review dates, decisions and records |",
        ]
    if financial:
        basis = "5.5 Quantities and 11.2 Schedule" if technical else "Approved scope, quantities and schedule"
        lines.append(f"| Check the price | {basis} | 19.3 Rates, 19.4 Totals, 19.5 Payments and 20.7 Priced forms |")
    return lines


def connections(technical, financial):
    lines = [
        "## How the sections connect", "",
        "Follow the arrows to find what to recheck after a change. The buyer sets the final submission order.",
        "", "```mermaid", "flowchart TD",
    ]
    if technical:
        lines += [
            '  Need["04 Problem and goals"] --> Scope["05 Scope and deliverables"]',
            '  Scope --> Design["06 Solution"]',
            '  Design --> Data["07 Data, 08 Reports and 09 Security"]',
            '  Scope --> Plan["10 Delivery, 11 Timeline and 12 Team"]',
            '  Plan --> Service["14 Support and 15 Training"]',
            '  Design --> Tests["13 Tests and outcomes"]',
            '  Data --> Tests',
            '  Service --> Tests',
            '  Tests --> Matrix["18 Compliance"]',
            '  Risks["16 Assumptions and risks"] --> Matrix',
            '  Experience["17 Experience"] --> Evidence["20 Supporting documents"]',
            '  Matrix --> Evidence',
            '  Matrix --> Summary["03 Executive summary"]',
            '  Summary --> Forms["01 Cover, 02 Letter and 21 Declarations"]',
        ]
    if financial:
        base = "Scope" if technical else 'Basis["Approved scope and quantities"]'
        lines.append(f'  {base} --> Cost["19 Financial proposal"]')
        if not technical:
            lines += ['  Cost --> Evidence["20 Supporting documents"]',
                      '  Forms["01 Cover, 02 Letter and 21 Declarations"] --> Evidence']
        else:
            lines += ['  Plan --> Cost', '  Cost --> Evidence']
    if technical:
        lines.append('  Evidence --> Forms')
    return lines + ["```"]


def progress(technical, financial):
    lines = [
        "## Review progress", "",
        "Update this table at each review. Record the evidence and date before marking a part complete.", "",
        "| Part | Work to review | Status | Files written | Evidence and date | Waiting on | Next step |",
        "| --- | --- | --- | --- | --- | --- | --- |",
    ]
    steps = ["1. Scope and evidence", "2. Technical and delivery response", "3. Commercial response and consistency"]
    work = ["1, 2, 4, 5 and 16. Start 18 now.", "6 to 15 and 17", "18, 20 and 21. Write 3 last."]
    if financial and technical:
        work[2] += " Check 1, 2, 19, 20 and 21 in the financial file if requested."
    if not financial:
        steps[2] = "3. Final review"
    if not technical:
        steps[1] = "2. Pricing inputs"
        work = ["Confirm forms, scope, quantities and dates.", "Check the approved basis for pricing.", "1, 2, 19, 20 and 21"]
    for part, task in zip(steps, work):
        lines.append(f"| {part} | {task} | Pending | - | - | - | - |")
    return lines


def render_master(sections, manifest=None, handoff="../internal/brd-handoff.md"):
    technical = manifest is None or bool(manifest["technical"])
    financial = manifest is None or bool(manifest["financial"])
    title = "Proposal master index"
    if manifest is None:
        lines = [
            f"# {title}", "",
            "**Template v0.6 · Internal working file**", "",
            "Start here. Select a section to open its template. Use a separate working copy for each proposal. "
            "Keep this index and the BRD handoff out of client files.", "",
            "Follow the [presales to-do](../22-todo.md) for the next actions. "
            "Ask the buyer through [open items](../open-items.md). Keep internal questions in internal/open-items.md.", "",
            "Name no company in this index. Keep `{service-provider}` and `{client}`.", "",
            "## Section index", "",
            "| No. | Section | Use in | Subsections |",
            "| --- | --- | --- | --- |",
        ]
        for s in sections:
            num = int(s.number)
            audience = "Both" if all(num in group for group in SECTIONS.values()) else (
                "Technical" if num in SECTIONS["technical"] else "Financial")
            span = f"{s.subsections[0].number} to {s.subsections[-1].number}"
            lines.append(f"| {num:02d} | [{s.title}]({s.filename}) | {audience} | {span} |")
        lines += ["", "Keep prices and the contents of 20.7 in the financial proposal. Use 21.2 only if the buyer requests it.",
                  "", "See the [writing guide](README.md) for the full instructions."]
    else:
        title_by_number = {s.number: s.title for s in sections}
        lines = [
            f"# {title} | {cell(anonymous(manifest['project'], manifest))}", "",
            "**Internal working file.** Open a section below. A link means the file exists. "
            "Pending sections still need a response. Keep this index out of client files. "
            "It names no company: the names are in the manifest.", "",
            "| Project details | Current value |", "| --- | --- |",
            "| Client | {client} |",
            "| Service provider | {service-provider} |",
            f"| Input | {manifest.get('input', 'from-rfp')} |",
            f"| {'SoW or BRD' if manifest.get('input') == 'from-sow' else 'Tender'} reference | {cell(anonymous(manifest['tender_ref'], manifest)) or '-'} |",
            f"| Proposal and version | {manifest['proposal_type']} · {cell(manifest['baseline'])} |",
            f"| Language | {cell(manifest['language'])} |",
            f"| Mode and generation | {manifest['mode']} · {manifest['generation']} |",
            f"| Status | {manifest['status']} |",
            f"| Updated (UTC) | {manifest['updated_utc']} |",
            "| Next action | Confirm sources, scope and required forms. |", "",
            "Use the [manifest](internal/manifest.json) for file order and inclusion. "
            "Update this index when scope, file names or status change.",
        ]
        if manifest["sources"]:
            lines += ["", "Check the [source register](internal/source-register.md) before drafting."]
        lines += ["", "Follow the [presales to-do](22-todo.md) for the next actions.",
                  "", "Ask the buyer through [open items](open-items.md). Keep internal questions in internal/open-items.md."]
        for audience in SECTIONS:
            if not manifest[audience]:
                continue
            lines += ["", f"## {audience.title()} proposal", "",
                      SECTION_HEADER,
                      "| --- | --- | --- | --- | --- | --- |"]
            for entry in manifest[audience]:
                num = entry["section"]
                label = f"{num}. {title_by_number[num]}"
                include, reason = inclusion(entry, manifest)
                lines.append(f"| {entry['order']} | [{label}]({quote(entry['file'])}) | Same as section | "
                             f"{entry['status']} | {include} | {reason} |")
        handoff = "internal/brd-handoff.md" if manifest["brd_handoff"] else None
    lines += [""] + reading_order(technical, financial)
    lines += [""] + connections(technical, financial)
    lines += [""] + progress(technical, financial)
    if manifest is None:
        lines += ["", "## Working copy", "",
                  "| Project details | Current value |", "| --- | --- |",
                  "| Project | - |", "| Client | - |", "| Tender reference | - |",
                  "| Proposal type and version | - |", "| Language | - |",
                  "| Status | Pending |", "| Updated (UTC) | - |", "| Next action | - |"]
    lines += ["", "## Changes and decisions", "",
              "Link each source or decision and list the sections that need another review.", "",
              "| Date (UTC) | Source or decision | What changed | Sections to recheck | Owner |",
              "| --- | --- | --- | --- | --- |", "| - | - | - | - | - |"]
    if handoff:
        lines += ["", "## Optional BRD handoff", "",
                  f"Use the [BRD handoff]({handoff}) only when a Business Requirements Document is needed. "
                  "Give the BRD author the scope, sources, tests and open decisions. "
                  "Keep it unpriced and separate from every combined proposal and client submission."]
    return "\n".join(lines) + "\n"


def sync(root: Path) -> list:
    from merge_proposal import read_manifest
    path = root / "internal" / "manifest.json"
    if not path.is_file():
        raise ValueError(f"Missing {path}. Create the proposal with init_proposal.py first.")
    manifest = read_manifest(path)
    if not manifest.get("proposal_master_required"):
        raise ValueError("The manifest has no standard proposal master. Update a custom index by hand.")
    if not (root / master_name(manifest)).is_file():
        raise ValueError(f"Missing {master_name(manifest)}. Restore it from a copy of the proposal folder, then run sync again.")
    return [f"{entry['file']}: {entry['status']}, Include in merge {inclusion(entry)[0]}" for audience in ("technical", "financial")
            for entry in manifest.get(audience) or [] if update_master_status(root, manifest, entry)]


def console():
    for stream in (sys.stdout, sys.stderr):
        if hasattr(stream, "reconfigure"):
            if stream.isatty():
                stream.reconfigure(errors="replace")
            else:
                stream.reconfigure(encoding="utf-8", errors="replace")


def main() -> int:
    console()
    parser = argparse.ArgumentParser(description="Bring the section status, Include in merge and Exclusion reason columns of the standard proposal master in line with the manifest.")
    parser.add_argument("command", choices=["sync"])
    parser.add_argument("proposal_dir")
    args = parser.parse_args()
    try:
        changed = sync(Path(args.proposal_dir).resolve())
    except (ValueError, OSError) as error:
        print(f"proposal_master.py: error: {error}", file=sys.stderr)
        return 2
    for line in changed:
        print(f"Updated {line}")
    print(f"{len(changed)} master row(s) updated.")
    return 0


if __name__ == "__main__":
    sys.exit(main())
