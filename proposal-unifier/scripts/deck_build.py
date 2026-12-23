import copy
import html
import posixpath
import re
import zipfile
from datetime import datetime, timezone
from pathlib import Path

from clarifications import PRICE_RE
from deck import (DEFAULT_TEMPLATE, OPEN_CELL_RE, OPEN_RE, OUTLINE_PROPOSAL_RE, OUTLINE_TEMPLATE_RE, PATTERNS, PROPOSED_RE,
                  STOP_END_RE, joined, labels_kept, load_manifest, no_plan, opened, rels, sentences, slide_parts, stale, units)
from editorial import FIGURE_RE, figure_key
from traceability import normalize
from merge_proposal import output_path
from proposal_template import SERVICE_PROVIDER
from validate_proposal import PLACEHOLDER_RE, QID_RE

EMU_PT = 12700
REL = "http://schemas.openxmlformats.org/officeDocument/2006/relationships"
PKG = "http://schemas.openxmlformats.org/package/2006/relationships"
NS = ('xmlns:a="http://schemas.openxmlformats.org/drawingml/2006/main" '
      f'xmlns:r="{REL}" xmlns:p="http://schemas.openxmlformats.org/presentationml/2006/main"')
SLIDE_CT = "application/vnd.openxmlformats-officedocument.presentationml.slide+xml"
NOTES_CT = "application/vnd.openxmlformats-officedocument.presentationml.notesSlide+xml"
DROPPED_RELS = ("slide", "commentAuthors", "authors", "thumbnail", "custom-properties")
ROW_RE = re.compile(r"^\| (\d+) \| ([^|]+?) \| ([\w-]+) \| ([^|]*?) \| ([^|]*?) \| (.+?) \|$", re.M)
SHAPE_RE = re.compile(r"<p:(sp|graphicFrame|cxnSp|pic)\b[^>]*>.*?</p:\1>", re.S)
XFRM_RE = re.compile(r'<a:off x="(-?\d+)" y="(-?\d+)"\s*/>\s*<a:ext cx="(\d+)" cy="(\d+)"\s*/>')
RUN_RE = re.compile(r"<a:r>(?:(?!</a:r>).)*?<a:t(?:\s[^>]*)?>([^<]*)</a:t>(?:(?!<a:r>).)*?</a:r>", re.S)
PARA_RE = re.compile(r"<a:p>.*?</a:p>|<a:p\s[^>]*>.*?</a:p>", re.S)
TEXT_RE = re.compile(r"<a:t(?:\s[^>]*)?>([^<]*)</a:t>")
SIZE_RE = re.compile(r'(<a:rPr\b[^>]*?\bsz=")(\d+)')
ID_CELL_RE = re.compile(r"^([A-Z][A-Z0-9]{0,5}-\d+[A-Z]?)\b[\s:.-]*(.*)$")
ARABIC_RE = re.compile(r"[\u0600-\u06ff]")
CONTROL_RE = re.compile(r"[\x00-\x08\x0b\x0c\x0e-\x1f]")
MORE_RE = re.compile(r"^(\d+) more (row|paragraph)\(s\) in the proposal$")
TABLE_POINT_RE = re.compile(r"^Table(?: \(([^)]*)\))?: (.*)$")
OPEN_POINT_RE = re.compile(r"\[NEEDS\b", re.I)
HIGH_RE = re.compile(r"status|effect|impact|affect|if late|target|pass|timing|\bdue\b|deadline|needed by|period|coverage"
                     r"|baseline|result|duration|\bdate\b|\bwhen\b|الحالة|الأثر|المستهدف", re.I)
LOW_RE = re.compile(r"evidence|source|record|related|requirement|reference|approver|\bnotes?\b|locator|trace", re.I)
WORD_RE = re.compile(r"[^\W_]+")
SMALL_WORDS = {"the", "a", "an", "and", "or", "of", "to", "for", "in", "on", "by", "with", "from", "at", "is", "are", "be", "will"}
GAP = 12700 * 2
BIG_SHARE = 0.25
RTL_PPR = '<a:pPr algn="r" rtl="1"'
MAX_ROWS = 6
HEAD_H = 548640
MARGINS = 210312 * 2
MIN_USE = 0.3
CARD_LIMITS = {"six-cards": 6, "card-grid": 7, "process": 5}
CARD_MARKERS = {"six-cards": "[Card heading]", "card-grid": "[Capability or item]", "process": "[Step]"}
BODY_CELLS = 4
CONNECTIVE_RE = re.compile(r"^(?:first|second|third|fourth|finally|then|also|however|and|but|so|this|these|that|those|it|they)\b", re.I)
BACKREF_RE = re.compile(r"^(?:The same\b|The above\b|As (?:above|before|noted|stated|shown|described|mentioned)\b|Above\b"
                        r"|This(?! (?:proposal|offer|bid|document)\b)\b|These\b|Those\b|That\b|It\b|Its\b|They\b|Their\b"
                        r"|Such\b|Also\b|Likewise\b|Similarly\b|In addition\b|However\b|Therefore\b)")
SENTENCE_START_RE = re.compile(r"^[\"'\u201c(]?[A-Z0-9]")
FACT_WORDS = 4


def esc(text: str) -> str:
    return html.escape(CONTROL_RE.sub("", text), quote=False)


def width_of(size: int, bold: bool) -> float:
    return size / 100 * (0.6 if bold else 0.53)


def lines_needed(text: str, width: int, size: int, bold=False) -> int:
    per_line = max(3, int(width / EMU_PT / width_of(size, bold)))
    count, used = 0, 0
    for word in text.split():
        size_of = len(word)
        if used and used + 1 + size_of <= per_line:
            used += 1 + size_of
            continue
        count += 1
        used = size_of
        while used > per_line:
            count += 1
            used -= per_line
    return count


def fits(text: str, width: int, size: int, lines: int, bold=False) -> bool:
    return bool(text) and lines >= 1 and lines_needed(text, width, size, bold) <= lines


def fit_count(parts: list, width: int, size: int, lines: int, bold=False) -> int:
    count = 0
    for number in range(1, len(parts) + 1):
        if not fits(joined(parts[:number]), width, size, lines, bold):
            break
        count = number
    return count


def fit(text: str, width: int, size: int, lines: int, bold=False) -> str:
    parts = units(text)
    return joined(parts[:fit_count(parts, width, size, lines, bold)])


def whole(text: str, width: int, size: int, lines: int, bold=False) -> str:
    text = " ".join(text.split())
    return text if fits(text, width, size, lines, bold) else ""


def clause_cuts(text: str) -> list:
    cuts, depth = [], 0
    for index, char in enumerate(text):
        if char in "([":
            if char == "(" and not depth and index:
                cuts.append(index)
            depth += 1
        elif char in ")]":
            depth = max(0, depth - 1)
        elif not depth and (char in ",;:" or (char in "-\u2013" and text[index - 1:index] == " " and text[index + 1:index + 2] == " ")):
            cuts.append(index)
    return cuts


def heading_fit(text: str, width: int, size: int, lines: int, bold=False) -> str:
    text = " ".join(text.split())
    if fits(text, width, size, lines, bold):
        return text
    for cut in reversed(clause_cuts(text)):
        value = text[:cut].rstrip(" ,;:-\u2013(").strip()
        if fits(value, width, size, lines, bold) and not STOP_END_RE.search(value) and labels_kept(value, text):
            return value
    return ""


def remainder(text: str, shown: str) -> str:
    text = " ".join(text.split())
    if not shown:
        return text
    return text[len(shown):].strip(" ;|,.:") if text.startswith(shown) else ""


def gist(text: str) -> str:
    words = text.split()
    return '"' + " ".join(words[:8]) + ("..." if len(words) > 8 else "") + '"'


def cell_parts(cells: list) -> list:
    parts = []
    for index, text in enumerate(cells):
        following = cells[index + 1] if index + 1 < len(cells) else None
        if following is None:
            joiner = ""
        elif re.search(r"[.!?]$", text):
            joiner = " "
        elif SENTENCE_START_RE.match(following):
            joiner = ". "
        else:
            joiner = "; "
        parts.append((text, joiner))
    if parts and any(j != "; " for _, j in parts[:-1]) and not re.search(r"[.!?]$", parts[-1][0]):
        parts[-1] = (parts[-1][0], ".")
    return parts


def dangling(sentence: str) -> bool:
    return bool(BACKREF_RE.match(sentence.strip()))


def fact_text(text: str) -> str:
    return " ".join(normalize(text).replace("*", "").strip(" .;:").split())


def arabic(text: str) -> bool:
    return bool(ARABIC_RE.search(text))


def paragraph(text: str, color: str = "", size: int = 0) -> str:
    right = arabic(text)
    lang = "ar-SA" if right else "en-US"
    sized = f' sz="{size}"' if size else ""
    props = (f'<a:rPr lang="{lang}"{sized} dirty="0"><a:solidFill><a:srgbClr val="{color}"/></a:solidFill></a:rPr>' if color
             else f'<a:rPr lang="{lang}"{sized} dirty="0"/>')
    return f'<a:p>{RTL_PPR + "/>" if right else ""}<a:r>{props}<a:t>{esc(text)}</a:t></a:r></a:p>'


def sample_look(slide: str) -> tuple:
    background = re.search(r"<p:bg>.*?</p:bg>", slide, re.S)
    if not background or "r:embed" in background[0]:
        return "", ""
    colors = re.findall(r'<a:rPr\b[^>]*>\s*<a:solidFill>\s*<a:srgbClr val="([0-9A-Fa-f]{6})"', slide)
    return background[0], colors[0] if colors else ""


def relative(target: str, base: str) -> str:
    return posixpath.relpath("/" + target, "/" + base)


def read_outline(path: Path) -> tuple:
    text = path.read_text(encoding="utf-8")
    slides = {}
    for m in ROW_RE.finditer(text):
        slides[int(m[1])] = {"number": int(m[1]), "name": m[2].strip(), "pattern": m[3].strip(), "slot": m[4].strip(),
                             "keys": [k.strip() for k in m[5].split(",") if k.strip()], "status": m[6].strip(), "items": []}
    current = None
    for line in text.splitlines():
        head = re.match(r"^## (\d+)\. ", line)
        if head:
            current = slides.get(int(head[1]))
            continue
        item = re.match(r"^- (\d+[A-Z]?\.\d+) (.+)$", line)
        if current is not None and item:
            current["items"].append((item[1], item[2].strip(), []))
            continue
        point = re.match(r"^  - (.+)$", line)
        if current is not None and point and current["items"]:
            current["items"][-1][2].append(point[1].strip())
    return text, [slides[n] for n in sorted(slides)]


def blocked(text: str, audience: str) -> str:
    if audience == "technical" and PRICE_RE.search(text):
        return "priced"
    if OPEN_POINT_RE.search(text) or QID_RE.search(text):
        return "open"
    return ""


def content_of(slide: dict, audience: str) -> dict:
    paras, tables, dropped, open_points, cut, after = [], [], [], [], [], {}
    for key, title, points in slide["items"]:
        table = None
        for point in points:
            more = MORE_RE.match(point)
            head = TABLE_POINT_RE.match(point)
            if head:
                table = {"key": key, "title": title, "caption": (head[1] or "").strip(),
                         "header": [c.strip() for c in head[2].split(" | ")], "rows": [], "more": 0, "removed": 0}
                tables.append(table)
            elif point.startswith("Row: ") and table is not None:
                cells = [" ".join(c.split()) for c in point[5:].split(" | ")]
                row = {"cells": cells, "open": set(), "priced": set()}
                for index, cell in enumerate(cells):
                    kind = blocked(cell, audience)
                    if kind:
                        row[kind].add(index)
                        (dropped if kind == "priced" else open_points).append(key)
                table["rows"].append(row)
            elif more and more[2] == "row" and table is not None:
                table["more"] = int(more[1])
            elif more:
                cut.append((key, f"{more[1]} more paragraph(s)"))
            else:
                table = None
                kept, previous, previous_kind = [], None, ""
                for sentence in sentences(point):
                    kind = blocked(sentence, audience) or (previous_kind if dangling(sentence) else "")
                    if kind:
                        (dropped if kind == "priced" else open_points).append(key)
                    else:
                        kept.append(sentence)
                        after[sentence] = previous
                    previous, previous_kind = sentence, kind
                if kept:
                    paras.append((key, title, kept))
    tables = [t for t in tables if t["rows"]]
    return {"paras": paras, "tables": tables, "dropped": sorted(set(dropped)), "open": sorted(set(open_points)),
            "titles": [(key, title) for key, title, _ in slide["items"]], "cut": cut, "after": after}


def score(label: str) -> int:
    return 2 if HIGH_RE.search(label) else 0 if LOW_RE.search(label) else 1


def filled_columns(table: dict) -> list:
    width = max([len(table["header"])] + [len(r["cells"]) for r in table["rows"]])
    return [i for i in range(width) if i == 0 or any(i < len(r["cells"]) and r["cells"][i].strip(" -.") for r in table["rows"])]


def locked(row: dict) -> bool:
    return any(OPEN_CELL_RE.match(c) or (OPEN_RE.search(c) and len(c.split()) <= 4) for c in row["cells"][1:])


def section_label(keys: list) -> str:
    keys = list(dict.fromkeys(keys))
    if not keys:
        return ""
    joined_keys = keys[0] if len(keys) == 1 else ", ".join(keys[:-1]) + " and " + keys[-1]
    return f"{'Section' if len(keys) == 1 else 'Sections'} {joined_keys}"


def content_words(text: str) -> set:
    return {w for w in WORD_RE.findall(normalize(text)) if w not in SMALL_WORDS}


def figure_keys(text: str) -> set:
    return {figure_key(m) for m in FIGURE_RE.finditer(re.sub(r"\d+", lambda m: str(int(m[0])), normalize(text)))}


def repeated(seen: list, sentence: str):
    keys, words = figure_keys(sentence), content_words(sentence)
    for shown_keys, shown_words, number in seen:
        if keys and keys & shown_keys and words and shown_words and len(words & shown_words) * 2 >= min(len(words), len(shown_words)):
            return number
        if not keys and len(words) >= 5 and words <= shown_words:
            return number
    return None


class Shape:
    def __init__(self, match):
        self.kind, self.xml = match[1], match[0]
        name = re.search(r'<p:cNvPr\b[^>]*\bname="([^"]*)"', self.xml)
        self.name = html.unescape(name[1]) if name else ""
        box = XFRM_RE.search(self.xml)
        self.x, self.y, self.cx, self.cy = (int(v) for v in box.groups()) if box else (0, 0, 0, 0)
        self.moved = False
        self.text = html.unescape("".join(TEXT_RE.findall(self.xml)))
        self.texts = [html.unescape(t) for t in TEXT_RE.findall(self.xml)]
        sizes = [int(s) for s in re.findall(r'<a:rPr\b[^>]*?\bsz="(\d+)"', self.xml)]
        self.size = sizes[0] if sizes else 1800
        self.bold = 'b="1"' in self.xml.split("</a:rPr>")[0] if "<a:rPr" in self.xml else False
        self.removed = False
        self.children = []

    def contains(self, other) -> bool:
        return (other is not self and self.x - GAP <= other.x and self.y - GAP <= other.y
                and other.x + other.cx <= self.x + self.cx + GAP and other.y + other.cy <= self.y + self.cy + GAP)

    def render(self) -> str:
        if self.removed:
            return ""
        if self.moved:
            return XFRM_RE.sub(f'<a:off x="{self.x}" y="{self.y}"/><a:ext cx="{self.cx}" cy="{self.cy}"/>', self.xml, count=1)
        return self.xml

    def runs(self, values: list):
        items = iter(values)

        def swap(m):
            value = next(items, None)
            if value is None or value == "":
                return ""
            start = m.start(1) - m.start(0)
            return m[0][:start] + esc(value) + m[0][m.end(1) - m.start(0):]
        self.xml = RUN_RE.sub(swap, self.xml)
        self.directions(" ".join(v for v in values if v))

    def paragraphs(self, texts: list):
        found = list(PARA_RE.finditer(self.xml))
        if not found or not texts:
            self.removed = True
            return
        model = found[0][0]
        first = TEXT_RE.search(model)
        prefix = re.match(r"^([\u2022\u25aa\u25cf\-*]\s*)", html.unescape(first[1])) if first else None
        built = []
        for text in texts:
            value = (prefix[1] if prefix else "") + text
            built.append(TEXT_RE.sub(lambda m, v=value: m[0][:m.start(1) - m.start(0)] + esc(v) + "</a:t>", model, count=1))
        self.xml = self.xml[:found[0].start()] + "".join(built) + self.xml[found[-1].end():]
        self.directions(" ".join(texts))

    def directions(self, text: str):
        if arabic(text):
            self.xml = self.xml.replace('<a:pPr algn="l"', RTL_PPR).replace("<a:pPr>", RTL_PPR + ">").replace("<a:pPr/>", RTL_PPR + "/>")

    def resize_text(self, size: int):
        self.xml = SIZE_RE.sub(lambda m: m[1] + str(size), self.xml)


class Slide:
    def __init__(self, xml: str):
        self.xml = xml
        self.shapes = [Shape(m) for m in SHAPE_RE.finditer(xml)]
        self.lost = []
        self.columns = []
        self.shown = []
        texts = [s for s in self.shapes if s.text.strip()]
        self.boxes = [s for s in self.shapes if s.kind == "sp" and not s.text.strip()]
        for box in self.boxes:
            box.children = [t for t in texts if box.contains(t)]
        self.cards = sorted((b for b in self.boxes if len(b.children) >= 2 and not any(
            o is not b and len(o.children) >= 2 and o.contains(b) for o in self.boxes)), key=lambda b: (b.y, b.x))
        for card in self.cards:
            card.children = [s for s in self.shapes if card.contains(s)]

    def lose(self, key: str, text: str):
        if text and text.strip():
            self.lost.append((key, " ".join(text.split())))

    def show(self, key: str):
        if key and key not in self.shown:
            self.shown.append(key)

    def find(self, marker: str) -> list:
        return [s for s in self.shapes if marker in s.text and not s.removed]

    def drop_card(self, card):
        for shape in [card] + card.children:
            shape.removed = True

    def reflow(self, cards_kept: list, all_cards: list):
        rows = {}
        for card in all_cards:
            rows.setdefault(card.y, []).append(card)
        arrows = [s for s in self.shapes if s.name.startswith("Right Arrow")]
        for y, row in rows.items():
            kept = [c for c in row if c in cards_kept]
            if not kept or len(kept) == len(row):
                continue
            row.sort(key=lambda c: c.x)
            left, right = row[0].x, row[-1].x + row[-1].cx
            gap = row[1].x - (row[0].x + row[0].cx) if len(row) > 1 else 0
            width = (right - left - gap * (len(kept) - 1)) // len(kept)
            position = left
            row_arrows = sorted((a for a in arrows if row[0].y <= a.y <= row[0].y + row[0].cy), key=lambda a: a.x)
            for index, card in enumerate(kept):
                self.move(card, position, width)
                if index < len(kept) - 1 and index < len(row_arrows):
                    arrow = row_arrows[index]
                    arrow.x, arrow.moved = position + width + (gap - arrow.cx) // 2, True
                position += width + gap
            for arrow in row_arrows[len(kept) - 1:]:
                arrow.removed = True

    def move(self, card, x: int, width: int):
        dx, dw = x - card.x, width - card.cx
        for child in card.children:
            child.x += dx
            child.moved = True
            if child.cx > card.cx / 3:
                child.cx += dw
        card.x, card.cx, card.moved = x, width, True

    def clean(self, placeholder_re):
        for shape in self.shapes:
            text = html.unescape("".join(TEXT_RE.findall(shape.xml)))
            if not shape.removed and shape.kind == "sp" and placeholder_re.search(text.replace(SERVICE_PROVIDER, "")):
                shape.removed = True
        live = [s for s in self.shapes if not s.removed]
        for box in self.boxes:
            if box.removed or not box.children:
                continue
            if all(c.removed for c in box.children) and box.cx * box.cy < BIG_SHARE * self.area():
                box.removed = True
        for shape in self.shapes:
            if shape.name.startswith("Right Arrow") and not shape.removed:
                if not any(c for c in self.cards if not c.removed and c.x > shape.x):
                    shape.removed = True
        return live

    def area(self) -> int:
        right = max((s.x + s.cx for s in self.shapes), default=1)
        bottom = max((s.y + s.cy for s in self.shapes), default=1)
        return right * bottom

    def render(self) -> str:
        out, last = [], 0
        for match, shape in zip(SHAPE_RE.finditer(self.xml), self.shapes):
            out.append(self.xml[last:match.start()])
            out.append(shape.render())
            last = match.end()
        out.append(self.xml[last:])
        return "".join(out)


def set_text(shape, text: str, lines: int = 1, sizes=None, mode: str = "units", bottom: int = 0) -> str:
    text = " ".join((text or "").split())
    if not text:
        shape.removed = True
        return ""
    method = {"units": fit, "whole": whole, "heading": heading_fit}[mode]
    best = None
    for size in sizes or [shape.size]:
        space = max(lines, int(((bottom - shape.y) / EMU_PT - 4) / (size / 100 * 1.2))) if bottom else lines
        value = method(text, shape.cx, size, space, shape.bold)
        if value and (best is None or len(value) > len(best[1])):
            best = (size, value)
    if best is None:
        shape.removed = True
        return ""
    size, value = best
    if size != shape.size:
        shape.resize_text(size)
    if len(shape.texts) > 1:
        shape.runs([value] + [None] * (len(shape.texts) - 1))
    else:
        shape.paragraphs([value])
    return value


def room(shape, bottom: int = None) -> int:
    height = max(shape.cy, (bottom - shape.y - EMU_PT * 6) if bottom else 0)
    return max(1, int(height / EMU_PT / (shape.size / 100 * 1.2)))


def bullets_fit(slide, shape, items: list, bottom: int) -> tuple:
    width = shape.cx - EMU_PT * 18
    height = (bottom - shape.y) / EMU_PT
    line = shape.size / 100 * 1.2
    spacing = 6 if "spcPts" in shape.xml else 0
    kept, used = [], 0.0
    for index, (key, parts, need) in enumerate(items):
        left = int((height - used - spacing) // line)
        count = fit_count(parts, width, shape.size, left) if left >= 1 else 0
        if count < need:
            count = 0
        if count:
            value = joined(parts[:count])
            kept.append(value)
            slide.show(key)
            used += lines_needed(value, width, shape.size) * line + spacing
        if count < len(parts):
            slide.lose(key, joined(parts[count:]))
            for later, rest, _ in items[index + 1:]:
                slide.lose(later, joined(rest))
            break
    return kept, used, height


def header(slide: Slide, ctx: dict, plan: dict, lead: str, takeaway: tuple):
    for shape in sorted(slide.shapes, key=lambda s: not s.text.startswith("[Label]")):
        if shape.removed:
            continue
        text = shape.text
        if text == SERVICE_PROVIDER:
            set_text(shape, ctx["provider"], 1, None, "heading")
        elif text in ("[Client]", "[CLIENT NAME]"):
            set_text(shape, ctx["client"], 1, None, "heading")
        elif text == "[SECTION KICKER]":
            set_text(shape, section_label([k for k in plan["used"] if k in slide.shown] or plan["used"]).upper(), 1, None, "whole")
        elif "[Message headline]" in text:
            set_text(shape, plan["title"], 1, [shape.size, int(shape.size * 0.85), int(shape.size * 0.7)], "heading")
        elif text.startswith("[One supporting sentence"):
            set_text(shape, lead, 1, None, "whole")
        elif text.startswith("[Project]"):
            set_text(shape, f"{ctx['project']}   /   {plan['title']}", 1, None, "heading")
        elif text == "[AUDIENCE]":
            set_text(shape, ctx["audience"].upper(), 1, None, "whole")
        elif text.startswith("[Label]"):
            label, value, key = takeaway
            room_left = shape.cx - EMU_PT * width_of(shape.size, True) * (len(label) + 4)
            shown = whole(value, int(room_left), shape.size, 1)
            if shown:
                shape.runs([label, "    " + shown])
                slide.show(key)
            else:
                shape.removed = True
                if key:
                    slide.lose(key, value)
        elif shape.name in ("Page number", "Page"):
            shape.runs([str(ctx["number"])])


def ranked(table: dict, skip_low: bool) -> list:
    header = table["header"] + [""] * 40
    filled = filled_columns(table)
    forced = [i for i in filled if i and any(i < len(r["cells"]) and OPEN_CELL_RE.match(r["cells"][i]) for r in table["rows"])]
    rest = sorted((i for i in filled if i and i not in forced and not (skip_low and score(header[i]) == 0)),
                  key=lambda i: (-score(header[i]), i))
    return forced + rest


def with_label(label: str, cell: str) -> str:
    label = " ".join(label.replace("*", "").split())
    if not label or len(label) > 30 or (score(label) < 2 and len(cell.split()) >= 5 and SENTENCE_START_RE.match(cell)):
        return cell
    return f"{label}: {cell}"


def card_rows(table: dict, limit: int) -> tuple:
    entries, shown_columns = [], {0}
    order = ranked(table, True)
    for row in table["rows"]:
        cells = row["cells"] + [""] * 40
        match = ID_CELL_RE.match(cells[0])
        head_col = 1 if match and not match[2] and len(row["cells"]) > 1 else 0
        body_cols = sorted([i for i in order if i != head_col][:limit])
        if (row["open"] | row["priced"]) & {0, head_col, *body_cols}:
            continue
        tag, head = (match[1], match[2] or cells[1]) if match else (table["key"], cells[0])
        header = table["header"] + [""] * 40
        body = [with_label(header[i], cells[i]) for i in body_cols if cells[i].strip(" -.")]
        shown_columns.update(body_cols + [head_col])
        entries.append({"key": table["key"], "tag": tag, "head": head, "body": body, "locked": locked(row)})
    return entries, shown_columns


def lead_and_rest(content: dict, shape=None, skip=()) -> tuple:
    said = [(key, s) for key, _, sentences_of in content["paras"] for s in sentences_of]
    first = next((pair for pair in said if pair[1] not in skip and not dangling(pair[1])), None)
    if first and (shape is None or fits(first[1], shape.cx, shape.size, 1)):
        return first[1], [pair for pair in said if pair is not first]
    return "", said


def below(shape, card) -> int:
    lower = [s.y for s in card.children if s.y > shape.y + EMU_PT * 4 and s.text.strip() and not s.removed
             and s.x < shape.x + shape.cx and shape.x < s.x + s.cx]
    return min(lower + [card.y + card.cy])


def card_share(kept: list, cards: list) -> float:
    if not cards:
        return 0.0
    left, top = min(c.x for c in cards), min(c.y for c in cards)
    area = (max(c.x + c.cx for c in cards) - left) * (max(c.y + c.cy for c in cards) - top)
    return sum(c.cx * c.cy for c in kept) / area if area else 0.0


def fill_cards(slide: Slide, entries: list, kind: str, keys: list) -> tuple:
    cards = [c for c in slide.cards if any(kind in s.text for s in c.children)]
    kept = cards[:len(entries)]
    for card in cards[len(entries):]:
        slide.drop_card(card)
    slide.reflow(kept, cards)
    failed = []
    for index, (card, entry) in enumerate(zip(kept, entries), 1):
        own = entry["tag"] not in keys
        ok, lost = True, []
        for shape in card.children:
            if shape.text == "[SECTIONS OR MILESTONE]" and not own:
                shape.removed = True
        for shape in card.children:
            if shape.removed:
                continue
            bottom = below(shape, card)
            text = shape.text
            if text in ("[Card heading]", "[Step]", "[Capability or item]"):
                lines = {"[Step]": 3, "[Card heading]": 2}.get(text, 1)
                shown = set_text(shape, entry["head"], lines, [shape.size, int(shape.size * 0.85), int(shape.size * 0.74)], "heading",
                                 below(shape, card) if text == "[Card heading]" else 0)
                ok = ok and bool(shown)
                if shown and remainder(entry["head"], shown):
                    lost.append(remainder(entry["head"], shown))
            elif text.startswith("[ID or section]") or text.startswith("[What happens") or text.startswith("[What it gives"):
                prefix = entry["tag"] if own and text.startswith("[ID or section]") else ""
                width = shape.cx - EMU_PT * width_of(shape.size, True) * (len(prefix) + 2) if prefix else shape.cx
                parts = cell_parts(entry["body"])
                count = fit_count(parts, width, shape.size, room(shape, bottom))
                if entry["locked"] and count < len(parts):
                    ok = False
                lost += entry["body"][count:]
                tail = joined(parts[:count])
                if not prefix and not tail:
                    shape.removed = True
                elif text.startswith("[ID or section]"):
                    shape.runs([prefix, "  " + tail if tail else None] if len(shape.texts) > 1 else [f"{prefix}  {tail}".strip()])
                else:
                    shape.paragraphs([tail])
            elif text in ("[SECTIONS OR MILESTONE]", "[ID]"):
                fits_tag = own and lines_needed(entry["tag"], shape.cx, shape.size, True) <= 1
                set_text(shape, entry["tag"].upper() if fits_tag else str(index), 2 if text == "[SECTIONS OR MILESTONE]" else 1, None, "whole")
        if ok:
            for value in lost:
                slide.lose(entry["key"], value)
            slide.show(entry["key"])
        else:
            failed.append(entry)
    return failed, card_share(kept, cards)


def row_items(table: dict, slide) -> list:
    items = []
    order = ranked(table, True)
    for row in table["rows"]:
        cells = row["cells"] + [""] * 40
        chosen = sorted(order[:BODY_CELLS])
        if (row["open"] | row["priced"]) & {0, *chosen}:
            continue
        header = table["header"] + [""] * 40
        parts = [(cells[0], ": ")] + cell_parts([with_label(header[i], cells[i]) for i in chosen if cells[i].strip(" -.")])
        need = len(parts) if locked(row) else min(2, len(parts))
        items.append((table["key"], parts, need))
    slide.columns.append((table, {0, *order[:BODY_CELLS]}))
    return items


def column_groups(content: dict, count: int, exclude: set, slide) -> list:
    tables = content["tables"]
    if len(tables) >= 2 and count >= 2:
        groups = []
        titles = [t["title"] for t in tables[:count]]
        for position, table in enumerate(tables[:count]):
            heading = (table["caption"] or (("In scope", "Out of scope")[position] if table["key"] == "5.2" else "")
                       or (table["title"] if titles.count(table["title"]) == 1 else table["header"][0]))
            groups.append((heading, [table["key"]], row_items(table, slide)))
        for table in tables[count:]:
            for row in table["rows"]:
                slide.lose(table["key"], " | ".join(row["cells"]))
        for key, _, said in content["paras"]:
            for sentence in said:
                if sentence not in exclude:
                    slide.lose(key, sentence)
        return groups
    order, by_key = [], {}
    for key, title, said in content["paras"]:
        found, previous = by_key.setdefault(key, (title, []))[1], None
        for sentence in said:
            if sentence in exclude:
                previous = None
                continue
            if dangling(sentence) and (previous is None or content.get("after", {}).get(sentence) != previous):
                slide.lose(key, sentence)
                continue
            found.append((key, units(sentence), 1))
            previous = sentence
        order.append(key)
    for table in tables:
        by_key.setdefault(table["key"], (table["caption"] or table["title"], []))[1].extend(row_items(table, slide))
        order.append(table["key"])
    keys = [k for k in dict.fromkeys(order) if by_key[k][1]]
    groups = [(by_key[k][0], [k], list(by_key[k][1])) for k in keys[:count]]
    for key in keys[count:]:
        groups[-1][1].append(key)
        groups[-1][2].extend(by_key[key][1])
    return groups


def fill_columns(slide: Slide, groups: list) -> tuple:
    cards = [c for c in slide.cards if any("[Column heading]" in s.text for s in c.children)]
    kept = cards[:len(groups)]
    for card in cards[len(groups):]:
        slide.drop_card(card)
    slide.reflow(kept, cards)
    points, used, capacity = 0, 0.0, 0.0
    for card, (heading, keys, items) in zip(kept, groups):
        bottom = card.y + card.cy - EMU_PT * 12
        before = list(slide.shown)
        slide.shown = []
        for shape in card.children:
            if "[Point]" in shape.text:
                shown, filled, height = bullets_fit(slide, shape, items, bottom)
                shape.paragraphs(shown)
                points += len(shown)
                used += filled
                capacity += height
        column_keys = [k for k in keys if k in slide.shown]
        slide.shown = before
        for key in column_keys:
            slide.show(key)
        for shape in card.children:
            if shape.text == "[Column heading]":
                set_text(shape, heading, 1, [shape.size, int(shape.size * 0.85)], "heading")
            elif shape.text == "[PROPOSAL SECTIONS]":
                set_text(shape, section_label(column_keys or keys).upper(), 1, None, "whole")
    return points, used / capacity if capacity else 0.0


def lift_columns(slide: Slide):
    figures = [c for c in slide.cards if any("[00]" in s.text for s in c.children)]
    columns = [c for c in slide.cards if any("[Column heading]" in s.text for s in c.children)]
    if not figures or not columns:
        return
    shift = columns[0].y - figures[0].y
    for card in columns:
        for shape in [card] + card.children:
            shape.y -= shift
            shape.moved = True
            if shape is card or "[Point]" in shape.text:
                shape.cy += shift


def figure_label(sentence: str, match) -> str:
    label = PROPOSED_RE.search(re.split(r"[;|]", sentence[match.end():])[0])
    if not label:
        return ""
    return label[0] if len(label[0]) <= 24 and not re.search(r"\d", label[0]) else "(proposed)"


def figure_candidates(content: dict, lead: str) -> list:
    found = []
    for key, _, said in content["paras"]:
        for sentence in said:
            if sentence == lead or dangling(sentence):
                continue
            match = next((m for m in FIGURE_RE.finditer(sentence) if not m[3]), None)
            if match:
                found.append((key, sentence, match, figure_label(sentence, match), figure_key(match)))
    return found


def pick_figures(found: list, count: int, fitting) -> list:
    chosen, names = [], set()
    for item in found:
        if len(chosen) < count and item[4] not in names and fitting(item[1]):
            chosen.append(item)
            names.add(item[4])
    return chosen


def fill_figures(slide: Slide, content: dict, lead: str) -> list:
    cards = [c for c in slide.cards if any("[00]" in s.text for s in c.children)]
    meaning = next((s for c in cards[:1] for s in c.children if s.text.startswith("[What the figure means")), None)
    candidates = figure_candidates(content, lead)
    found = []
    if meaning is not None:
        row = sorted((c for c in cards if c.y == cards[0].y), key=lambda c: c.x)
        gap = row[1].x - (row[0].x + row[0].cx) if len(row) > 1 else 0
        lines = room(meaning, cards[0].y + cards[0].cy)
        for count in range(min(len(cards), len({f[4] for f in candidates})), 0, -1):
            card_width = (row[-1].x + row[-1].cx - row[0].x - gap * (count - 1)) // count
            width = meaning.cx + card_width - cards[0].cx
            found = pick_figures(candidates, count, lambda text: fits(text, width, meaning.size, lines))
            if len(found) == count:
                break
    if not found:
        lift_columns(slide)
    for card in cards[len(found):]:
        slide.drop_card(card)
    slide.reflow(cards[:len(found)], cards)
    for card, (key, sentence, match, label, _) in zip(cards, found):
        unit = " ".join(match[0][len(match[1]):].split())
        for shape in card.children:
            if "[00]" in shape.text:
                shape.runs([match[1], " " + unit + (" " + label if label else "")])
            elif shape.text.startswith("[What the figure means"):
                set_text(shape, sentence, room(shape, card.y + card.cy), None, "whole")
    return found


def widths_for(total: int, count: int) -> list:
    first = int(total * (0.28 if count <= 3 else 0.22))
    return [first] + [(total - first) // (count - 1)] * (count - 1)


def table_fit(frame, rows: list, widths: list):
    if not rows:
        return None
    row_h = min(1097280, (frame.cy - HEAD_H) // len(rows))
    for size in (1700, 1500, 1400, 1300):
        lines = max(1, int((row_h - 45720) / EMU_PT / (size / 100 * 1.2)))
        if all(not c or fits(c, w - MARGINS, size, lines, i == 0) for row in rows for i, (c, w) in enumerate(zip(row, widths))):
            return size, row_h
    return None


def page_rows(frame, rows: list, widths: list) -> tuple:
    alone = [r for r in rows if table_fit(frame, [r[1]], widths)]
    lost = [r for r in rows if r not in alone]
    pages, rest = [], alone
    for page in range(2):
        if not rest:
            break
        take = min(MAX_ROWS, len(rest) if page or len(rest) <= MAX_ROWS else (len(rest) + 1) // 2)
        while take > 1 and not table_fit(frame, [r[1] for r in rest[:take]], widths):
            take -= 1
        pages.append(rest[:take])
        rest = rest[take:]
    return pages, lost + rest


def table_xml(shape, header: list, body: list, widths: list) -> str:
    xml = shape.xml
    rows = re.findall(r"<a:tr\b.*?</a:tr>", xml, re.S)
    cells = [re.findall(r"<a:tc\b.*?</a:tc>", row, re.S) for row in rows]
    head_cell, label_cells, value_cells = cells[0][0], [c[0] for c in cells[1:3]], [c[1] for c in cells[1:3]]
    chosen, row_h = table_fit(shape, body, widths)

    def cell(model, text, size):
        out = TEXT_RE.sub(lambda m: m[0][:m.start(1) - m.start(0)] + esc(text) + "</a:t>", model, count=1)
        out = SIZE_RE.sub(lambda m: m[1] + str(size), out)
        return out.replace("<a:pPr>", RTL_PPR + ">") if arabic(text) else out

    grid = "".join(f'<a:gridCol w="{w}"/>' for w in widths)
    out_rows = [f'<a:tr h="{HEAD_H}">' + "".join(cell(head_cell, text.upper(), 1400) for text in header) + "</a:tr>"]
    for n, row in enumerate(body):
        built = [cell(label_cells[n % len(label_cells)] if i == 0 else value_cells[n % len(value_cells)], text, chosen)
                 for i, text in enumerate(row)]
        out_rows.append(f'<a:tr h="{row_h}">' + "".join(built) + "</a:tr>")
    start = xml.index("<a:tblGrid>")
    end = xml.index("</a:tbl>")
    shape.cy = HEAD_H + row_h * len(body)
    shape.moved = True
    return xml[:start] + f"<a:tblGrid>{grid}</a:tblGrid>" + "".join(out_rows) + xml[end:]


def column_names(table: dict, shown: set) -> list:
    header = table["header"] + [""] * 40
    return [header[i] or f"column {i + 1}" for i in filled_columns(table) if i not in shown]


def source_rows(table: dict) -> int:
    return len(table["rows"]) + table["more"]


def table_plan(xml: str, content: dict) -> dict:
    table = content["tables"][0]
    frame = next(s for s in Slide(xml).shapes if s.kind == "graphicFrame" and "<a:tbl>" in s.xml)
    cols = sorted([0] + ranked(table, False)[:3])
    widths = widths_for(frame.cx, max(2, len(cols)))
    candidates = []
    for row in table["rows"]:
        if not any(i in row["open"] or i in row["priced"] for i in cols):
            cells = row["cells"] + [""] * 40
            candidates.append((row, [cells[i] for i in cols] + ([""] if len(cols) < 2 else [])))
    pages, lost = page_rows(frame, candidates, widths)
    shown = sum(len(p) for p in pages)
    total = source_rows(table)
    filled = filled_columns(table)
    verdict = ""
    if shown < 2 or shown * 2 < total:
        verdict = f"shows {shown} of {total} rows of the {table['key']} table"
    elif len(cols) * 2 < len(filled):
        verdict = f"shows {len(cols)} of {len(filled)} columns of the {table['key']} table"
    header = [(table["header"] + [""] * 40)[i] for i in cols] + ([""] if len(cols) < 2 else [])
    return {"table": table, "cols": cols, "widths": widths, "header": header, "pages": pages, "lost": lost,
            "verdict": verdict, "shown": shown}


def build_default(xml: str, pattern: str, plan: dict, content: dict, ctx: dict, placeholder_re) -> list:
    if pattern == "table":
        layout = table_plan(xml, content)
        if layout["verdict"]:
            return [(None, "", [], [], layout["verdict"])]
        results = []
        for index, rows in enumerate(layout["pages"]):
            slide, remark, _, verdict = compose(xml, pattern, plan, content, dict(ctx, number=ctx["number"] + index), placeholder_re,
                                                [], dict(layout, index=index, rows=rows))
            results.append((slide.render(), remark, slide.lost, slide.columns, verdict))
        return results
    skip = []
    while True:
        slide, remark, failed, verdict = compose(xml, pattern, plan, content, ctx, placeholder_re, skip, None)
        if not failed:
            break
        skip += failed
    return [(slide.render(), remark, slide.lost, slide.columns, verdict)]


def compose(xml: str, pattern: str, plan: dict, content: dict, ctx: dict, placeholder_re, skip: list, page) -> tuple:
    slide = Slide(xml)
    subtitle = next((s for s in slide.shapes if s.text.startswith("[One supporting sentence")), None)
    first = page is None or page["index"] == 0
    taken = {f[1] for f in figure_candidates(content, "")[:3]} if pattern == "key-figures" else set()
    lead, rest = lead_and_rest(content, subtitle, taken)
    if not first:
        lead, rest = "", []
    if lead:
        slide.show(next(k for k, _, said in content["paras"] if lead in said))
    used = [k for k, _ in content["titles"]]
    title = plan["name"] + ("" if first else " (continued)")
    plan = dict(plan, used=used, title=title)
    remark, failed, verdict = "", [], ""
    exclude = {lead}
    takeaway_used = False
    if pattern == "cover":
        cover(slide, content, ctx)
    elif pattern in CARD_LIMITS:
        limit = CARD_LIMITS[pattern]
        entries, shown_columns, total = [], set(), 0
        for table in content["tables"]:
            rows, columns = card_rows(table, BODY_CELLS)
            entries += rows
            shown_columns = columns
            total += source_rows(table)
            slide.columns.append((table, columns))
        entries = [e for e in entries if e not in skip]
        for entry in skip:
            slide.lose(entry["key"], joined([(entry["head"], ": ")] + [(c, "; ") for c in entry["body"]]))
        for entry in entries[limit:]:
            slide.lose(entry["key"], joined([(entry["head"], ": ")] + [(c, "; ") for c in entry["body"]]))
        shown = entries[:limit]
        failed, use = fill_cards(slide, shown, CARD_MARKERS[pattern], used)
        if len(shown) < 2 or len(shown) * 2 < total:
            verdict = f"shows {len(shown)} of {total} rows"
        elif use < MIN_USE:
            verdict = f"fills {round(use * 100)}% of its body with {len(shown)} card(s)"
    elif pattern == "table":
        frame = next(s for s in slide.shapes if s.kind == "graphicFrame" and "<a:tbl>" in s.xml)
        frame.xml = table_xml(frame, page["header"], [r[1] for r in page["rows"]], page["widths"])
        if page["rows"]:
            slide.show(page["table"]["key"])
        if first:
            for row, cells in page["lost"]:
                slide.lose(page["table"]["key"], joined([(c, "; ") for c in row["cells"] if c]))
            slide.columns.append((page["table"], set(page["cols"])))
            for table in content["tables"][1:]:
                for row in table["rows"]:
                    slide.lose(table["key"], joined([(c, "; ") for c in row["cells"] if c]))
    elif pattern == "key-figures":
        found = fill_figures(slide, content, lead)
        exclude |= {f[1] for f in found}
        for item in found:
            slide.show(item[0])
        points, use = fill_columns(slide, column_groups(content, 2, exclude, slide))
        takeaway_used = True
        if not found and (points < 2 or use < MIN_USE):
            verdict = f"fills {round(use * 100)}% of its body with {points} point(s)"
    elif pattern == "two-columns":
        points, use = fill_columns(slide, column_groups(content, 2, exclude, slide))
        takeaway_used = True
        if points < 2 or use < MIN_USE:
            verdict = f"fills {round(use * 100)}% of its body with {points} point(s)"
    if pattern != "cover":
        cut = any(source_rows(t) > len(t["rows"]) for t in content["tables"]) or bool(content["cut"])
        key_point = next(((k, s) for k, s in rest if s not in exclude and not CONNECTIVE_RE.match(s) and not dangling(s)), None) if not takeaway_used else None
        key_point = key_point if pattern in CARD_LIMITS | {"table": 0} else None
        if key_point:
            exclude.add(key_point[1])
        if not takeaway_used and first:
            for key, sentence in rest:
                if sentence not in exclude:
                    slide.lose(key, sentence)
        for key, text in content["cut"] if first else []:
            slide.lose(key, text)
        partial = cut or bool(slide.lost) or any(column_names(t, c) for t, c in slide.columns) or not set(used) <= set(slide.shown)
        if key_point:
            takeaway = ("Key point", key_point[1], key_point[0])
        else:
            keys = used if partial else [k for k in used if k in slide.shown] or used
            takeaway = ("Details", f"{'Full detail in ' + section_label(keys).lower() if partial else section_label(keys)} of the proposal", "")
        header(slide, ctx, plan, lead, takeaway)
    slide.clean(placeholder_re)
    if slide.lost or any(column_names(t, c) for t, c in slide.columns):
        remark = "The slide shows part of the cited sections; the full text is in the proposal."
    return slide, remark, failed, verdict


def cover_values(content: dict, ctx: dict) -> dict:
    values = {"provider": "", "date": "", "reference": ctx.get("tender_ref", ""), "outcome": ctx.get("outcome", "")}
    for table in content["tables"]:
        for row in table["rows"]:
            cells = row["cells"]
            if len(cells) < 2 or 1 in row["open"] or 1 in row["priced"]:
                continue
            field, value = cells[0].lower(), cells[1]
            if re.search(r"\bbidder\b|\bservice provider\b|\bsubmitted by\b|\bprepared by\b|\bcompany\b", field) and not values["provider"]:
                values["provider"] = value
            elif re.search(r"\bdate\b", field) and not values["date"] and re.search(r"\d", value):
                values["date"] = value
            elif re.search(r"\breference\b|\btender\b", field) and re.search(r"\d", value):
                values["reference"] = value
    for _, _, said in content["paras"]:
        match = re.match(r"^\s*(?:Bidder|Service provider|Submitted by|Prepared by)\s*:\s*([^,.;]+)", " ".join(said), re.I)
        if match and not values["provider"]:
            values["provider"] = match[1].strip()
    return values


def cover(slide: Slide, content: dict, ctx: dict):
    values = cover_values(content, ctx)
    labels = {}
    for shape in slide.shapes:
        if shape.text in ("PREPARED BY", "VERSION", "DATE"):
            labels[shape.x] = shape
    for shape in slide.shapes:
        text = shape.text
        value = None
        if text == SERVICE_PROVIDER:
            value = ctx["provider"]
        elif text == "[CLIENT NAME]":
            value = ctx["client"]
        elif text == "[v0.1]":
            value = ctx["baseline"]
        elif text == "[YYYY-MM-DD]":
            value = values["date"]
        elif text.startswith("[Tender, SoW"):
            set_text(shape, values["reference"], 2, None, "whole")
            continue
        elif text.startswith("[One sentence on the outcome"):
            set_text(shape, values["outcome"], room(shape), None, "units")
            continue
        elif "[Project name]" in text:
            title = f"{ctx['audience'].capitalize()} proposal"
            for size in (shape.size, int(shape.size * 0.85), int(shape.size * 0.7), int(shape.size * 0.55)):
                lines = lines_needed(ctx["project"], shape.cx, size, True) + 1
                if lines * size / 100 * 1.2 * EMU_PT <= shape.cy or size < shape.size * 0.6:
                    break
            shape.resize_text(size)
            lines = max(1, int(shape.cy / EMU_PT / (size / 100 * 1.2)) - 1)
            shape.runs([heading_fit(ctx["project"], shape.cx, size, lines, True) or ctx["project"], title])
            continue
        else:
            continue
        shown = set_text(shape, value, 1, None, "heading")
        if not shown and shape.x in labels:
            labels[shape.x].removed = True


def notes_xml(text_lines: list, master: str) -> str:
    image = re.search(r'<p:ph type="sldImg"(?:[^>]*?\bidx="(\d+)")?', master)
    body = re.search(r'<p:ph type="body"(?:[^>]*?\bidx="(\d+)")?', master)
    image_idx = f' idx="{image[1]}"' if image and image[1] else ""
    body_idx = f' idx="{body[1]}"' if body and body[1] else ' idx="1"'
    paras = "".join(paragraph(t) for t in text_lines)
    return ('<?xml version="1.0" encoding="UTF-8" standalone="yes"?>\n'
            f'<p:notes {NS}><p:cSld><p:spTree><p:nvGrpSpPr><p:cNvPr id="1" name=""/><p:cNvGrpSpPr/><p:nvPr/></p:nvGrpSpPr>'
            '<p:grpSpPr><a:xfrm><a:off x="0" y="0"/><a:ext cx="0" cy="0"/><a:chOff x="0" y="0"/><a:chExt cx="0" cy="0"/></a:xfrm></p:grpSpPr>'
            '<p:sp><p:nvSpPr><p:cNvPr id="2" name="Slide Image Placeholder 1"/><p:cNvSpPr><a:spLocks noGrp="1" noRot="1" noChangeAspect="1"/>'
            f'</p:cNvSpPr><p:nvPr><p:ph type="sldImg"{image_idx}/></p:nvPr></p:nvSpPr><p:spPr/></p:sp>'
            '<p:sp><p:nvSpPr><p:cNvPr id="3" name="Notes Placeholder 2"/><p:cNvSpPr><a:spLocks noGrp="1"/></p:cNvSpPr>'
            f'<p:nvPr><p:ph type="body"{body_idx}/></p:nvPr></p:nvSpPr><p:spPr/><p:txBody><a:bodyPr/><a:lstStyle/>{paras}</p:txBody></p:sp>'
            '</p:spTree></p:cSld><p:clrMapOvr><a:masterClrMapping/></p:clrMapOvr></p:notes>')


def layout_slide(layout: str, plan: dict, content: dict, ctx: dict, size: tuple, look: tuple = ("", ""), lost=None) -> str:
    background, color = look
    holders = []
    for sp in re.findall(r"<p:sp\b.*?</p:sp>", layout, re.S):
        ph = re.search(r"<p:ph\b([^>]*)/?>", sp)
        if not ph:
            continue
        kind = re.search(r'\btype="(\w+)"', ph[1])
        idx = re.search(r'\bidx="(\d+)"', ph[1])
        box = XFRM_RE.search(sp)
        holders.append((kind[1] if kind else "obj", idx[1] if idx else None, box))
    title = next((h for h in holders if h[0] in ("title", "ctrTitle")), None)
    body = next((h for h in holders if h[0] in ("obj", "body", "subTitle") and h[1]), None)
    lead, rest = lead_and_rest(content)
    if plan["pattern"] == "cover":
        values = cover_values(content, ctx)
        heading = ctx["project"]
        items = [(None, [(v, " ")]) for v in (f"{ctx['audience'].capitalize()} proposal", ctx["client"],
                                               " ".join(v for v in (ctx["baseline"], values["date"]) if v), values["reference"]) if v]
    else:
        heading = plan["name"]
        items = [(None, units(lead))] if lead else []
        for table in content["tables"]:
            for entry in card_rows(table, BODY_CELLS)[0]:
                items.append((entry["key"], [(entry["head"], ": ")] + cell_parts(entry["body"])))
        previous = lead if len(items) == (1 if lead else 0) else None
        for key, sentence in rest:
            if dangling(sentence) and content.get("after", {}).get(sentence) != previous:
                if lost is not None:
                    lost.append((key, sentence))
                continue
            items.append((key, units(sentence)))
            previous = sentence
    width = int(body[2][3]) if body and body[2] else int(size[0] * 0.84)
    points = 2000 if body else max(1800, round(2000 * size[0] / 12192000, -2))
    shown = []
    for index, (key, parts) in enumerate(items):
        count = fit_count(parts, width, points, 2) if len(shown) < 6 else 0
        if count:
            shown.append(joined(parts[:count]))
        if count < len(parts) and lost is not None:
            lost.append((key or (plan["keys"][0] if plan["keys"] else ""), joined(parts[count:])))
    shapes, next_id = [], 2
    for holder, texts, name, fallback in ((title, [heading], "Title", (0.08, 0.06, 0.84, 0.14)),
                                          (body, shown, "Content", (0.08, 0.24, 0.84, 0.66))):
        paras = "".join(paragraph(t, "" if holder else color, 0 if holder or name == "Title" else points) for t in texts) or '<a:p><a:endParaRPr lang="en-US"/></a:p>'
        if holder:
            attrs = (f' type="{holder[0]}"' if holder[0] != "obj" else "") + (f' idx="{holder[1]}"' if holder[1] else "")
            shapes.append(f'<p:sp><p:nvSpPr><p:cNvPr id="{next_id}" name="{name} {next_id - 1}"/><p:cNvSpPr><a:spLocks noGrp="1"/>'
                          f'</p:cNvSpPr><p:nvPr><p:ph{attrs}/></p:nvPr></p:nvSpPr><p:spPr/><p:txBody><a:bodyPr><a:normAutofit/></a:bodyPr>'
                          f'<a:lstStyle/>{paras}</p:txBody></p:sp>')
        else:
            x, y, w, h = (int(f * size[i % 2]) for i, f in enumerate(fallback))
            shapes.append(f'<p:sp><p:nvSpPr><p:cNvPr id="{next_id}" name="{name} {next_id - 1}"/><p:cNvSpPr txBox="1"/><p:nvPr/>'
                          f'</p:nvSpPr><p:spPr><a:xfrm><a:off x="{x}" y="{y}"/><a:ext cx="{w}" cy="{h}"/></a:xfrm><a:prstGeom prst="rect">'
                          f'<a:avLst/></a:prstGeom><a:noFill/></p:spPr><p:txBody><a:bodyPr wrap="square"><a:normAutofit/></a:bodyPr>'
                          f'<a:lstStyle/>{paras}</p:txBody></p:sp>')
        next_id += 1
    return ('<?xml version="1.0" encoding="UTF-8" standalone="yes"?>\n'
            f'<p:sld {NS}><p:cSld>{background}<p:spTree><p:nvGrpSpPr><p:cNvPr id="1" name=""/><p:cNvGrpSpPr/><p:nvPr/></p:nvGrpSpPr>'
            '<p:grpSpPr><a:xfrm><a:off x="0" y="0"/><a:ext cx="0" cy="0"/><a:chOff x="0" y="0"/><a:chExt cx="0" cy="0"/></a:xfrm></p:grpSpPr>'
            + "".join(shapes) + '</p:spTree></p:cSld><p:clrMapOvr><a:masterClrMapping/></p:clrMapOvr></p:sld>')


def relationships(xml: str) -> list:
    found = []
    for rel in re.findall(r"<Relationship\b[^>]*/>", xml):
        attrs = dict(re.findall(r'(\w+)="([^"]*)"', rel))
        found.append(attrs)
    return found


def rels_xml(items: list) -> str:
    body = "".join(f'<Relationship Id="{r["Id"]}" Type="{r["Type"]}" Target="{html.escape(r["Target"])}"'
                   + (f' TargetMode="{r["TargetMode"]}"' if r.get("TargetMode") else "") + "/>" for r in items)
    return f'<?xml version="1.0" encoding="UTF-8" standalone="yes"?>\n<Relationships xmlns="{PKG}">{body}</Relationships>'


def rels_path(part: str) -> str:
    folder, name = posixpath.split(part)
    return posixpath.join(folder, "_rels", name + ".rels")


def resolve(part: str, target: str) -> str:
    if target.startswith("/"):
        return target.lstrip("/")
    return posixpath.normpath(posixpath.join(posixpath.dirname(part), html.unescape(target)))


def reachable(parts: dict) -> set:
    keep, queue = set(), [""]
    while queue:
        part = queue.pop()
        path = "_rels/.rels" if part == "" else rels_path(part)
        if part:
            keep.add(part)
        if path not in parts:
            continue
        keep.add(path)
        for rel in relationships(parts[path].decode("utf-8")):
            if rel.get("TargetMode") == "External":
                continue
            target = resolve(part or "/", rel["Target"]) if part else rel["Target"].lstrip("/")
            if target in parts and target not in keep:
                queue.append(target)
    return keep


def kind_of(rel: dict) -> str:
    return rel["Type"].rsplit("/", 1)[-1]


def core_xml() -> str:
    now = datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")
    return ('<?xml version="1.0" encoding="UTF-8" standalone="yes"?>\n'
            '<cp:coreProperties xmlns:cp="http://schemas.openxmlformats.org/package/2006/metadata/core-properties" '
            'xmlns:dc="http://purl.org/dc/elements/1.1/" xmlns:dcterms="http://purl.org/dc/terms/" '
            'xmlns:dcmitype="http://purl.org/dc/dcmitype/" xmlns:xsi="http://www.w3.org/2001/XMLSchema-instance">'
            '<dc:title></dc:title><dc:creator></dc:creator><cp:lastModifiedBy></cp:lastModifiedBy><cp:revision>1</cp:revision>'
            f'<dcterms:created xsi:type="dcterms:W3CDTF">{now}</dcterms:created>'
            f'<dcterms:modified xsi:type="dcterms:W3CDTF">{now}</dcterms:modified></cp:coreProperties>')


def app_xml(slides: int, notes: int) -> str:
    return ('<?xml version="1.0" encoding="UTF-8" standalone="yes"?>\n'
            '<Properties xmlns="http://schemas.openxmlformats.org/officeDocument/2006/extended-properties" '
            'xmlns:vt="http://schemas.openxmlformats.org/officeDocument/2006/docPropsVTypes">'
            f'<Application>Microsoft Office PowerPoint</Application><Slides>{slides}</Slides><Notes>{notes}</Notes>'
            '<Company></Company></Properties>')


def assemble(parts: dict, slides: list) -> dict:
    root_rels = [r for r in relationships(parts["_rels/.rels"].decode("utf-8")) if kind_of(r) not in DROPPED_RELS]
    parts["_rels/.rels"] = rels_xml(root_rels).encode("utf-8")
    main = next(r["Target"].lstrip("/") for r in root_rels if kind_of(r) == "officeDocument")
    pres_rels_path = rels_path(main)
    pres_rels = [r for r in relationships(parts[pres_rels_path].decode("utf-8")) if kind_of(r) not in DROPPED_RELS]
    notes_master = next((resolve(main, r["Target"]) for r in pres_rels if kind_of(r) == "notesMaster"), None)
    parts[pres_rels_path] = rels_xml(pres_rels).encode("utf-8")
    keep = reachable(parts)
    parts = {name: data for name, data in parts.items() if name in keep or name == "[Content_Types].xml"}
    folder = posixpath.dirname(main)
    used = {int(n) for r in pres_rels for n in re.findall(r"^rId(\d+)$", r["Id"])}
    next_rel = max(used, default=0) + 1
    ids, added = [], []
    for number, (slide, layout, notes) in enumerate(slides, 1):
        name = posixpath.join(folder, "slides", f"slide{number}.xml")
        links = [{"Id": "rId1", "Type": f"{REL}/slideLayout", "Target": relative(layout, posixpath.dirname(name))}]
        if notes is not None and notes_master:
            note = posixpath.join(folder, "notesSlides", f"notesSlide{number}.xml")
            links.append({"Id": "rId2", "Type": f"{REL}/notesSlide", "Target": relative(note, posixpath.dirname(name))})
            parts[note] = notes_xml(notes, parts[notes_master].decode("utf-8")).encode("utf-8")
            parts[rels_path(note)] = rels_xml([
                {"Id": "rId1", "Type": f"{REL}/notesMaster", "Target": relative(notes_master, posixpath.dirname(note))},
                {"Id": "rId2", "Type": f"{REL}/slide", "Target": relative(name, posixpath.dirname(note))}]).encode("utf-8")
            added.append((note, NOTES_CT))
        parts[name] = slide.encode("utf-8")
        parts[rels_path(name)] = rels_xml(links).encode("utf-8")
        added.append((name, SLIDE_CT))
        rid = f"rId{next_rel}"
        next_rel += 1
        pres_rels.append({"Id": rid, "Type": f"{REL}/slide", "Target": relative(name, folder)})
        ids.append(f'<p:sldId id="{255 + number}" r:id="{rid}"/>')
    parts[pres_rels_path] = rels_xml(pres_rels).encode("utf-8")
    pres = parts[main].decode("utf-8")
    block = "<p:sldIdLst>" + "".join(ids) + "</p:sldIdLst>"
    if re.search(r"<p:sldIdLst\s*/>|<p:sldIdLst>.*?</p:sldIdLst>", pres, re.S):
        pres = re.sub(r"<p:sldIdLst\s*/>|<p:sldIdLst>.*?</p:sldIdLst>", lambda m: block, pres, count=1, flags=re.S)
    else:
        pres = re.sub(r"(</p:notesMasterIdLst>|<p:notesMasterIdLst>.*?</p:notesMasterIdLst>|</p:sldMasterIdLst>)",
                      lambda m: m[0] + block, pres, count=1, flags=re.S)
    pres = re.sub(r"<p:custShowLst>.*?</p:custShowLst>|<p:custShowLst\s*/>", "", pres, flags=re.S)
    pres = re.sub(r'<p:ext uri="\{521415D9-36F7-43E2-AB2F-B90AF26B5E84\}">.*?</p:ext>', "", pres, flags=re.S)
    pres = re.sub(r"<p:extLst>\s*</p:extLst>", "", pres)
    parts[main] = pres.encode("utf-8")
    view = posixpath.join(folder, "viewProps.xml")
    if view in parts:
        parts[view] = re.sub(r"<p:outlineViewPr>.*?</p:outlineViewPr>", "", parts[view].decode("utf-8"), flags=re.S).encode("utf-8")
    for rel in root_rels:
        target = rel["Target"].lstrip("/")
        if kind_of(rel) == "core-properties":
            parts[target] = core_xml().encode("utf-8")
        elif kind_of(rel) == "extended-properties":
            parts[target] = app_xml(len(slides), sum(1 for s in slides if s[2] is not None and notes_master)).encode("utf-8")
    types = parts["[Content_Types].xml"].decode("utf-8")
    fresh = {n for n, _ in added}
    types = re.sub(r'<Override\b[^>]*PartName="/([^"]+)"[^>]*/>', lambda m: m[0] if m[1] in parts and m[1] not in fresh else "", types)
    types = types.replace("</Types>", "".join(f'<Override PartName="/{n}" ContentType="{t}"/>' for n, t in added) + "</Types>")
    parts["[Content_Types].xml"] = types.encode("utf-8")
    return parts


def notes_for(plan: dict, content: dict, remark: str) -> list:
    titles = content["titles"] or [(k, "") for k in plan["keys"]]
    lines = ["Proposal sections: " + "; ".join(f"{k} {t}".strip() for k, t in titles) + "."]
    if remark:
        lines.append(remark)
    return lines


def outcome(slides: list) -> str:
    for slide in slides:
        for key, _, points in slide["items"]:
            if key == "3.1":
                for point in points:
                    if not point.startswith(("Table", "Row: ")) and not MORE_RE.match(point):
                        said = [s for s in sentences(point) if not blocked(s, "technical")]
                        if said:
                            return said[0]
    return ""


def identity(content: dict, project: str) -> str:
    for table in content["tables"]:
        for row in table["rows"]:
            cells = row["cells"]
            if len(cells) < 2 or 1 in row["open"] or not re.search(r"\b(?:title|subject|project|proposal name)\b", cells[0], re.I):
                continue
            value = cells[1].strip()
            if normalize(value).startswith(normalize(project)):
                value = re.sub(r"^\s*(?:\([^)]*\))?\s*[:,\-\u2013]?\s*", "", value[len(project):])
            if value and normalize(value) != normalize(project):
                return value[0].upper() + value[1:]
    return ""


def buildable(plan: dict) -> bool:
    status = plan["status"]
    if status.startswith("Ready"):
        return True
    reasons = [r.strip() for r in status.removeprefix("Check:").split(";")]
    return status.startswith("Check:") and all(r.startswith("unresolved marker in") for r in reasons)


def without_repeats(content: dict, seen: list) -> list:
    gone, paras = [], []
    for key, title, said in content["paras"]:
        kept = []
        for sentence in said:
            number = repeated(seen, sentence)
            if number:
                gone.append((number, sentence))
            else:
                kept.append(sentence)
        if kept:
            paras.append((key, title, kept))
    content["paras"] = paras
    return gone


def remember(seen: list, xml: str, number: int):
    for text in paragraphs_of(xml):
        for sentence in sentences(text):
            seen.append((figure_keys(sentence), content_words(sentence), number))


def paragraphs_of(xml: str) -> list:
    found = []
    for para in PARA_RE.findall(xml):
        text = html.unescape("".join(TEXT_RE.findall(para)))
        if text.strip():
            found.append(text)
    return found


def lost_notice(name: str, number: int, lost: list) -> str:
    keys = sorted({key for key, _ in lost if key}, key=lambda k: [int(x) if x.isdigit() else x for x in re.split(r"[.]", k)])
    where = f" The full text is in {section_label(keys).lower()}." if keys else ""
    shown = "; ".join(gist(text) for _, text in lost[:4]) + ("; and others" if len(lost) > 4 else "")
    return (f"{name} (slide {number}): left out {len(lost)} point(s) or part(s) that do not fit whole, rather than cut "
            f"a sentence, a cell, a figure, a (proposed) label or an Open status: {shown}.{where}")


def row_facts(content: dict) -> dict:
    found = {}
    for table in content["tables"]:
        for row in table["rows"]:
            if 0 in row["open"] | row["priced"]:
                continue
            head = fact_text(row["cells"][0])
            if len(head.split()) >= FACT_WORDS:
                found.setdefault(head, set()).add(table["key"])
            found.setdefault("row: " + " | ".join(fact_text(c) for c in row["cells"]), set()).add(table["key"])
    return found


def fact_owners(plans: list, contents: dict, failed: set) -> dict:
    facts = {plan["number"]: row_facts(contents[plan["number"]]) for plan in plans}
    homes = {}
    for found in facts.values():
        for fact, keys in found.items():
            homes.setdefault(fact, set()).update(keys)
    return {fact: next((p["number"] for p in plans if p["number"] not in failed and fact in facts[p["number"]]
                        and set(p["keys"]) & keys), None) for fact, keys in homes.items()}


def move_facts(content: dict, number: int, owner: dict) -> list:
    moved = []
    for table in content["tables"]:
        rows = []
        for row in table["rows"]:
            cells = row["cells"]
            head = fact_text(cells[0])
            owners = (owner.get(head) if len(head.split()) >= FACT_WORDS else None,
                      owner.get("row: " + " | ".join(fact_text(c) for c in cells)))
            target = next((o for o in owners if o not in (None, number)), None)
            if target is not None:
                moved.append((target, joined([(c, "; ") for c in cells if c])))
                continue
            for index in range(1, len(cells)):
                fact = fact_text(cells[index])
                if len(fact.split()) >= FACT_WORDS and owner.get(fact) not in (None, number):
                    moved.append((owner[fact], cells[index]))
                    cells[index] = ""
            rows.append(row)
        table["rows"] = rows
    content["tables"] = [t for t in content["tables"] if t["rows"]]
    return moved


def moved_notices(name: str, number: int, moved: list, placed: dict) -> list:
    found = []
    for target in sorted({t for t, _ in moved}):
        items = [text for t, text in moved if t == target]
        where = placed.get(target)
        place = (f"already shown on slide {where}" if where and where < number else f"shown on slide {where}" if where
                 else "shown on another slide")
        found.append(f"{name} (slide {number}): left out {len(items)} row(s) or cell(s) {place}, to show each fact on one slide: "
                     f"{'; '.join(gist(text) for text in items[:4])}.")
    return found


def place_slides(slides: list, ready: list, contents: dict, owner: dict, placed: dict, setup: dict) -> tuple:
    sample, parts, order, layouts, size, audience = (setup[k] for k in ("sample", "parts", "order", "layouts", "size", "audience"))
    ctx = dict(setup["ctx"])
    built, skipped, notices, seen, now = [], [], [], [], {}
    for plan in slides:
        if plan not in ready:
            skipped.append(f"{plan['number']}. {plan['name']} ({plan['status']})")
            continue
        content = copy.deepcopy(contents[plan["number"]])
        moved = move_facts(content, plan["number"], owner)
        repeats = without_repeats(content, seen)
        if content["dropped"]:
            notices.append(f"{plan['name']}: left out points with a currency amount from {', '.join(content['dropped'])}.")
        if content["open"]:
            notices.append(f"{plan['name']}: left out open questions from {', '.join(content['open'])}. Settle them, merge and rebuild.")
        if not content["paras"] and not content["tables"]:
            skipped.append(f"{plan['number']}. {plan['name']} (no content left)")
            continue
        ctx["number"] = len(built) + 1
        pattern = plan["pattern"]
        if sample:
            lost = []
            layout = layouts[order[int(plan["slot"]) - 1]]
            look = sample_look(parts[order[int(plan["slot"]) - 1]].decode("utf-8"))
            results = [(layout_slide(parts[layout].decode("utf-8"), plan, content, ctx, size, look, lost), "", lost, [], "")]
        else:
            if pattern not in PATTERNS:
                raise ValueError(f"Slide {plan['number']}: unknown pattern {pattern!r}. Use one of: {', '.join(PATTERNS)}.")
            if pattern in ("six-cards", "card-grid", "process", "table") and not content["tables"]:
                notices.append(f"{plan['name']}: no table rows for the {pattern} pattern, so the slide uses two-columns.")
                pattern = "two-columns"
            part = order[PATTERNS[pattern] - 1]
            layout = layouts[part]
            results = build_default(parts[part].decode("utf-8"), pattern, plan, content, ctx, PLACEHOLDER_RE)
        reason = next((verdict for *_, verdict in results if verdict), "")
        keys = section_label(plan["keys"]).lower()
        if reason:
            skipped.append(f"{plan['number']}. {plan['name']} ({reason}; the full text is in {keys})")
            continue
        for index, (xml, remark, lost, columns, _) in enumerate(results):
            number = len(built) + 1
            now.setdefault(plan["number"], number)
            name = plan["name"] + ("" if not index else " (continued)")
            if moved and not index:
                notices += moved_notices(name, number, moved, placed)
            if repeats and not index:
                notices.append(f"{name} (slide {number}): left out {len(repeats)} sentence(s) already shown on slide "
                               f"{', '.join(str(n) for n in sorted({n for n, _ in repeats}))}: "
                               f"{'; '.join(gist(s) for _, s in repeats[:4])}.")
            if lost:
                notices.append(lost_notice(name, number, lost))
            for table, shown in columns:
                names = column_names(table, shown)
                if names:
                    notices.append(f"{name} (slide {number}): leaves out the column(s) {', '.join(names)} of the {table['key']} table, "
                                   "which the proposal holds.")
            remember(seen, xml, number)
            built.append((xml, layout, notes_for(plan, content, remark)))
            ctx["number"] = len(built) + 1
    return built, skipped, notices, now


def build(root: Path, audience: str, template: Path = None, out: Path = None, force=False) -> tuple:
    root = root.resolve()
    manifest = load_manifest(root)
    if not manifest.get(audience):
        raise ValueError(no_plan(manifest, audience))
    plan_path = root / "internal" / f"{audience}-deck-outline.md"
    if not plan_path.is_file():
        raise ValueError(f"Missing internal/{plan_path.name}. Run deck.py outline {root} --audience {audience} first.")
    merged = output_path(root, manifest, audience)
    if not merged.is_file():
        raise ValueError(f"Missing {merged.name}. Run merge_proposal.py --audience {audience} and deck.py outline again.")
    text, slides = read_outline(plan_path)
    recorded, used = OUTLINE_PROPOSAL_RE.search(text), OUTLINE_TEMPLATE_RE.search(text)
    if not recorded or not used or not slides:
        raise ValueError(f"internal/{plan_path.name} is not an outline written by deck.py outline. Run deck.py outline again.")
    sample = used[1].startswith("sample")
    if template is not None and Path(template).resolve() == DEFAULT_TEMPLATE.resolve():
        template = None
    if sample and template is None:
        raise ValueError(f"The outline was planned on the sample {used[2]}. Pass it with --template.")
    if not sample and template is not None:
        raise ValueError("The outline was planned on the default template. Run deck.py outline with --template to use a sample.")
    if sample:
        template = Path(template).resolve()
        if not template.is_file():
            raise ValueError(f"Deck template not found: {template}. Pass the sample named in the outline, {used[2]}, with --template, "
                             "or run deck.py outline again without --template to use the default template.")
        if template.name != used[2]:
            raise ValueError(f"The outline was planned on {used[2]}, not {template.name}. Run deck.py outline with this sample.")
    problems = stale(root, manifest, audience, template)
    if problems:
        raise ValueError(" ".join(problems))
    target = Path(out).resolve() if out else merged.with_name(merged.name.replace("-MERGED.md", "-DECK.pptx"))
    if target.suffix.lower() != ".pptx":
        raise ValueError(f"The output {target.name} has no .pptx name. Pass --out with a name that ends in .pptx.")
    if target.exists() and not force:
        raise ValueError(f"{target} exists. Use --force to replace it.")
    source = template if sample else DEFAULT_TEMPLATE
    with opened(source) as archive:
        parts = {name: archive.read(name) for name in archive.namelist() if not name.endswith("/")}
        order = slide_parts(archive)
        layouts = {part: next((t for kind, t in rels(archive, part).values() if kind == "slideLayout"), None) for part in order}
    pres = parts["ppt/presentation.xml"].decode("utf-8")
    size = re.search(r'<p:sldSz cx="(\d+)" cy="(\d+)"', pres)
    size = (int(size[1]), int(size[2])) if size else (12192000, 6858000)
    ready = [s for s in slides if buildable(s)]
    summary = any(s["pattern"] != "cover" and any(k == "3.1" and points for k, _, points in s["items"]) for s in ready)
    ctx = {"project": manifest["project"], "client": manifest["client"], "baseline": manifest["baseline"],
           "tender_ref": manifest.get("tender_ref", ""), "audience": audience,
           "provider": str(manifest.get("service_provider") or "").strip(),
           "outcome": "" if summary else outcome(slides)}
    cover_plan = next((s for s in slides if s["pattern"] == "cover"), None)
    if cover_plan:
        cover_content = content_of(cover_plan, audience)
        ctx["provider"] = ctx["provider"] or cover_values(cover_content, ctx)["provider"]
        ctx["outcome"] = ctx["outcome"] or identity(cover_content, manifest["project"])
    ctx["provider"] = ctx["provider"] or SERVICE_PROVIDER
    if not ready:
        raise ValueError(f"No slide in internal/{plan_path.name} is Ready, or Check only for open questions. "
                         "Draft the cited sections, settle their decisions, merge and run the outline again.")
    if sample:
        unmapped = [s for s in ready if not s["slot"].isdigit() or not 1 <= int(s["slot"]) <= len(order)]
        if unmapped:
            raise ValueError("Record in the Template slide column of internal/" + plan_path.name + " which sample slide (1 to "
                             f"{len(order)}) serves slide " + ", ".join(f"{s['number']} {s['name']}" for s in unmapped) + ".")
    setup = {"sample": sample, "parts": parts, "order": order, "layouts": layouts, "ctx": ctx, "size": size, "audience": audience}
    contents = {plan["number"]: content_of(plan, audience) for plan in ready}
    placed, failed = {}, set()
    for _ in range(len(slides) + 2):
        built, skipped, notices, now = place_slides(slides, ready, contents, fact_owners(ready, contents, failed), placed, setup)
        if now == placed:
            break
        failed = {plan["number"] for plan in ready} - set(now)
        placed = now
    if not built:
        raise ValueError("No slide has content to build. Left out: " + "; ".join(skipped) + ". Draft the cited sections, "
                         "settle their open questions, merge and run deck.py outline again.")
    parts = assemble(parts, built)
    target.parent.mkdir(parents=True, exist_ok=True)
    temporary = target.with_name(target.name + ".tmp")
    with zipfile.ZipFile(temporary, "w", zipfile.ZIP_DEFLATED) as archive:
        archive.writestr("[Content_Types].xml", parts.pop("[Content_Types].xml"))
        for name in sorted(parts, key=lambda n: (n != "_rels/.rels", n)):
            archive.writestr(name, parts[name])
    temporary.replace(target)
    return target, len(built), skipped, notices
