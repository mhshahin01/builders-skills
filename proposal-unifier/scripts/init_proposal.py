import argparse
import hashlib
import json
import os
import re
import sys
from datetime import datetime, timezone
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))

from mark_not_applicable import TECHNICAL_PRICING_REASON, mark
from merge_proposal import output_path
from proposal_master import SECTIONS, cell, console, master_name, project_pointer, render_master
from proposal_template import (TEMPLATE_PATH, asset_text, parse_template, provider_name, render_chunk, slugify,
                               with_provider)
from todo import FILE as TODO, blank_todo

VERSION = "0.8"
AUDIENCE_KEYS = ("technical", "financial")
INPUTS = ("from-rfp", "from-sow")
HANDOFF_TEMPLATE = TEMPLATE_PATH.parent / "internal" / "brd-handoff.md"
CLARIFICATIONS_TEMPLATE = TEMPLATE_PATH.parent / "open-items.md"
TODO_TEMPLATE = TEMPLATE_PATH.parent / TODO
RECORDS = Path(__file__).resolve().parents[1] / "references" / "records.md"
REGISTERS = (("requirement-register.md", "Requirement register", "Requirement register"),
             ("open-items.md", "Open items", "Internal open items"),
             ("decision-log.md", "Decision log", "Decision log"),
             ("evidence-register.md", "Deliverables and evidence", "Evidence register"),
             ("review-checklist.md", "Review checklist", "Review checklist"))

INTRO = {"open-items.md": "Internal questions, decisions and findings for the bid team. Never sent to the buyer. "
                          "Questions for the buyer go in ../open-items.md."}


def record_table(heading: str) -> str:
    text = asset_text(RECORDS)
    parts = re.split(rf"^## {re.escape(heading)}[ \t]*$", text, flags=re.M)
    table = re.search(r"^\|.*\|\n\|(?: --- \|)+$", parts[1].split("\n## ")[0], re.M) if len(parts) > 1 else None
    if not table:
        raise ValueError(f"No table under '## {heading}' in {RECORDS}. Restore references/records.md from the skill package.")
    return table[0]


def audiences_for(kind):
    return ["technical", "financial"] if kind == "both" else [kind]


def source_files(raw: str) -> list:
    path = Path(raw).expanduser().resolve()
    if path.is_dir():
        files = sorted(p for p in path.rglob("*")
                       if p.is_file() and not any(part.startswith(".") for part in p.relative_to(path).parts))
        if not files:
            raise ValueError(f"Source folder is empty: {raw}. Put the source files in it, or pass another --source.")
    elif not path.is_file():
        raise ValueError(f"Source not found: {raw}. Check the path, or pass another --source.")
    else:
        files = [path]
    empty = [p.relative_to(path).as_posix() if path.is_dir() else raw for p in files if not p.stat().st_size]
    if empty:
        raise ValueError(f"Source file is empty: {', '.join(empty)}. Register only complete source files.")
    return files


def source_entry(root: Path, index: int, path: Path) -> dict:
    try:
        stored = Path(os.path.relpath(path, root)).as_posix()
    except ValueError:
        stored = path.as_posix()
    return {"id": f"SRC-{index:03d}", "path": stored, "sha256": hashlib.sha256(path.read_bytes()).hexdigest()}


def plan(root: Path, args) -> dict:
    sections = parse_template()
    project = args.project.strip()
    manifest = {
        "skill_version": VERSION,
        "project": project,
        "client": args.client.strip(),
        "service_provider": provider_name(args.service_provider),
        "slug": args.slug or slugify(project),
        "input": args.input,
        "tender_ref": args.tender_ref or "",
        "baseline": args.baseline,
        "language": args.language,
        "mode": args.mode,
        "generation": args.generation,
        "proposal_type": args.type,
        "proposal_master_required": True,
        "brd_handoff": args.brd_handoff,
        "status": "Draft",
        "updated_utc": datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ"),
        "technical": [],
        "financial": [],
        "submission_order": {},
        "sources": [source_entry(root, i, p) for i, p in enumerate((f for s in args.source for f in source_files(s)), 1)],
        "attachments": [],
        "price_reviews": [],
    }
    if manifest["sources"]:
        manifest["source_register_required"] = True
    if not project or not manifest["client"]:
        raise ValueError("Project and client must not be empty. Pass --project and --client with the names to use.")
    if not re.fullmatch(r"[\w-]+", manifest["slug"]):
        source = f"--slug {args.slug!r}" if args.slug else f"The project name {project!r} gives the slug {manifest['slug']!r}, which"
        raise ValueError(f"{source} must hold only letters, digits, underscores or hyphens. "
                         + ("Choose another slug." if args.slug else "Pass --slug with such a value."))
    if args.input == "from-sow" and not manifest["sources"]:
        raise ValueError("--input from-sow needs at least one --source: the statement of work, the BRD file or the BRD folder.")
    for audience in audiences_for(args.type):
        rows = [s for s in sections if int(s.number) in SECTIONS[audience]]
        manifest[audience] = [
            {"order": i, "section": s.number, "file": f"{audience}/chunks/{s.filename}", "status": "Pending", "include": True}
            for i, s in enumerate(rows, 1)
        ]
        output_path(root, manifest, audience)
    return manifest


def create(root: Path, manifest: dict) -> list:
    manifest_path = root / "internal" / "manifest.json"
    register = root / "internal" / "source-register.md"
    master = root / master_name(manifest)
    readme = root / "README.md"
    targets = [manifest_path, master, readme, root / "open-items.md", root / TODO]
    if manifest["sources"]:
        targets.append(register)
    for audience in AUDIENCE_KEYS:
        targets += [root / e["file"] for e in manifest[audience]]
    if manifest["brd_handoff"]:
        targets.append(root / "internal" / "brd-handoff.md")
    existing = [t for t in targets if t.exists()]
    if existing:
        raise ValueError("Refusing to overwrite existing files: " + ", ".join(p.relative_to(root).as_posix() for p in existing)
                         + ". Pass an empty proposal folder, or move those files away first.")
    registers = [(root / "internal" / name, "\n\n".join(filter(None, (f"# {title}", INTRO.get(name), record_table(heading)))) + "\n")
                 for name, heading, title in REGISTERS if not (root / "internal" / name).exists()]
    sections = parse_template()
    provider = manifest["service_provider"]
    handoff = with_provider(asset_text(HANDOFF_TEMPLATE), provider) if manifest["brd_handoff"] else ""
    questions = with_provider(asset_text(CLARIFICATIONS_TEMPLATE), provider)
    todo = with_provider(blank_todo(asset_text(TODO_TEMPLATE), manifest, cell), provider)
    index = render_master(sections, manifest)
    by_number = {s.number: s for s in sections}
    (root / "internal").mkdir(parents=True, exist_ok=True)
    for path, text in registers:
        with path.open("x", encoding="utf-8", newline="\n") as stream:
            stream.write(text)
        targets.append(path)
    if manifest["sources"]:
        with register.open("x", encoding="utf-8", newline="\n") as stream:
            stream.write(
                "# Source register\n\n"
                "Paths are relative to the proposal folder where possible. Replace each Pending cell after review.\n\n"
                "| Source ID | File or archive member | Issuer/role | Stated version/date | Language | "
                "Authority status | Read status and locators | Use or exclusion reason | SHA-256 |\n"
                "| --- | --- | --- | --- | --- | --- | --- | --- | --- |\n"
            )
            for src in manifest["sources"]:
                cells = [src["id"], src["path"].replace("|", r"\|"), *(["Pending"] * 6), src["sha256"]]
                stream.write("| " + " | ".join(cells) + " |\n")
    for audience in AUDIENCE_KEYS:
        if not manifest[audience]:
            continue
        (root / audience / "chunks").mkdir(parents=True, exist_ok=True)
        (root / audience / "attachments").mkdir(parents=True, exist_ok=True)
        for entry in manifest[audience]:
            section = by_number[entry["section"]]
            text = with_provider(render_chunk(section, working_copy=True), manifest["service_provider"])
            if audience == "technical" and section.number == "20":
                text = mark(text, section, ["20.7"], TECHNICAL_PRICING_REASON, False)
            with (root / entry["file"]).open("x", encoding="utf-8", newline="\n") as stream:
                stream.write(text)
    if manifest["brd_handoff"]:
        (root / "internal" / "brd-handoff.md").write_text(handoff, encoding="utf-8", newline="\n")
    (root / "open-items.md").write_text(questions, encoding="utf-8", newline="\n")
    (root / TODO).write_text(todo, encoding="utf-8", newline="\n")
    for path, text in ((master, index), (readme, project_pointer(manifest))):
        with path.open("x", encoding="utf-8", newline="\n") as stream:
            stream.write(text)
    manifest_path.write_text(json.dumps(manifest, indent=2, ensure_ascii=False) + "\n", encoding="utf-8", newline="\n")
    return targets



def main() -> int:
    console()
    parser = argparse.ArgumentParser(description="Create a proposal folder with a linked master, Pending chunks and internal/manifest.json.")
    parser.add_argument("proposal_dir", help="Usually <RFP>/proposal")
    parser.add_argument("--type", choices=["technical", "financial", "both"], required=True)
    parser.add_argument("--project", required=True)
    parser.add_argument("--client", required=True)
    parser.add_argument("--service-provider", default="",
                        help="Name of the company that makes the offer. Without it the files keep the placeholder {service-provider}.")
    parser.add_argument("--slug", help="Default: derived from the project name")
    parser.add_argument("--input", choices=INPUTS, default="from-rfp",
                        help="from-rfp: a tender package. from-sow: a statement of work or a BRD, chunked or combined, with an SDD when there is one.")
    parser.add_argument("--tender-ref", help="Tender, statement of work or BRD reference")
    parser.add_argument("--baseline", default="v0.1")
    parser.add_argument("--language", default="English")
    parser.add_argument("--mode", choices=["chunks", "combined"], default="chunks")
    parser.add_argument("--generation", choices=["parts", "whole"], default="parts")
    parser.add_argument("--source", action="append", default=[], help="Source file, or a folder such as BRD chunks, to hash and register. Repeat for each source.")
    parser.add_argument("--brd-handoff", action="store_true", help="Also copy the blank internal BRD handoff.")
    parser.add_argument("--dry-run", action="store_true", help="Print the manifest without writing files.")
    args = parser.parse_args()
    root = Path(args.proposal_dir).resolve()
    try:
        manifest = plan(root, args)
        if args.dry_run:
            print(json.dumps(manifest, indent=2, ensure_ascii=False))
            return 0
        written = create(root, manifest)
    except (ValueError, OSError) as error:
        print(f"init_proposal.py: error: {error}", file=sys.stderr)
        return 2
    print(f"Created {len(written)} file(s) under {root}")
    print(f"Start with {master_name(manifest)}.")
    if not manifest["service_provider"]:
        print("No service provider name given. The files keep {service-provider}; fill it with set_service_provider.py.")
    if manifest["sources"]:
        print("Complete the Pending fields in internal/source-register.md before release.")
    else:
        print("No sources recorded. Add them to internal/manifest.json before release validation.")
    print(f'Next: python scripts/validate_proposal.py "{root}"')
    return 0


if __name__ == "__main__":
    sys.exit(main())
