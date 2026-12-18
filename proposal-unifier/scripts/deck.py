import argparse
import functools
import hashlib
import html
import io
import json
import re
import sys
import zipfile
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))

from clarifications import FILE as REGISTER, MARKER_RE, PRICE_RE, empty, internal_register_ids, register_rows
from merge_proposal import output_path, render
from proposal_template import FENCE_RE
from traceability import REQ_RE, SRC_RE
from validate_proposal import MARKER_RE as DRAFT_RE

DEFAULT_TEMPLATE = Path(__file__).resolve().parents[1] / "assets" / "deck-template" / "proposal-deck-template.pptx"
STARTERS = Path(__file__).resolve().parents[1] / "assets" / "proposal-template-chunks"
PATTERNS = {"cover": 1, "key-figures": 2, "process": 3, "six-cards": 4, "table": 5, "card-grid": 6, "two-columns": 7}
PLAN = {
    "technical": [
        ("Cover", "cover", ["1.1", "1.2"]),
        ("Executive summary", "key-figures", ["3.1", "3.2", "3.3"]),
        ("The business problem", "six-cards", ["4.2"]),
        ("Objectives and success measures", "table", ["4.3"]),
        ("Scope", "two-columns", ["5.2"]),
        ("Deliverables", "table", ["5.3"]),
        ("Proposed solution", "card-grid", ["6.1", "6.2"]),
        ("Architecture and hosting", "card-grid", ["6.3", "6.5"]),
        ("Delivery approach", "process", ["10.2"]),
        ("Timeline and milestones", "table", ["11.1", "11.3"]),
        ("Team", "card-grid", ["12.1", "12.2"]),
        ("Acceptance", "table", ["13.2"]),
        ("Support and service levels", "table", ["14.1", "14.3"]),
        ("Dependencies and risks", "six-cards", ["16.2", "16.4"]),
        ("Why us", "six-cards", ["17.2", "17.3"]),
        ("Cutover and service transition", "process", ["10.8"]),
    ],
    "financial": [
        ("Cover", "cover", ["1.1", "1.2"]),
        ("Offer basis", "key-figures", ["19.1"]),
        ("Pricing method", "six-cards", ["19.2"]),
        ("Price summary", "table", ["19.4"]),
        ("Payment terms", "table", ["19.5"]),
        ("Validity and guarantees", "two-columns", ["19.7"]),
    ],
}
HEADING_RE = re.compile(r"^(#{2,6})\s+(\d+[A-Z]?(?:\.\d+)?)\.?\s+(.+?)\s*$")
PRIVATE_RE = re.compile(r"open-items(?:-round-\d+-BUYER)?\.md|internal/|decision-log|source-register|manifest\.json|"
                        r"brd-handoff|-PREVIEW\b", re.I)
PLACEHOLDER_RE = re.compile(r"\[(?!NEEDS CLARIFICATION)(?:[^\W\d_][^\[\]\n]{0,59}|0+%?)\]", re.I)
TEXT_RE = re.compile(r"<a:t(?:\s[^>]*)?>([^<]*)</a:t>")
EXTRA_RE = re.compile(r"docProps/(core|app|custom)\.xml|ppt/(slideMasters|slideLayouts|notesMasters|handoutMasters|charts|diagrams|comments|commentAuthors)[^/]*(/[^/]+)?\.xml")
ATTR_RE = re.compile(r"<p:cNvPr\b[^>]*>")
QID_RE = re.compile(r"\b((?:Q|CF)[-\u2010\u2011]\d{3,})\b", re.I)
WORDS = 40


def load_manifest(root: Path) -> dict:
    path = root / "internal" / "manifest.json"
    if not path.is_file():
        raise ValueError(f"Missing {path}. Create the proposal with init_proposal.py first.")
    return json.loads(path.read_text(encoding="utf-8"))


def digest(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def subsections(text: str) -> dict:
    found, current, fenced = {}, None, False
    for line in text.splitlines():
        if FENCE_RE.match(line):
            fenced = not fenced
        match = None if fenced else HEADING_RE.match(line)
        if match and "." in match[2] and len(match[1]) == 3:
            current = match[2]
            found[current] = {"title": match[3], "lines": []}
        elif match and len(match[1]) <= 2:
            current = None
        elif current:
            found[current]["lines"].append(line)
    return found


def shorten(text: str, limit: int = WORDS) -> str:
    words = re.sub(r"\s+", " ", text).strip().split(" ")
    return " ".join(words[:limit]) + (" ..." if len(words) > limit else "")


def cells_of(line: str) -> tuple:
    return tuple(c.strip().replace("**", "") for c in line.strip().strip("|").split("|"))


@functools.lru_cache(maxsize=1)
def starter_rows() -> frozenset:
    rows = set()
    for path in STARTERS.glob("*.md"):
        for line in path.read_text(encoding="utf-8").splitlines():
            if line.strip().startswith("|"):
                rows.add(cells_of(line))
    return frozenset(rows)


def summary(lines) -> list:
    points, tables, para, table = [], [], [], None
    starters = starter_rows()
    for line in lines + [""]:
        stripped = line.strip()
        if stripped.startswith("|"):
            if para:
                points.append(shorten(" ".join(para)))
                para = []
            cells = cells_of(stripped)
            if table is None:
                table = []
                tables.append(table)
            if all(re.fullmatch(r":?-{3,}:?", c) for c in cells if c):
                continue
            if not table or (any(cells) and cells not in starters):
                table.append(list(cells))
            continue
        table = None
        if stripped and not stripped.startswith("#") and not stripped.startswith("<!--") \
                and not re.fullmatch(r"\*\*[^*.!?]{1,40}\*\*:?", stripped):
            para.append(stripped.lstrip("-* ").replace("**", ""))
            continue
        if para:
            points.append(shorten(" ".join(para)))
            para = []
    for rows in tables:
        if len(rows) > 1:
            points.append("Table: " + " | ".join(shorten(c, 6) for c in rows[0][:4]))
            points += ["Row: " + " | ".join(shorten(c, 12) for c in row[:4]) for row in rows[1:7]]
            if len(rows) > 7:
                points.append(f"{len(rows) - 7} more row(s) in the proposal")
    return points[:12]


def outline(root: Path, audience: str, template: Path = None) -> Path:
    root = root.resolve()
    manifest = load_manifest(root)
    if audience not in PLAN or not manifest.get(audience):
        raise ValueError(f"The manifest plans no {audience} proposal.")
    merged = output_path(root, manifest, audience)
    if not merged.is_file():
        raise ValueError(f"Missing {merged.name}. Run merge_proposal.py --audience {audience} first.")
    if merged.read_text(encoding="utf-8") != render(root, manifest, audience):
        raise ValueError(f"{merged.name} is older than its chunks. Run merge_proposal.py --audience {audience} again.")
    sample = template is not None
    template = Path(template).resolve() if sample else DEFAULT_TEMPLATE
    if not template.is_file() or template.suffix.lower() not in (".pptx", ".potx"):
        raise ValueError(f"Deck template not found or not a .pptx or .potx file: {template}")
    status = {e["section"]: e.get("status", "Pending") for e in manifest[audience] if e.get("include", True)}
    parts = subsections(merged.read_text(encoding="utf-8"))
    title = "Technical" if audience == "technical" else "Financial"
    head = [
        f"# {title} deck outline | {manifest['project']}", "",
        "Internal working file. Keep it out of client files. Rebuild it after every merge.", "",
        f"- Proposal: `{merged.name}`, SHA-256 `{digest(merged)[:16]}`, baseline {manifest['baseline']}",
        f"- Template: {'sample supplied for this bid' if sample else 'default anonymized template'} `{template.name}`, "
        f"SHA-256 `{digest(template)[:16]}`",
        "- Pattern slides in the default template: " + ", ".join(f"{n} {p}" for p, n in PATTERNS.items()),
        "", "| No. | Slide | Pattern | Template slide | Proposal sections | Status |", "| --- | --- | --- | --- | --- | --- |",
    ]
    body, amounts = [], []
    for number, (name, pattern, keys) in enumerate(PLAN[audience], 1):
        undecided = sorted({k.split(".")[0] for k in keys if status.get(k.split(".")[0]) == "Needs decision"})
        content = {}
        for key in keys:
            part = parts.get(key)
            text = "\n".join(part["lines"]).strip() if part else ""
            points = summary(part["lines"]) if text and not re.match(r"Not applicable:", text) else []
            if points:
                content[key] = (part["title"], points)
        marked = [k for k in keys if k in parts and DRAFT_RE.search("\n".join(parts[k]["lines"]))]
        reasons = ([f"section {', '.join(undecided)} needs a decision"] if undecided else []) + \
                  ([f"unresolved marker in {', '.join(marked)}"] if marked else [])
        state = ("Check: " + "; ".join(reasons) if reasons and content
                 else "Ready" if content else "Skip: no drafted content in these sections")
        slot = "Map to the sample" if sample else str(PATTERNS[pattern])
        head.append(f"| {number} | {name} | {pattern} | {slot} | {', '.join(keys)} | {state} |")
        body += ["", f"## {number}. {name}", "", f"- Pattern: {pattern}. Status: {state}."]
        for key, (sub_title, points) in content.items():
            body.append(f"- {key} {sub_title}")
            body += [f"  - {p}" for p in points]
            if audience == "technical" and any(PRICE_RE.search(p) for p in points):
                amounts.append(f"{number}. {name} ({key})")
        body.append(f"- Speaker notes: cite {', '.join(keys)}.")
    if amounts:
        head += ["", "Amounts with a currency appear in: " + "; ".join(amounts) +
                 ". Keep prices out of the technical deck."]
    out = root / "internal" / f"{audience}-deck-outline.md"
    out.write_text("\n".join(head + body) + "\n", encoding="utf-8", newline="\n")
    return out


def rels(archive, part):
    folder, name = part.rsplit("/", 1)
    path = f"{folder}/_rels/{name}.rels"
    if path not in archive.namelist():
        return {}
    found = {}
    for rel in re.findall(r"<Relationship\b[^>]*>", archive.read(path).decode("utf-8")):
        rid, target = re.search(r'Id="([^"]+)"', rel), re.search(r'Target="([^"]+)"', rel)
        if rid and target and 'TargetMode="External"' not in rel:
            parts = folder.split("/") + target[1].split("/")
            stack = []
            for piece in parts:
                if piece == "..":
                    stack.pop()
                elif piece and piece != ".":
                    stack.append(piece)
            found[rid[1]] = (re.search(r'Type="[^"]*/([^"/]+)"', rel)[1], "/".join(stack))
    return found


def paragraphs(xml: str) -> list:
    texts = []
    for para in re.findall(r"<a:p>.*?</a:p>|<a:p .*?</a:p>", xml, re.S):
        text = html.unescape("".join(TEXT_RE.findall(para)))
        if text.strip():
            texts.append(text)
    return texts


def deck_text(deck: Path) -> list:
    found = []
    with zipfile.ZipFile(deck) as archive:
        order = re.findall(r"<p:sldId\b[^>]*r:id=\"([^\"]+)\"", archive.read("ppt/presentation.xml").decode("utf-8"))
        links = rels(archive, "ppt/presentation.xml")
        for number, rid in enumerate(order, 1):
            slide = links[rid][1]
            found += [(f"slide {number}", text) for text in paragraphs(archive.read(slide).decode("utf-8"))]
            for kind, target in rels(archive, slide).values():
                if kind == "notesSlide":
                    found += [(f"slide {number} notes", text) for text in paragraphs(archive.read(target).decode("utf-8"))]
    return found


def package_text(deck: Path) -> list:
    found = []
    with zipfile.ZipFile(deck) as archive:
        for name in archive.namelist():
            if EXTRA_RE.fullmatch(name):
                xml = archive.read(name).decode("utf-8", "ignore")
                text = html.unescape(re.sub(r"<[^>]+>", " ", xml))
                found.append((name, re.sub(r"\s+", " ", text).strip()))
            elif re.fullmatch(r"ppt/slides/slide\d+\.xml", name):
                attrs = re.findall(r'\b(?:name|descr|title)="([^"]*)"', " ".join(ATTR_RE.findall(archive.read(name).decode("utf-8"))))
                found.append((f"{name} object names and alt text", html.unescape(" ".join(attrs))))
            elif re.fullmatch(r"ppt/embeddings/[^/]+\.xlsx", name):
                try:
                    with zipfile.ZipFile(io.BytesIO(archive.read(name))) as book:
                        parts = [n for n in book.namelist() if re.fullmatch(
                            r"xl/(sharedStrings|workbook)\.xml|xl/worksheets/[^/]+\.xml|docProps/(core|app)\.xml", n)]
                        text = " ".join(" ".join(re.findall(r'\bname="([^"]*)"', x)) + " " + re.sub(r"<[^>]+>", " ", x)
                                        for x in (book.read(n).decode("utf-8", "ignore") for n in parts))
                except zipfile.BadZipFile:
                    text = "DAMAGED_EMBEDDING"
                found.append((name, re.sub(r"\s+", " ", html.unescape(text)).strip()))
    return found


def check(root: Path, deck: Path, audience: str, forbid=()) -> list:
    root = root.resolve()
    if not deck.is_file() or deck.suffix.lower() not in (".pptx", ".potx"):
        raise ValueError(f"Not a .pptx deck: {deck}")
    register = root / REGISTER
    rows, _ = register_rows(register.read_text(encoding="utf-8-sig")) if register.is_file() else ([], [])
    sent = {r[0].upper() for r in rows if not empty(r[7])}
    internal = {i.upper() for i in internal_register_ids(root / "internal" / "open-items.md")}
    findings = []
    for where, text in deck_text(deck):
        if MARKER_RE.search(text):
            findings.append(f"{where}: clarification marker. Settle the question or leave the point out.")
        for token in PLACEHOLDER_RE.findall(MARKER_RE.sub("", text)):
            findings.append(f"{where}: placeholder {token} left from the template.")
        if "Template guidance" in text:
            findings.append(f"{where}: template guidance note left. Replace it with the speaker notes.")
        if PRIVATE_RE.search(text):
            findings.append(f"{where}: names an internal file. Remove it.")
        if audience == "technical":
            for amount in PRICE_RE.finditer(text):
                findings.append(f"{where}: amount with a currency ({amount[0].strip()}). Keep prices in the financial deck.")
        for ref in sorted(set(SRC_RE.findall(text)) | set(REQ_RE.findall(text))):
            findings.append(f"{where}: internal ID {ref}. Cite the client's document title, clause or page instead.")
        for qid in {q.upper().replace("\u2010", "-").replace("\u2011", "-") for q in QID_RE.findall(text)}:
            if qid in internal or qid not in sent:
                findings.append(f"{where}: {qid} was never sent to the client. Remove the ID.")
        for name in forbid:
            if name and re.search(r"(?<!\w)" + re.escape(name) + r"(?!\w)", text, re.I):
                findings.append(f"{where}: names {name!r}. Remove names carried over from a sample or another bid.")
    for part, text in package_text(deck):
        if text == "DAMAGED_EMBEDDING":
            findings.append(f"{part}: embedded workbook cannot be read. Remove or replace it.")
            continue
        if "/comment" in part and text:
            findings.append(f"{part}: review comments left. Delete them before sharing.")
        if PRIVATE_RE.search(text):
            findings.append(f"{part}: names an internal file. Remove it.")
        for name in forbid:
            if name and re.search(r"(?<!\w)" + re.escape(name) + r"(?!\w)", text, re.I):
                findings.append(f"{part}: names {name!r} in the file properties, masters, layouts, charts or comments. Remove it.")
    return findings


def main() -> int:
    parser = argparse.ArgumentParser(description="Plan a client deck from the merged proposal, or check a built deck.")
    sub = parser.add_subparsers(dest="command", required=True)
    plan = sub.add_parser("outline", help="Write internal/<audience>-deck-outline.md from the current merged proposal.")
    plan.add_argument("proposal_dir")
    plan.add_argument("--audience", choices=["technical", "financial"], required=True)
    plan.add_argument("--template", help="Sample deck supplied for this bid. Default: the anonymized template in assets.")
    test = sub.add_parser("check", help="Check a built deck for placeholders, markers, internal files, IDs and prices.")
    test.add_argument("proposal_dir")
    test.add_argument("deck")
    test.add_argument("--audience", choices=["technical", "financial"], required=True)
    test.add_argument("--forbid", action="append", default=[], help="Name that must not appear. Repeat for each name.")
    args = parser.parse_args()
    try:
        if args.command == "outline":
            out = outline(Path(args.proposal_dir), args.audience, Path(args.template) if args.template else None)
            print(f"Wrote {out}")
            return 0
        findings = check(Path(args.proposal_dir), Path(args.deck), args.audience, args.forbid)
    except (ValueError, OSError, zipfile.BadZipFile) as error:
        print(f"deck.py: error: {error}", file=sys.stderr)
        return 2
    for finding in findings:
        print(finding)
    print(f"{len(findings)} finding(s) in {Path(args.deck).name}.")
    return 1 if findings else 0


if __name__ == "__main__":
    if not sys.stdout.isatty():
        sys.stdout.reconfigure(encoding="utf-8")
    sys.exit(main())
