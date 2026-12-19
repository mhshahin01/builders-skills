import re
from itertools import groupby

from boundaries import DEPENDENCY_RE, WORD_RE, filled, named
from traceability import DEL_RE, HOME_RE, normalize, requirement_rows, retained_locations, tables_in, units

PHRASE_WORDS = 10
FACT_WORDS = 4
FACT_PLACES = 3
FIGURE_PLACES = 4
FIGURE_RE = re.compile(
    r"(?<![\w.,/-])(\d+(?:[.,]\d+)?)\s?-?\s?(%|٪|per ?cent\b|(?:business |working |calendar )?(?:day|week|month|year|hour|minute|second)s?\b"
    r"|ms\b|[kmgt]b\b|يوم|ايام|اسبوع|اسابيع|شهر|اشهر|سنة|سنوات|ساعة|ساعات|دقيقة|دقائق)(?!\w)|(?<![\w/])(24/7)(?![\w/])")
UNIT_KEYS = {"٪": "%", "percent": "%", "per cent": "%", "ايام": "يوم", "اسابيع": "اسبوع", "اشهر": "شهر",
             "سنوات": "سنة", "ساعات": "ساعة", "دقائق": "دقيقة"}
LIMIT = 60
MARKER_RE = re.compile(r"\[NEEDS CLARIFICATION[^\]]*\]", re.I)
LINKED_MARKER_RE = re.compile(r"\[NEEDS CLARIFICATION(?:[^\[\]]|\[[^\[\]]*\])*\](?:\([^)\s]*\))?", re.I)
REFERENCE_RE = re.compile(r"\b[A-Z]{1,5}-\d+\b|\b\d{1,2}\.\d{1,2}\b")
AUTHOR_RE = re.compile(
    r"\bsources? (?:do|does|did) not\b|\bno source (?:covers|states|gives|settles|names)\b"
    r"|\bsource (?:plan|brd|material|draft)\b"
    r"|\b(?:strongest|best|most relevant) (?:cases|projects|references|examples) (?:show|are|include)\b"
    r"|\beach (?:case|reference|project|cv|claim) (?:needs|must|should)\b"
    r"|\b(?:bid|proposal|drafting) (?:team|author|owner|manager|writer)s? (?:should|must|needs? to|will need to)\b"
    r"|\b(?:this|the) (?:section|subsection|chapter|paragraph) (?:should|must|needs? to)\b"
    r"|\b(?:drafting|author|authoring|reviewer) (?:note|guidance|judgment|instruction)s?\b"
    r"|\bnotes? (?:to|for) (?:the )?(?:author|writer|editor|reviewer|drafter|self|(?:bid|proposal) (?:team|owner|manager))s?\b"
    r"|\b(?:editor|writer)'?s? notes?\b|\breminder\s*:|\b(?:internal|private) (?:note|comment|reminder)s?\s*:|\bnote to self\b"
    r"|\bto be set\b|\b(?:set )?by the bid owner\b|\bat release\b"
    r"|\b(?:todo|fixme)\b|\b(?:confirm|check|verify|agree) (?:this |it )?with (?:the )?(?:bid|proposal|sales|pricing) (?:owner|team|manager|lead)\b|ملاحظة (?:للكاتب|للمولف|للمحرر|داخلية|لفريق (?:العرض|العطاء))"
    r"|(?:لم|لا) (?:تحدد|تذكر|توضح|تبين) (?:ال)?(?:مصادر|مصدر)|فريق (?:العرض|العطاء) (?:ان|يجب)", re.I)
NOTE_PREFIX_RE = re.compile(r"\bnote to self\b|\b(?:internal|private) (?:note|comment)s?\s*:|(?<![\w-])reminder\s*:|\b(?:todo|fixme)\b", re.I)
OPEN_ANSWER_RE = re.compile(
    r"\b(?:pending|awaiting|subject to|until|once|after|when|before)\s+(?:the\s+)?(?:client|buyer|customer|authority|employer)(?:'s)?\s+"
    r"(?:reply|replies|answer|answers|response|responds|confirmation|confirms|clarification|clarifies|decision|decides|input|feedback)\b"
    r"|\b(?:to be|not yet) (?:confirmed|agreed|decided|clarified|determined)\b|(?<!\[)\btb[cd]\b(?!\])", re.I)
PREREQUISITE_RE = re.compile(r"prerequisite|critical dependenc|depends on|needed first|متطلبات? (?:ال)?مسبق|المتطلبات المسبقة|اعتمادي")
STAGE_RE = re.compile(r"\b(?:m|d|t|del|at|phase|stage|milestone|release)[- ]?\d+\w?\b|(?:المرحلة|المعلم) \S+", re.I)
SPLIT_RE = re.compile(r"\s*[,;،؛]\s*(?:and\s+|then\s+)?|\s+(?:and|then)\s+|\s+ثم\s+|<br\s*/?>", re.I)
FILLER = {"the", "a", "an", "of", "to", "for", "in", "on", "and", "or", "per", "each", "by", "with", "from", "is", "are",
          "approved", "agreed", "signed", "named", "complete", "completed", "available", "client", "في", "من", "على", "او", "مع"}

COMMON = FILLER | set("""must shall should will would can could may not all any both its their they them this that these those which when
where who whom whose than into within without between during after before until other only also more most less such same own use used uses
using provide provides show shows allow allows support supports include includes including require required requirement under over via have
has had does done been being were was there then given every one two three it be do no at as if so
يجب ان التي الذي هذا هذه ذلك كل بين قبل بعد عند يتم كما غير خلال""".split())
REGISTERS = ("requirement-register.md", "product-requirements.md")
OPTIONAL_RE = re.compile(r"\b(?:optional|excluded|out of scope)\b|اختياري|خارج النطاق", re.I)
ITEM_RE = re.compile(r"[.:]\s+|[()]")
ARABIC_RE = re.compile(r"[\u0600-\u06ff]")
STEM = 5
TIMING_RE = re.compile(r"timing|\bdue\b|\bdate\b|التوقيت|الموعد|التاريخ")
OFFSET_RE = re.compile(r"t0\s*(?:\+|plus)\s*(\d+)\s*(day|week|month|يوم|ايام|اسبوع|اسابيع|شهر|اشهر)")
UNIT_DAYS = {"day": 1, "يوم": 1, "ايام": 1, "week": 7, "اسبوع": 7, "اسابيع": 7, "month": 30, "شهر": 30, "اشهر": 30}
DEL_RANGE_RE = re.compile(r"DEL-(\d+)\s*(?:to|through|-|الى)\s*DEL-(\d+)", re.I)
NUMBER_WORDS = {"one": 1, "two": 2, "three": 3, "four": 4, "five": 5, "six": 6, "seven": 7, "eight": 8, "nine": 9, "ten": 10,
                "eleven": 11, "twelve": 12, "fifteen": 15, "eighteen": 18, "twenty": 20, "twenty-four": 24, "thirty": 30,
                "thirty-six": 36}
AMOUNT = r"(\d+|" + "|".join(sorted(NUMBER_WORDS, key=len, reverse=True)) + r")"
SPAN = AMOUNT + r"[\s-]*((?:working |business |calendar )?(?:day|week|month)s?)\b"
ANCHOR = (r"(pilot|contract|hypercare|warranty|stabili[sz]ation|mobili[sz]ation|go[- ]live"
          r"|phase \d+[a-z]?\b|t0 \+ \d+ (?:day|week|month)s?)")
LINK = r"(?:\s+(?:period|phase|term|window|duration|stage))?(?:\s+(?:of|lasting|lasts|runs|run|will run|is|for|covering|takes|spans))*"
DURATION_RES = (
    ("lead", re.compile(r"(?<!\+ )(?<![+\w-])" + SPAN + r"\s+(?:of\s+)?" + ANCHOR)),
    ("for", re.compile(ANCHOR + LINK + r"\s*(?:\(|:|,)?\s*(?:about |around |up to |approximately )?" + SPAN)),
    ("for", re.compile(ANCHOR + r"(?:\s+\w+){0,3}?\s+(?:from\s+)?t0\s*(?:to|until|through|-)\s*t0\s*\+\s*" + SPAN)),
    ("at", re.compile(r"(go[- ]live)(?:\s+\w+){0,2}?\s*(?:at|by|on|is|:|,)?\s*t0\s*\+\s*" + SPAN)),
)
SENTENCE_RE = re.compile(r"(?<=[.!?])\s+(?=[A-Z0-9(])")
DURATION_HEAD_RE = re.compile(r"duration|length|period|المدة")
WORKING_DAYS = 7 / 5


def words(value):
    return WORD_RE.findall(normalize(value))


def key_words(value):
    return {re.sub(r"(?<=\w{3})s$", "", word) for word in words(value)} - FILLER


def manual(report, name, found):
    if found:
        report.add(name, "Not run", {"count": len(found), "passages": found[:LIMIT]})
    else:
        report.add(name, "Passed", {"count": 0})


def note_text(unit):
    match = NOTE_PREFIX_RE.search(unit)
    if not match:
        return unit[:200]
    start = max(unit.rfind(". ", 0, match.start()), unit.rfind("\n", 0, match.start()))
    start = 0 if start < 0 else start + 1
    end = min([i for i in (unit.find(". ", match.end()), unit.find("\n", match.end())) if i >= 0] or [len(unit)])
    return unit[start:end + 1].strip().rstrip(".")[:200]


def author_notes(locations, explicit=False):
    found = []
    for (audience, target), value in locations.items():
        for unit in units(without_markers(value)):
            prefixed = bool(NOTE_PREFIX_RE.search(normalize(unit)))
            if explicit and prefixed:
                found.append(f"{audience} {target}: {note_text(unit)}")
            elif not explicit and not prefixed and AUTHOR_RE.search(normalize(unit)):
                found.append(f"{audience} {target}: {unit[:200]}")
    return found


def open_answers(locations):
    found = []
    for (audience, target), value in locations.items():
        for unit in units(without_markers(value)):
            if OPEN_ANSWER_RE.search(unit):
                found.append(f"{audience} {target}: {unit[:200]}")
    return found


def covers(have, need):
    shared = len(need & have)
    return shared == len(need) if len(need) <= 2 else shared * 3 >= len(need) * 2


def missing_prerequisites(locations):
    known = [key_words(row[0]) for header, rows in tables_in(locations.get(("technical", "16.2"), ""))
             if DEPENDENCY_RE.search(header[0]) for row in rows if row]
    found = []
    for target in ("11.2", "11.3"):
        for header, rows in tables_in(locations.get(("technical", target), "")):
            for index in (i for i, label in enumerate(header) if PREREQUISITE_RE.search(label)):
                for row in rows:
                    for item in SPLIT_RE.split(row[index] if index < len(row) else ""):
                        need = key_words(STAGE_RE.sub(" ", item))
                        if not need or not filled(item) or not named(item):
                            continue
                        if not any(covers(have, need) for have in known):
                            entry = f"{target}: {item.strip()}"
                            if entry not in found:
                                found.append(entry)
    return found


def tokens(unit):
    return words(REFERENCE_RE.sub(" ", MARKER_RE.sub(" ", unit)))


def in_order(places):
    return sorted(places, key=lambda p: tuple(int(n) if n.isdigit() else 0 for n in re.split(r"\D+", p)))


def figure_key(match):
    if match[3]:
        return match[3]
    unit = UNIT_KEYS.get(match[2], match[2])
    if re.fullmatch(r"(?:\w+ )?(?:day|week|month|year|hour|minute|second)s", unit):
        unit = unit[:-1]
    return f"{match[1].replace(',', '.')}{unit}" if unit == "%" else f"{match[1].replace(',', '.')} {unit}"


def repeated_figures(locations, audience):
    where, shown = {}, {}
    for (owner, target), value in locations.items():
        if owner != audience or target.split(".")[0] == "18":
            continue
        text = re.sub(r"\d", lambda m: str(int(m[0])), normalize(MARKER_RE.sub(" ", value)))
        for match in FIGURE_RE.finditer(text):
            shown.setdefault(figure_key(match), match[0])
            where.setdefault(figure_key(match), set()).add(target)
    return [f"{audience} {', '.join(in_order(places))}: the figure \"{shown[key]}\" appears in {len(places)} subsections. "
            "State it in its home and refer to that home elsewhere."
            for key, places in where.items() if len(places) >= FIGURE_PLACES]


def without_markers(value):
    return MARKER_RE.sub(" ", LINKED_MARKER_RE.sub(" ", value))


def repeated_content(locations):
    found, seen = [], set()
    for audience in ("technical", "financial"):
        found += repeated_figures(locations, audience)
        lines = [(target, tokens(unit)) for (owner, target), value in locations.items()
                 if owner == audience and target.split(".")[0] != "18" for unit in units(without_markers(value))]
        for size, places_needed in ((PHRASE_WORDS, 2), (FACT_WORDS, FACT_PLACES)):
            where = {}
            for target, text in lines:
                for i in range(len(text) - size + 1):
                    phrase = tuple(text[i:i + size])
                    if size == PHRASE_WORDS or sum(w[0].isdigit() for w in phrase) >= 2:
                        where.setdefault(phrase, set()).add(target)
            for _, text in lines:
                marks = [(i, frozenset(where.get(tuple(text[i:i + size]), ()))) for i in range(len(text) - size + 1)]
                for places, run in groupby(marks, key=lambda mark: mark[1]):
                    if len(places) < places_needed:
                        continue
                    run = list(run)
                    passage = " ".join(text[run[0][0]:run[-1][0] + size])
                    if any(passage in earlier and places <= spots for earlier, spots in seen):
                        continue
                    seen.add((passage, places))
                    found.append(f"{audience} {', '.join(in_order(places))}: {passage[:200]}")
    return found


def stem(word):
    return re.sub(r"^(?:وال|بال|ال|لل)(?=\w{3})", "", word)[:STEM]


def arabic(value):
    letters = [c for c in value if c.isalpha()]
    return sum(bool(ARABIC_RE.match(c)) for c in letters) * 2 > len(letters)


def missing_items(root, locations, pending):
    found, known = [], {}
    for (audience, target), value in locations.items():
        if target.split(".")[0] != "18":
            known.setdefault(audience, []).append(value)
    response = {a: " ".join(values) for a, values in known.items()}
    stems = {a: {stem(word) for word in key_words(text)} for a, text in response.items()}
    for name in REGISTERS:
        for req, cells in requirement_rows(root / "internal" / name):
            homes = [m.groups()[:2] for m in HOME_RE.finditer(cells[4])]
            audiences = {a for a, _ in homes if a in response}
            if (OPTIONAL_RE.search(normalize(cells[3] + " " + cells[6])) or not audiences
                    or any((a, target.split(".")[0]) in pending for a, target in homes)):
                continue
            if all(arabic(cells[2]) != arabic(response[a]) for a in audiences):
                found.append(f"{req}: compare by hand, the register and response use different languages")
                continue
            have = set().union(*(stems[a] for a in audiences))
            missing = []
            for item in (part for text in ITEM_RE.split(cells[2]) for part in SPLIT_RE.split(text)):
                text = REFERENCE_RE.sub(" ", MARKER_RE.sub(" ", item))
                need = {word for word in key_words(text) - COMMON if len(word) > 3 and not word[0].isdigit()}
                gone = {word for word in need if stem(word) not in have}
                if need and len(gone) * 2 >= len(need):
                    missing.append(item.strip(" ."))
            if missing:
                found.append(f"{req}: {'; '.join(missing)}")
    return found


def missing_owners(root):
    found = []
    for req, cells in requirement_rows(root / "internal" / REGISTERS[0]):
        cells = cells + [""] * (12 - len(cells))
        gaps = [label for label, value in (("owner", cells[10]), ("proof due", cells[11])) if not filled(value)]
        if gaps:
            found.append(f"{req}: {', '.join(gaps)}")
    return found


def span_days(amount, unit):
    number = int(amount) if amount.isdigit() else NUMBER_WORDS[amount]
    base = unit.split()[-1].rstrip("s")
    return number * (WORKING_DAYS if base == "day" and re.match(r"working|business", unit) else UNIT_DAYS[base])


def shown_span(amount, unit):
    plural = amount not in ("1", "one") and not unit.endswith("s")
    return f"{amount} {unit}{'s' if plural else ''}"


def anchor_key(anchor):
    anchor = re.sub(r"\s+", " ", anchor.replace("go live", "go-live"))
    return re.sub(r"(stabili|mobili)s", r"\1z", anchor)


def stated_durations(unit):
    found = []
    for kind, pattern in DURATION_RES:
        for match in pattern.finditer(unit):
            first, second, third = match.groups()
            anchor, amount, span = (third, first, second) if kind == "lead" else (first, second, third)
            if anchor.startswith("t0") or (kind != "at" and anchor_key(anchor) == "go-live"):
                continue
            if re.search(r"(?:within|after|before|every|per)\s*$", unit[:match.start()]) and kind == "lead":
                continue
            found.append(((anchor_key(anchor), "at" if kind == "at" else "for"), span_days(amount, span), shown_span(amount, span)))
    return found


def table_durations(value):
    for header, rows in tables_in(value):
        for index, label in enumerate(header):
            kind = "for" if DURATION_HEAD_RE.search(label) else "at" if TIMING_RE.search(label) else None
            if not index or not kind:
                continue
            for row in rows:
                anchors = re.findall(ANCHOR, normalize(row[0])) if row else []
                cell = normalize(row[index]) if index < len(row) else ""
                spans = re.findall(r"t0\s*\+\s*" + SPAN if kind == "at" else r"^\s*(?:about |up to )?" + SPAN, cell)
                if len(anchors) == 1 and len(spans) == 1 and (kind == "for" or anchor_key(anchors[0]) == "go-live"):
                    amount, span = spans[0]
                    yield (anchor_key(anchors[0]), kind), span_days(amount, span), shown_span(amount, span)


def conflicting_durations(locations):
    stated = {}
    for (audience, target), value in locations.items():
        if target.split(".")[0] == "18":
            continue
        place = target if audience == "technical" else f"{audience} {target}"
        for unit in units(MARKER_RE.sub(" ", value)):
            if unit.lstrip().startswith("|"):
                continue
            for sentence in SENTENCE_RE.split(unit):
                for key, days, shown in stated_durations(normalize(sentence)):
                    stated.setdefault(key, []).append((days, shown, place))
        for key, days, shown in table_durations(value):
            stated.setdefault(key, []).append((days, shown, place))
    found = []
    for (anchor, kind), values in stated.items():
        groups = []
        for days, shown, place in values:
            rough = bool(re.search(r"(?:month|year|working day|business day)s?$", shown))
            group = next((g for g in groups if g[0] == days or ((g[3] or rough) and abs(g[0] - days) <= 0.1 * max(g[0], days))), None)
            if group is None:
                groups.append([days, {shown}, {place}, rough])
            else:
                group[1].add(shown)
                group[2].add(place)
        if len(groups) > 1 and len(set().union(*(g[2] for g in groups))) > 1:
            prefix = "T0 + " if kind == "at" else ""
            parts = "; ".join(f"{' or '.join(prefix + v for v in sorted(g[1]))} in {', '.join(in_order(g[2]))}" for g in groups)
            found.append(f"{anchor}: {parts}. State one value in its home subsection and refer to it elsewhere.")
    return found


def last_offset(value):
    offsets = [int(number) * UNIT_DAYS[unit] for number, unit in OFFSET_RE.findall(normalize(value))]
    return offsets[-1] if offsets else None


def timing_rows(value):
    for header, rows in tables_in(value):
        index = next((i for i, label in enumerate(header) if TIMING_RE.search(label)), None)
        if index is not None:
            yield from ((row, last_offset(row[index])) for row in rows if index < len(row))


def missing_review_time(locations):
    due = {}
    for row, offset in timing_rows(locations.get(("technical", "5.3"), "")):
        for ref in DEL_RE.findall(row[0]):
            due[ref] = offset
    found = []
    for row, offset in timing_rows(locations.get(("technical", "11.3"), "")):
        text = " ".join(row)
        refs = set(DEL_RE.findall(text))
        for first, last in DEL_RANGE_RE.findall(text):
            refs |= {ref for ref in due if int(first) <= int(ref.split("-")[1]) <= int(last)}
        late = sorted(ref for ref in refs if offset is not None and due.get(ref) is not None and due[ref] >= offset)
        if late:
            found.append(f"11.3: {row[0]} leaves no review time for {', '.join(late)}")
    return found


def check_editorial(root, manifest, texts, report):
    locations, pending = retained_locations(manifest, texts)
    manual(report, "Requirement items for manual review", missing_items(root, locations, pending))
    manual(report, "Requirement owners for manual review", missing_owners(root))
    notes = author_notes(locations, True)
    if notes:
        report.incomplete("Author notes in client text", [f"{n}. Remove the note before the text reaches the client." for n in notes[:LIMIT]])
    manual(report, "Author notes for manual review", author_notes(locations))
    manual(report, "Open answers for manual review", open_answers(locations))
    if manifest.get("technical"):
        manual(report, "Schedule prerequisites for manual review", missing_prerequisites(locations))
        manual(report, "Review time for manual review", missing_review_time(locations))
    manual(report, "Conflicting durations for manual review", conflicting_durations(locations))
    manual(report, "Repeated content for manual review", repeated_content(locations))
