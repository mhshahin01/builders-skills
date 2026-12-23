import argparse
import functools
import hashlib
import html
import io
import re
import sys
import zipfile
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))

from clarifications import FILE as REGISTER, MARKER_RE, PRICE_RE, empty, internal_register_ids, register_rows
from editorial import FIGURE_RE, figure_key
from merge_proposal import output_path, read_manifest, render
from proposal_master import console
from proposal_template import FENCE_RE
from traceability import normalize, tables_in
from validate_proposal import CLIENT_ID_RE, INTERNAL_FILE_RE as PRIVATE_RE, LOREM_RE, PLACEHOLDER_RE, RECORD_ID_RE, MARKER_RE as DRAFT_RE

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
        ("Cutover and service transition", "process", ["10.8"]),
        ("Timeline and milestones", "table", ["11.1", "11.3"]),
        ("Team", "card-grid", ["12.1", "12.2"]),
        ("Acceptance", "table", ["13.2"]),
        ("Support and service levels", "table", ["14.1", "14.3"]),
        ("Dependencies and risks", "six-cards", ["16.2", "16.4"]),
        ("Why us", "six-cards", ["17.2", "17.3"]),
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
TEXT_RE = re.compile(r"<a:t(?:\s[^>]*)?>([^<]*)</a:t>")
EXTRA_RE = re.compile(r"docProps/(core|app|custom)\.xml|ppt/(slideMasters|slideLayouts|notesMasters|handoutMasters|charts|diagrams|comments|commentAuthors)[^/]*(/[^/]+)?\.xml")
ATTR_RE = re.compile(r"<p:cNvPr\b[^>]*>")
QID_RE = re.compile(r"\b((?:Q|CF)[-\u2010\u2011\u2013]\d{3,})\b", re.I)
REPEAT_SLIDES = 3
REPEAT_WORDS = 4
SECTION_TAG_RE = re.compile(r"^(?:(?:details|key point)\s+)?(?:full detail in\s+)?sections?\s+[\d.]+(?:(?:,\s*|\s+and\s+)[\d.]+)*(?:\s+of the proposal)?$")
CLAIM_RE = re.compile(r"\b(?:guarantee[ds]?|guaranteeing|risk[- ]free|zero (?:downtime|defects|risk|outages?)|100 ?% (?:uptime|availability|accuracy))\b", re.I)
OUTLINE_PROPOSAL_RE = re.compile(r"^- Proposal: `([^`]+)`, SHA-256 `([0-9a-f]{64})`", re.M)
PROPOSED_RE = re.compile(r"\((?:[^()]*\s)?proposed\b[^()]*\)", re.I)
OPEN_LABEL_RE = re.compile(r"\((?:[^()]*\s)?proposed\b[^()]*$", re.I)
OPEN_RE = re.compile(r"(?<![\w-])Open(?![\w-])")
OPEN_CELL_RE = re.compile(r"^\**Open\b")
RANGE_RE = re.compile(r"\b[A-Z]{2,}[-\u2010\u2011\u2013]\d+\s+to\s+[A-Z]{2,}[-\u2010\u2011\u2013]\d+\b")
NEXT_RE = re.compile(r"[A-Z0-9\u0600-\u06ff\"'\u201c]")
ABBREV_RE = re.compile(r"(?:\b(?:e\.g|i\.e|etc|vs|approx|incl|excl|cf|al|No|Nos|Fig|Mr|Mrs|Ms|Dr|St|Ltd|Inc|Co|Jr|Sr)|(?<![\w.])[A-Z])\.$")
STOP_END_RE = re.compile(
    r"(?:\b(?:a|an|the|and|or|but|nor|so|because|that|which|whose|while|whereas|if|than|of|to|for|with|from|by|at|into|onto"
    r"|via|per|between|within|without|across|during|through|under|until|upon|among|against|towards?|its|their|our|your|his|her)"
    r"|[,;:(\-\u2013])\s*$", re.I)
BULLET_RE = re.compile(r"^[\s\u2022\u25aa\u25cf\u2023\u2043\u25e6\-*]+")
CUT_END_RE = re.compile(r"(?:\.\.\.|\u2026)\s*$")
CAPTION_RE = re.compile(r"^\*\*([^*.!?]{1,40})\*\*:?$")
PARAGRAPHS = 6
TABLE_ROWS = 12
CLAUSE_RE = re.compile(r"\s*[|;\n]\s*|(?<!\.\.)(?<=[.!?])\s+(?=[A-Z0-9])")
OUTLINE_TEMPLATE_RE = re.compile(r"^- Template: (default anonymized template|sample supplied for this bid) `([^`]+)`, SHA-256 `([0-9a-f]{64})`", re.M)


def load_manifest(root: Path) -> dict:
    path = root / "internal" / "manifest.json"
    if not path.is_file():
        raise ValueError(f"Missing {path}. Create the proposal with init_proposal.py first.")
    return read_manifest(path)


def unreadable_fix(path: Path) -> str:
    if Path(path).resolve() == DEFAULT_TEMPLATE.resolve():
        return f"Restore {DEFAULT_TEMPLATE.parent.name}/{DEFAULT_TEMPLATE.name} in the skill's assets folder from the skill package."
    return "Open it in PowerPoint and save it again as .pptx, or pass another .pptx or .potx file."


def opened(deck: Path):
    try:
        archive = zipfile.ZipFile(deck)
    except (zipfile.BadZipFile, OSError) as error:
        raise ValueError(f"Cannot read {deck.name} as a PowerPoint file: {error}. {unreadable_fix(deck)}") from None
    if "ppt/presentation.xml" not in archive.namelist():
        archive.close()
        raise ValueError(f"Cannot read {deck.name} as a PowerPoint file: ppt/presentation.xml is missing. {unreadable_fix(deck)}")
    return archive


def missing_template(template: Path, sample: bool) -> str:
    if not sample:
        return f"The default deck template is missing: {template}. {unreadable_fix(template)}"
    return (f"Deck template not found or not a .pptx or .potx file: {template}. Pass a sample deck saved as .pptx or .potx, "
            "or leave out --template to use the default template.")


def no_plan(manifest: dict, audience: str) -> str:
    planned = [a for a in PLAN if a != audience and manifest.get(a)]
    fix = (f"Use --audience {planned[0]}, which it plans." if planned else
           "Plan that proposal in internal/manifest.json with init_proposal.py first.")
    return f"The manifest plans no {audience} proposal. {fix}"


def slide_parts(archive) -> list:
    order = re.findall(r"<p:sldId\b[^>]*r:id=\"([^\"]+)\"", archive.read("ppt/presentation.xml").decode("utf-8"))
    links = rels(archive, "ppt/presentation.xml")
    return [links[rid][1] for rid in order if rid in links]


def sample_slides(template: Path) -> list:
    found = []
    with opened(template) as archive:
        for number, slide in enumerate(slide_parts(archive), 1):
            layout = next((target for kind, target in rels(archive, slide).values() if kind == "slideLayout"), None)
            name = ""
            if layout and layout in archive.namelist():
                match = re.search(r"<p:cSld\b[^>]*\bname=\"([^\"]*)\"", archive.read(layout).decode("utf-8"))
                name = html.unescape(match[1]) if match else ""
            text = next(iter(paragraphs(archive.read(slide).decode("utf-8"))), "")
            found.append(f"| {number} | {name or '-'} | {" ".join(text.split()).replace('|', '/') or '-'} |")
    if not found:
        raise ValueError(f"{template.name} has no slides to use as patterns. Pass a sample deck that holds at least one slide.")
    return found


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


def digits(text: str) -> str:
    return re.sub(r"\d+", lambda m: str(int(m[0])), normalize(text))


def sentences(text: str) -> list:
    text = " ".join(text.split())
    found, start, depth = [], 0, 0
    for index, char in enumerate(text):
        if char in "([":
            depth += 1
        elif char in ")]":
            depth = max(0, depth - 1)
        elif (char in ".!?\u061f" and not depth and text[index + 1:index + 2] == " "
              and NEXT_RE.match(text[index + 2:index + 3]) and not ABBREV_RE.search(text[start:index + 1])):
            found.append(text[start:index + 1].strip())
            start = index + 2
    found.append(text[start:].strip())
    return [s for s in found if s]


def units(text: str) -> list:
    found = []
    for sentence in sentences(text):
        pieces, start, depth = [], 0, 0
        for index, char in enumerate(sentence):
            if char in "([":
                depth += 1
            elif char in ")]":
                depth = max(0, depth - 1)
            elif char in ";|" and not depth:
                pieces.append([sentence[start:index].strip(), "; " if char == ";" else " | "])
                start = index + 1
        pieces.append([sentence[start:].strip(), " "])
        for piece, joiner in pieces:
            if not piece:
                continue
            if found and piece.startswith("("):
                found[-1] = [found[-1][0] + found[-1][1].rstrip() + " " + piece, joiner]
            else:
                found.append([piece, joiner])
    return [tuple(u) for u in found]


def joined(parts: list) -> str:
    return "".join(text + joiner for text, joiner in parts).strip().rstrip(";|,: ").strip()


def labels_kept(shown: str, full: str) -> bool:
    marked, _ = labelled(full)
    _, plain = labelled(shown)
    return not (set(plain) & marked) and (not OPEN_RE.search(full) or bool(OPEN_RE.search(shown)))


def clauses(text: str) -> list:
    return [c for c in CLAUSE_RE.split(text) if c and c.strip()]


def labelled(text: str) -> tuple:
    marked, plain = set(), {}
    for clause in clauses(text):
        value = " ".join(digits(clause).replace("*", "").split())
        for match in FIGURE_RE.finditer(value):
            if PROPOSED_RE.search(value[match.end():]):
                marked.add(figure_key(match))
            else:
                plain.setdefault(figure_key(match), []).append(value)
    return marked, plain


def unlabelled_source(clause: str, key: str, plain: dict) -> bool:
    shown = " ".join(clause.split()).rstrip(" .")
    return len(shown) >= 12 and any(value.startswith(shown) or shown in value for value in plain.get(key, []))


def open_rows(text: str) -> set:
    return {normalize(row[0]).strip(" *") for _, rows in tables_in(text) for row in rows
            if len(row) > 1 and row[0].strip() and any(OPEN_CELL_RE.match(c.strip()) for c in row[1:])}


def slide_rows(deck: Path) -> list:
    found = []
    with opened(deck) as archive:
        for number, slide in enumerate(slide_parts(archive), 1):
            xml = archive.read(slide).decode("utf-8")
            for row in re.findall(r"<a:tr\b.*?</a:tr>", xml, re.S):
                cells = [html.unescape("".join(TEXT_RE.findall(c))) for c in re.findall(r"<a:tc\b.*?</a:tc>", row, re.S)]
                found.append((f"slide {number}", cells))
            xml = re.sub(r"<a:tbl>.*?</a:tbl>", "", xml, flags=re.S)
            found += [(f"slide {number}", [text]) for text in paragraphs(xml)]
    return found


def slide_cards(deck: Path) -> list:
    from deck_build import Slide
    found = []
    with opened(deck) as archive:
        for number, slide in enumerate(slide_parts(archive), 1):
            for card in Slide(archive.read(slide).decode("utf-8")).cards:
                shapes = sorted((s for s in card.children if s is not card), key=lambda s: (s.y, s.x))
                found.append((f"slide {number}", [text for s in shapes for text in paragraphs(s.xml)]))
    return found


def card_hides_open(texts: list, wanted: set) -> str:
    if any(OPEN_RE.search(text) for text in texts):
        return ""
    for text in texts:
        value = normalize(BULLET_RE.sub("", text)).strip(" .*")
        if any(value == key or (len(value) >= 12 and key.startswith(value)) for key in wanted):
            return " ".join(BULLET_RE.sub("", text).split())
    return ""


def unit_key(text: str) -> str:
    return " ".join(digits(BULLET_RE.sub("", text)).replace("*", "").split()).strip(" .;:")


def slide_units(deck: Path) -> tuple:
    units_found, rows_found = {}, {}

    def add(store, text, number):
        key = unit_key(text)
        capitals = re.search(r"[A-Z]", text) and not re.search(r"[a-z]", text)
        if len(key.split()) >= REPEAT_WORDS and not capitals and not SECTION_TAG_RE.fullmatch(key):
            entry = store.setdefault(key, [" ".join(text.split()), set()])
            entry[1].add(number)

    with opened(deck) as archive:
        for number, slide in enumerate(slide_parts(archive), 1):
            xml = archive.read(slide).decode("utf-8")
            for table in re.findall(r"<a:tbl>.*?</a:tbl>", xml, re.S):
                for row in re.findall(r"<a:tr\b.*?</a:tr>", table, re.S)[1:]:
                    cells = [html.unescape("".join(TEXT_RE.findall(c))) for c in re.findall(r"<a:tc\b.*?</a:tc>", row, re.S)]
                    filled = [c for c in cells if c.strip()]
                    if len(filled) >= 2:
                        add(rows_found, " | ".join(filled), number)
                    for value in filled:
                        add(units_found, value, number)
            for text in paragraphs(re.sub(r"<a:tbl>.*?</a:tbl>", "", xml, flags=re.S)):
                add(units_found, text, number)
                for sentence in sentences(BULLET_RE.sub("", text)):
                    add(units_found, sentence, number)
    return units_found, rows_found


def repeated_rows(deck: Path) -> list:
    _, rows = slide_units(deck)
    return [f"{', '.join(f'slide {n}' for n in sorted(places))}: the table row \"{shown[:80]}\" is on {len(places)} slides. "
            "Show each row on one slide and delete the copies." for shown, places in rows.values() if len(places) >= 2]


def repeated_units(deck: Path) -> list:
    found, listed = [], []
    for key, (shown, places) in sorted(slide_units(deck)[0].items(), key=lambda item: -len(item[0])):
        if len(places) < 2 or any(key in longer and places == other for longer, other in listed):
            continue
        listed.append((key, places))
        found.append(f"{', '.join(f'slide {n}' for n in sorted(places))}: \"{shown[:80]}\" appears on {len(places)} slides. "
                     "Show each fact on one slide.")
    return found


def hides_open(cells: list, wanted: set) -> str:
    head = normalize(BULLET_RE.sub("", cells[0])).strip(" .*").removesuffix("...").strip()
    for key in wanted:
        if len(cells) > 1 and (head == key or (len(head) >= 12 and key.startswith(head))):
            return key
        if len(cells) == 1 and head.startswith(key + ":"):
            return key
    return ""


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
    points, tables, para, table, caption = [], [], [], None, ""
    starters = starter_rows()
    fenced = False
    for line in lines + [""]:
        stripped = line.strip()
        if FENCE_RE.match(line):
            fenced = not fenced
            continue
        if fenced:
            continue
        if stripped.startswith("|"):
            if para:
                points.append(" ".join(para))
                para = []
            cells = cells_of(stripped)
            if table is None:
                table = {"caption": caption, "rows": []}
                tables.append(table)
                caption = ""
            if all(re.fullmatch(r":?-{3,}:?", c) for c in cells if c):
                continue
            if not table["rows"] or (any(cells) and cells not in starters):
                table["rows"].append([" ".join(c.split()) for c in cells])
            continue
        table = None
        label = CAPTION_RE.fullmatch(stripped)
        if label:
            caption = label[1].strip()
        if stripped and not stripped.startswith("#") and not stripped.startswith("<!--") and not label:
            para.append(stripped.lstrip("-* ").replace("**", ""))
            caption = ""
            continue
        if para:
            points.append(" ".join(para))
            para = []
    found = points[:PARAGRAPHS]
    if len(points) > PARAGRAPHS:
        found.append(f"{len(points) - PARAGRAPHS} more paragraph(s) in the proposal")
    for item in tables:
        rows = item["rows"]
        if len(rows) > 1:
            found.append(f"Table{' (' + item['caption'] + ')' if item['caption'] else ''}: " + " | ".join(rows[0]))
            found += ["Row: " + " | ".join(row) for row in rows[1:TABLE_ROWS + 1]]
            if len(rows) > TABLE_ROWS + 1:
                found.append(f"{len(rows) - TABLE_ROWS - 1} more row(s) in the proposal")
    return found


def outline(root: Path, audience: str, template: Path = None) -> Path:
    root = root.resolve()
    manifest = load_manifest(root)
    if audience not in PLAN or not manifest.get(audience):
        raise ValueError(no_plan(manifest, audience))
    merged = output_path(root, manifest, audience)
    if not merged.is_file():
        raise ValueError(f"Missing {merged.name}. Run merge_proposal.py --audience {audience} first.")
    if merged.read_text(encoding="utf-8") != render(root, manifest, audience):
        raise ValueError(f"{merged.name} is older than its chunks. Run merge_proposal.py --audience {audience} again.")
    sample = template is not None
    template = Path(template).resolve() if sample else DEFAULT_TEMPLATE
    if not template.is_file() or template.suffix.lower() not in (".pptx", ".potx"):
        raise ValueError(missing_template(template, sample))
    samples = sample_slides(template) if sample else []
    status = {e["section"]: e.get("status", "Pending") for e in manifest[audience] if e.get("include", True)}
    parts = subsections(merged.read_text(encoding="utf-8"))
    title = "Technical" if audience == "technical" else "Financial"
    head = [
        f"# {title} deck outline | {manifest['project']}", "",
        "Internal working file. Keep it out of client files. Rebuild it after every merge.", "",
        f"- Proposal: `{merged.name}`, SHA-256 `{digest(merged)}`, baseline {manifest['baseline']}",
        f"- Template: {'sample supplied for this bid' if sample else 'default anonymized template'} `{template.name}`, "
        f"SHA-256 `{digest(template)}`",
    ]
    if sample:
        head += ["- Slides in the sample. Record in the Template slide column which sample slide serves each pattern.", "",
                 "| Sample slide | Layout | First text |", "| --- | --- | --- |", *samples]
    else:
        head.append("- Pattern slides in the default template: " + ", ".join(f"{n} {p}" for p, n in PATTERNS.items()))
    head += ["", "| No. | Slide | Pattern | Template slide | Proposal sections | Status |", "| --- | --- | --- | --- | --- | --- |"]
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
    with opened(deck) as archive:
        for number, slide in enumerate(slide_parts(archive), 1):
            found += [(f"slide {number}", text) for text in paragraphs(archive.read(slide).decode("utf-8"))]
            for kind, target in rels(archive, slide).values():
                if kind == "notesSlide":
                    found += [(f"slide {number} notes", text) for text in paragraphs(archive.read(target).decode("utf-8"))]
    return found


def package_text(deck: Path) -> list:
    found = []
    with opened(deck) as archive:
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


def stale(root: Path, manifest: dict, audience: str, template=None) -> list:
    merged = output_path(root, manifest, audience)
    plan = root / "internal" / f"{audience}-deck-outline.md"
    found = []
    if merged.is_file() and merged.read_text(encoding="utf-8") != render(root, manifest, audience):
        found.append(f"{merged.name} is older than its chunks. Run merge_proposal.py --audience {audience} and "
                     f"deck.py outline again, then update the deck.")
    text = plan.read_text(encoding="utf-8") if plan.is_file() else ""
    recorded = OUTLINE_PROPOSAL_RE.search(text)
    if recorded and merged.is_file() and (recorded[1] != merged.name or recorded[2] != digest(merged)):
        found.append(f"internal/{plan.name} was planned from another version of the proposal: {merged.name} changed "
                     "after the outline. Run deck.py outline again and update the deck.")
    used = OUTLINE_TEMPLATE_RE.search(text)
    source = DEFAULT_TEMPLATE if used and used[1].startswith("default") else Path(template) if template else None
    if used and source and source.is_file() and digest(source) != used[3]:
        found.append(f"internal/{plan.name} records another version of the template {used[2]}. "
                     "Run deck.py outline again and rebuild the deck on the current template.")
    return found


def figures(text: str) -> set:
    return {figure_key(m) for m in FIGURE_RE.finditer(re.sub(r"\d+", lambda m: str(int(m[0])), normalize(text)))}


def by_slide(places) -> list:
    return sorted(places, key=lambda where: int(where.split()[1]))


def review(root: Path, deck: Path, audience: str) -> list:
    root = root.resolve()
    merged = output_path(root, load_manifest(root), audience)
    known = figures(merged.read_text(encoding="utf-8")) if merged.is_file() else None
    slides, shown = {}, {}
    for where, text in deck_text(deck):
        if where.endswith("notes"):
            continue
        for match in FIGURE_RE.finditer(re.sub(r"\d+", lambda m: str(int(m[0])), normalize(text))):
            slides.setdefault(figure_key(match), set()).add(where)
            shown.setdefault(figure_key(match), match[0])
    notes = [f"{', '.join(by_slide(places))}: \"{shown[key]}\" is not in {merged.name}. Take figures from the proposal."
             for key, places in slides.items() if known is not None and key not in known]
    notes += [f"{', '.join(by_slide(places))}: \"{shown[key]}\" appears on {len(places)} slides. Show each fact on one slide."
              for key, places in slides.items() if len(places) >= REPEAT_SLIDES]
    notes += repeated_units(deck)
    if known is not None:
        text = merged.read_text(encoding="utf-8")
        wanted = open_rows(text)
        for where, cells in slide_rows(deck):
            key = cells and hides_open(cells, wanted)
            if key and not any(OPEN_RE.search(c) for c in cells):
                notes.append(f"{where}: the row \"{BULLET_RE.sub('', cells[0])[:60]}\" is Open in {merged.name}, but the slide row does not say so. "
                             "Show it as open or leave the row out.")
        for where, texts in slide_cards(deck):
            key = card_hides_open(texts, wanted)
            if key:
                notes.append(f"{where}: the card \"{key[:60]}\" is Open in {merged.name}, but the card does not say so. "
                             "Show it as open or leave the card out.")
        claims = {normalize(m[0]) for m in CLAIM_RE.finditer(text)}
        for where, text in deck_text(deck):
            for match in CLAIM_RE.finditer(text):
                if normalize(match[0]) not in claims:
                    notes.append(f"{where}: \"{match[0]}\" is a commitment not made in {merged.name}. Keep only commitments "
                                 "the proposal makes.")
    return notes


def lost_labels(merged: Path, deck: Path) -> list:
    if not merged.is_file():
        return []
    (marked, plain_in_merge), found, reported = labelled(merged.read_text(encoding="utf-8")), [], set()
    for where, value in deck_text(deck):
        if where.endswith("notes"):
            continue
        for clause in clauses(value):
            plain = digits(clause)
            for match in FIGURE_RE.finditer(plain):
                key = figure_key(match)
                if (key in marked and not PROPOSED_RE.search(plain[match.end():]) and (where, key) not in reported
                        and not unlabelled_source(plain, key, plain_in_merge)):
                    reported.add((where, key))
                    found.append(f"{where}: \"{match[0]}\" is marked proposed in {merged.name} but not on the slide. "
                                 "Keep the (proposed) label beside a figure the service provider set.")
    return found


def cut_text(where: str, text: str) -> str:
    value = " ".join(BULLET_RE.sub("", text).split())
    if CUT_END_RE.search(value):
        return f"{where}: \"{value[-60:]}\" ends with an ellipsis. Show whole sentences or leave the point out."
    if len(value.split()) >= 3 and STOP_END_RE.search(value):
        return f"{where}: \"{value[-60:]}\" stops mid-sentence. Show whole sentences or leave the point out."
    return ""


def check(root: Path, deck: Path, audience: str, forbid=(), template=None) -> list:
    root = root.resolve()
    if not deck.is_file():
        raise ValueError(f"Deck not found: {deck}. Pass the path of the built deck, such as the file deck.py build wrote.")
    if deck.suffix.lower() not in (".pptx", ".potx"):
        raise ValueError(f"Not a .pptx deck: {deck}. Pass the .pptx file of the deck.")
    manifest = load_manifest(root)
    if not manifest.get(audience):
        raise ValueError(no_plan(manifest, audience))
    register = root / REGISTER
    rows, _ = register_rows(register.read_text(encoding="utf-8-sig")) if register.is_file() else ([], [])
    sent = {r[0].upper() for r in rows if not empty(r[7])}
    internal = {i.upper() for i in internal_register_ids(root / "internal" / "open-items.md")}
    findings = stale(root, manifest, audience, template)
    findings += lost_labels(output_path(root, manifest, audience), deck)
    findings += repeated_rows(deck)
    for where, text in deck_text(deck):
        if not where.endswith("notes") and cut_text(where, text):
            findings.append(cut_text(where, text))
        if MARKER_RE.search(text):
            findings.append(f"{where}: clarification marker. Settle the question or leave the point out.")
        for token in PLACEHOLDER_RE.findall(MARKER_RE.sub("", text)) + LOREM_RE.findall(text):
            findings.append(f"{where}: placeholder {token} left from the template.")
        if "Template guidance" in text:
            findings.append(f"{where}: template guidance note left. Replace it with the speaker notes.")
        if PRIVATE_RE.search(text):
            findings.append(f"{where}: names an internal file. Remove it.")
        if audience == "technical":
            for amount in PRICE_RE.finditer(text):
                findings.append(f"{where}: amount with a currency ({amount[0].strip()}). Keep prices in the financial deck.")
        for ref in sorted(set(CLIENT_ID_RE.findall(text))):
            findings.append(f"{where}: internal ID {ref}. Cite the client's document title, clause or page instead.")
        for ref in sorted(set(RECORD_ID_RE.findall(text))):
            findings.append(f"{where}: internal decision or check ID {ref}. State the decision itself.")
        for qid in {q.upper().replace("\u2010", "-").replace("\u2011", "-").replace("\u2013", "-") for q in QID_RE.findall(text)}:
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
        for ref in sorted(set(CLIENT_ID_RE.findall(text)) | set(RECORD_ID_RE.findall(text))):
            findings.append(f"{part}: internal ID {ref} in the file properties, masters, layouts, charts or comments. Remove it.")
        for name in forbid:
            if name and re.search(r"(?<!\w)" + re.escape(name) + r"(?!\w)", text, re.I):
                findings.append(f"{part}: names {name!r} in the file properties, masters, layouts, charts or comments. Remove it.")
    return list(dict.fromkeys(findings))


def main() -> int:
    console()
    parser = argparse.ArgumentParser(description="Plan a client deck from the merged proposal, build a draft from the outline, or check a built deck.")
    sub = parser.add_subparsers(dest="command", required=True)
    plan = sub.add_parser("outline", help="Write internal/<audience>-deck-outline.md from the current merged proposal.")
    plan.add_argument("proposal_dir")
    plan.add_argument("--audience", choices=["technical", "financial"], required=True)
    plan.add_argument("--template", help="Sample deck supplied for this bid. Default: the anonymized template in assets.")
    make = sub.add_parser("build", help="Write a draft deck from internal/<audience>-deck-outline.md on the template.")
    make.add_argument("proposal_dir")
    make.add_argument("--audience", choices=["technical", "financial"], required=True)
    make.add_argument("--template", help="Sample deck named in the outline. Default: the anonymized template in assets.")
    make.add_argument("--out", help="Output .pptx. Default: <AUDIENCE>-<slug>-v<baseline>-DECK.pptx beside the merged file.")
    make.add_argument("--force", action="store_true", help="Replace an existing output file.")
    test = sub.add_parser("check", help="Check a built deck for placeholders, markers, internal files, IDs and prices.")
    test.add_argument("proposal_dir")
    test.add_argument("deck")
    test.add_argument("--audience", choices=["technical", "financial"], required=True)
    test.add_argument("--forbid", action="append", default=[], help="Name that must not appear. Repeat for each name.")
    test.add_argument("--template", help="Sample deck named in the outline, to confirm it has not changed.")
    args = parser.parse_args()
    try:
        if args.command == "outline":
            out = outline(Path(args.proposal_dir), args.audience, Path(args.template) if args.template else None)
            print(f"Wrote {out}")
            return 0
        if args.command == "build":
            from deck_build import build
            out, count, skipped, notices = build(Path(args.proposal_dir), args.audience, args.template and Path(args.template),
                                                 args.out and Path(args.out), args.force)
            print(f"Wrote {out} with {count} slide(s). It is a draft: render every slide, then run deck.py check.")
            for line in notices:
                print(f"- {line}")
            if skipped:
                print("Left out: " + "; ".join(skipped) + ".")
            return 0
        findings = check(Path(args.proposal_dir), Path(args.deck), args.audience, args.forbid, args.template)
        notes = review(Path(args.proposal_dir), Path(args.deck), args.audience)
    except (ValueError, OSError, zipfile.BadZipFile) as error:
        print(f"deck.py: error: {error}", file=sys.stderr)
        return 2
    for finding in findings:
        print(finding)
    print(f"{len(findings)} finding(s) in {Path(args.deck).name}.")
    if notes:
        print("For manual review (does not fail the check):")
        for note in notes:
            print(f"- {note}")
    return 1 if findings else 0


if __name__ == "__main__":
    sys.exit(main())
