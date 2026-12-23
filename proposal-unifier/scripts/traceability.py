import re
import unicodedata
from decimal import Decimal
from urllib.parse import unquote

from proposal_template import FENCE_RE, heading_anchor, headings, strip_comments


def token(pattern):
    return re.compile(rf"(?:(?<![\w-])|(?<=و)(?<![\w-]و)){pattern}(?![\w-])")


PRB_RE = token(r"PRB-\d{3,}")
OBJ_RE = token(r"OBJ-\d{3,}")
DEL_RE = token(r"DEL-\d{3,}")
AT_RE = token(r"AT-\d{3,}")
SRC_RE = token(r"SRC-\d{3,}")
Q_RE = token(r"Q-\d{3,}")
REQ_RE = token(r"REQ-[A-Z0-9]+(?:-[A-Z0-9]+)*")
EV_RE = token(r"EV-\d{3,}")
HOME_RE = re.compile(r"(technical|financial):(\d+\.\d+|\d+[A-Z]|EV-\d{3,})(?:#([^\s]+))?")
NA_RE = re.compile(r"^(?:not applicable|n/?a|لا ينطبق|غير منطبق)(?:\b|$)", re.I)
REASON_RE = re.compile(r"^(?:not applicable|لا ينطبق|غير منطبق)\s*[:：]\s*(.+)", re.I)
OUTSIDE_RE = re.compile(r"^(?:outside proposed scope|خارج (?:ال)?نطاق(?: المقترح)?)\s*[:：]\s*(.+)", re.I)
LOCATOR_RE = re.compile(
    r"(?:\b(?:pp?\.|pages?|clause|sections?|chunks?|chapter|annex|appendix|schedule|table|article|item|paragraph|para\.)|§|"
    r"(?<!\w)(?:ص(?:فحة)?\.?|(?:ال)?(?:بند|مادة|فصل|ملحق|قسم|جدول)))\s*\d", re.I)
ASSUMPTION_RE = re.compile(r"\b(?:assum(?:ption|ed)|infer(?:ence|red)|hypothesis|(?:ال)?(?:افتراض|استنتاج|فرضية))\b", re.I)
SOLUTION_RE = re.compile(
    r"^(?:(?:(?:we|the bidder|(?:the )?service provider|\{service-provider\}) (?:will|shall) |to )?(?:implement|deploy|build|develop|provide|deliver|introduce|"
    r"adopt|procure|install|migrate|upgrade|supply|replace|automate|digiti[sz]e|launch|establish a new|create a new)"
    r"|سنقوم|سننفذ|سنوفر|سنطور|سنبني|(?:تحتاج|يحتاج|نحتاج)\s+(?:\S+\s+){0,3}[إا]لى\s+(?:بناء|تطوير|تنفيذ|توريد)"
    r"|(?:the\s+)?(?:agency|client|authority|buyer)\s+needs\s+to\s+(?:build|deploy|procure|implement))\b", re.I)
WORD_RE = re.compile(r"[^\W\d_]+")
POINTER_RE = re.compile(
    r"^(?:see|refer to|as (?:per|in|stated|described|detailed)|covered (?:in|by)|same as|"
    r"راجع|انظر|وفقاً? ل|كما (?:في|ورد))\b", re.I)
SELF_REFERENCE_RE = re.compile(
    r"\b18\.1\b|\b(?:same|this|own|current|the)\s+(?:compliance\s+)?(?:matrix|row|entry)\b|"
    r"\b(?:itself|self-reference)\b|(?:المصفوفة|الصف) نفسه", re.I)
COMPLIANCE_ONLY_RE = re.compile(
    r"(?:(?:we|the (?:bidder|service provider|supplier|company)|\{service-provider\})\s+)?(?:(?:will|are|is|shall|fully|completely)\s+)*"
    r"(?:compl(?:y|ies|iant)|conform|agree|accept)(?:\s+(?:in full|fully|with (?:all|this|the) requirements?))?"
    r"|(?:نحن )?(?:نلتزم|ملتزمون|متوافقون)(?: بالكامل| بهذا المتطلب)?", re.I)
EXCLUSION_RE = re.compile(
    r"\b(?:omit(?:s|ted)?|excludes? references? to|not (?:addressed|covered|included|provided|supported)|"
    r"outside (?:the )?(?:proposed )?scope|لا يشمل|خارج النطاق)\b", re.I)
FIELD_PATTERNS = {
    "id": r"\bid\b|معرف|رقم|رمز|كود",
    "problem": r"problem|pain point|مشكل|مشاكل|تحدي|معاناة|المعوق|الصعوبات",
    "stakeholders": r"stakeholder|affected|اطراف|فئات|مصلحة|معني|متاثر|مستفيد|اصحاب العلاقة",
    "impact": r"impact|اثر|تاثير|انعكاس",
    "evidence": r"evidence|source|مصدر|مصادر|دليل|ادلة|مرجع|مراجع|شواهد",
    "objective": r"objective|goal|هدف|اهداف",
}


def normalize(value):
    text = unicodedata.normalize("NFKD", value.casefold())
    return "".join(c for c in text if not unicodedata.combining(c) and c != "ـ")


def split_row(line):
    row = line.strip().removeprefix("|")
    if not row.endswith("\\|"):
        row = row.removesuffix("|")
    return [c.strip() for c in re.split(r"(?<!\\)\|", row)]


def tables_in(value):
    tables, block = [], []
    for line in value.splitlines() + [""]:
        if line.lstrip().startswith("|"):
            block.append(line)
            continue
        if len(block) >= 2 and re.match(r"^\s*\|\s*:?-{2,}", block[1]):
            tables.append(([normalize(c) for c in split_row(block[0])], [split_row(r) for r in block[2:]]))
        block = []
    return tables


def column(header, key, excluded=()):
    return next((i for i, value in enumerate(header) if i not in excluded and re.search(FIELD_PATTERNS[key], value)), None)


def problem_rows(value, errors):
    result = []
    for header, rows in tables_in(value):
        if column(header, "problem") is None or column(header, "impact") is None:
            continue
        cols = {}
        for key in ("id", "stakeholders", "impact", "evidence", "objective", "problem"):
            index = column(header, key, cols.values())
            if index is None:
                errors.append(f"4.2: the problem table needs a {key} column")
                break
            cols[key] = index
        else:
            result.extend({k: row[i] if i < len(row) else "" for k, i in cols.items()} for row in rows if any(row))
    if not result:
        errors.append("4.2: provide a problem table with ID, problem, stakeholders, impact, evidence and objective")
    return result


def visible(text):
    fenced = False
    for line in strip_comments(text).splitlines():
        if FENCE_RE.match(line):
            fenced = not fenced
        elif not fenced:
            yield line


def retained_locations(manifest, texts):
    locations, pending = {}, set()
    for audience in ("technical", "financial"):
        omitted = manifest.get("submission_order", {}).get(audience, {}).get("omit", {})
        for entry in manifest.get(audience, []):
            sec = entry["section"]
            key = audience, sec
            if not entry["include"] or sec in omitted or entry["status"] == "Not applicable":
                continue
            if entry["status"] == "Pending":
                pending.add(key)
                continue
            if key not in texts:
                continue
            body = "\n".join(visible(texts[key]))
            if sec.isdigit():
                blocks = re.split(r"^## (\d+\.\d+)[ \t].*$", body, flags=re.M)
                sections = zip(blocks[1::2], blocks[2::2])
            else:
                sections = [(sec, body)]
            for target, value in sections:
                if target in omitted or (audience == "technical" and target == "20.7"):
                    continue
                if value.strip() and not NA_RE.match(value.strip()):
                    locations[audience, target] = value.strip()
    return locations, pending


def units(value):
    paragraph = []
    lines = value.splitlines() + ["", ""]
    for n, line in enumerate(lines[:-1]):
        line = re.sub(r"\[([^\]]*)\]\([^)]*\)", r"\1", line.strip())
        if not line or line.startswith(("#", "|", "- ", "* ")):
            if paragraph:
                yield " ".join(paragraph)
                paragraph = []
            if line.startswith("#"):
                continue
        if line.startswith("|"):
            if not any(re.match(r"^\s*\|\s*:?-{2,}", candidate) for candidate in (line, lines[n + 1])):
                yield line
        elif line:
            paragraph.append(line)


def substantive(text):
    value = text.strip(" \t*|_>-")
    if text.lstrip().startswith("|"):
        cells = split_row(text)
        if len(cells) >= 2 and NA_RE.match(cells[1]):
            return False
    if not value or NA_RE.match(value) or POINTER_RE.match(value):
        return False
    for pattern in (PRB_RE, OBJ_RE, DEL_RE, AT_RE, REQ_RE, SRC_RE, Q_RE):
        value = pattern.sub("", value)
    value = value.strip(" \t*|_>-,.:")
    return (not NA_RE.match(value) and not POINTER_RE.match(value)
            and not COMPLIANCE_ONLY_RE.fullmatch(value.rstrip(".!،")) and len(WORD_RE.findall(value)) >= 3)


def cites_source(value):
    return bool(SRC_RE.search(value) or LOCATOR_RE.search(value))


def delivery_ids(locations):
    def defined(target, pattern):
        return {ref for unit in units(locations.get(("technical", target), ""))
                if substantive(unit) for ref in pattern.findall(unit)}
    return defined("5.3", DEL_RE), defined("13.2", AT_RE)


def prose_words(value):
    return WORD_RE.findall(" ".join(line for line in value.splitlines() if not line.lstrip().startswith(("|", "#"))))


def reasoned(pattern, value):
    match = pattern.match(value)
    return bool(match and len(WORD_RE.findall(match[1])) >= 2)


def problem_links(value, errors):
    links = {}
    if len(prose_words(value)) < 60:
        errors.append("4.2: explain causes, impact and consequences of inaction in at least 60 words besides the table")
    for row in problem_rows(value, errors):
        pid = row["id"]
        if not PRB_RE.fullmatch(pid):
            errors.append(f"4.2: use a stable PRB-NNN ID instead of {pid!r}")
            continue
        if pid in links:
            errors.append(f"4.2: duplicate {pid}")
        for key in ("problem", "stakeholders", "impact", "evidence", "objective"):
            if not re.search(r"\w", row[key]) or NA_RE.match(row[key]):
                errors.append(f"{pid}: {key} is missing")
        if len(WORD_RE.findall(row["problem"])) < 5 or SOLUTION_RE.match(row["problem"]):
            errors.append(f"{pid}: describe the business problem in a full statement independent of the solution")
        if len(WORD_RE.findall(row["impact"])) < 3:
            errors.append(f"{pid}: describe the business impact")
        evidence = row["evidence"]
        if not (cites_source(evidence) or Q_RE.search(evidence) or ASSUMPTION_RE.search(normalize(evidence))):
            errors.append(f"{pid}: cite the client's document and its clause or page, or a question, or label an assumption or inference")
        links[pid] = set(OBJ_RE.findall(row["objective"]))
        if not links[pid] and not reasoned(OUTSIDE_RE, row["objective"]):
            errors.append(f"{pid}: link an OBJ-NNN objective from 4.3 or write 'Outside proposed scope: <reason>'")
    return links


def objective_links(value, errors):
    links = {}
    for header, rows in tables_in(value):
        obj = column(header, "objective")
        prob = column(header, "problem")
        if obj is None or prob is None:
            continue
        for row in rows:
            if len(row) <= max(obj, prob):
                errors.append("4.3: incomplete objectives table")
                continue
            ids = OBJ_RE.findall(row[obj])
            if len(ids) != 1:
                errors.append("4.3: provide one OBJ-NNN ID for each objective")
                continue
            oid = ids[0]
            if oid in links:
                errors.append(f"4.3: duplicate {oid}")
            links[oid] = set(PRB_RE.findall(row[prob]))
            if not links[oid]:
                errors.append(f"{oid}: link each objective to the problem it addresses")
            if len(row) < 6 or any(not cell.strip() for cell in row):
                errors.append(f"{oid}: provide the baseline, target, measure, source and owner or a measurement plan")
    return links


def trace_pairs(problems, objectives, errors):
    forward = {(pid, oid) for pid in problems for oid in problems[pid]}
    reverse = {(pid, oid) for oid in objectives for pid in objectives[oid]}
    for pid, oid in sorted(forward - reverse):
        errors.append(f"{pid}: define {oid} with a link back to {pid} in 4.3")
    for pid, oid in sorted(reverse - forward):
        errors.append(f"{oid}: {pid} does not link to this objective in 4.2")
    return forward


def unquoted_names(value, manifest):
    for name in (manifest.get("project"), manifest.get("client")):
        if name:
            value = re.sub(rf"(?<!\w){re.escape(name)}(?!\w)", "", value)
    return re.sub(r"""["“'‘«][A-Z][\w.-]+(?: [A-Z][\w.-]+)+["”'’»]""", "", value)


def check_problem_framing(manifest, texts, report, marketing_re=None):
    if not manifest.get("technical"):
        return
    locations, pending = retained_locations(manifest, texts)
    bodies = {key: value for (audience, key), value in locations.items() if audience == "technical"}
    errors, deferred, warnings = [], [], []
    for target in ("3.1", "4.2"):
        if ("technical", target[0]) in pending:
            continue
        value = bodies.get(target, "")
        if not value:
            errors.append(f"{target}: business problem content must survive the technical submission")
        if marketing_re:
            warnings.extend({"subsection": target, "text": m[0]} for m in marketing_re.finditer(unquoted_names(value, manifest)))
    if "3.1" in bodies:
        words = prose_words(bodies["3.1"])
        pitch = re.match(
            r"^(?:(?:our\b(?:\s+[\w-]+){1,5}|we|the bidder|the service provider|\{service-provider\}|the supplier)\s+(?:will\s+)?"
            r"(?:offers?|proposes?|delivers?|provides?|introduces?|presents?|brings?)\b|"
            r"(?:نقدم|نقترح|نوفر|(?:يقدم|يقترح|يوفر) (?:فريقنا|المورد|مقدم العرض|مقدم الخدمة)))", bodies["3.1"], re.I)
        if len(words) < 10 or len(set(words)) < 6 or SOLUTION_RE.match(bodies["3.1"]) or pitch:
            errors.append("3.1: summarize the affected people, current problem, impact and intended outcome")
    sources = {s.get("id") for s in manifest.get("sources", [])}
    for key, value in bodies.items():
        for ref in sorted(set(SRC_RE.findall(value)) - sources):
            errors.append(f"{key}: unregistered source {ref}")
    problems = {}
    if "4.2" in bodies:
        problems = problem_links(bodies["4.2"], errors)
        objectives = objective_links(bodies.get("4.3", ""), errors)
        pairs = trace_pairs(problems, objectives, errors)
        addressed = set()
        for key, value in bodies.items():
            pids, oids = set(PRB_RE.findall(value)), set(OBJ_RE.findall(value))
            for ref in sorted((pids - problems.keys()) | (oids - objectives.keys())):
                errors.append(f"{key}: undefined problem or objective {ref}")
            if not 5 <= int(re.match(r"\d+", key)[0]) <= 15 or key in ("13.2", "13.5"):
                continue
            for unit in units(value):
                if not substantive(unit) or EXCLUSION_RE.search(unit):
                    continue
                pids, oids = set(PRB_RE.findall(unit)), set(OBJ_RE.findall(unit))
                matched = {(pid, oid) for pid in pids for oid in oids if (pid, oid) in pairs}
                if key == "6.2" and pids and oids and (
                    pids - {p for p, _ in matched} or oids - {o for _, o in matched}
                ):
                    errors.append("6.2: capability references do not match the problem and objective links in 4.2 and 4.3")
                addressed.update(matched)
        waiting = any(a == "technical" and 5 <= int(re.match(r"\d+", sec)[0]) <= 15 for a, sec in pending)
        for pid, oid in sorted(pairs - addressed):
            (deferred if waiting else errors).append(f"{pid} and {oid}: link both to a retained capability or service in 5 to 15")
    report.result("Business problem framing and traceability", errors, problems=len(problems))
    if deferred:
        report.incomplete("Problem traceability awaiting solution sections", deferred)
    if warnings:
        report.incomplete("Generic language in problem framing", warnings)


def anchored_content(text, anchor):
    if not anchor:
        return text
    counts, collected, level = {}, [], None
    for line in text.splitlines():
        heading = next(headings(line), None)
        if heading:
            depth, title = heading
            if level and depth <= level:
                break
            base = heading_anchor(title)
            n = counts.get(base, 0)
            counts[base] = n + 1
            if unquote(anchor).lower() == (f"{base}-{n}" if n else base):
                level = depth
                continue
        if level:
            collected.append(line)
    return "\n".join(collected)


def matrix_answer(value):
    answer = REQ_RE.sub("", value).strip(" *|_.،,:-")
    return substantive(answer) and not SELF_REFERENCE_RE.search(answer) and not COMPLIANCE_ONLY_RE.fullmatch(answer)


def direct_response(text, target, req, original, locations, audience):
    if target != "18.1":
        return any(substantive(unit) for unit in units(text))
    tables = tables_in(text)
    if not tables:
        return any(matrix_answer(unit) for unit in units(text))
    for header, rows in tables:
        response = next((i for i, h in enumerate(header) if re.search(r"answer|response|رد|استجابة|اجابة", h)), 1)
        for row in rows:
            if len(row) <= response:
                continue
            if (req not in REQ_RE.findall(row[0]) and (not original or normalize(original) != normalize(row[0]))
                    and not same_clause(original, row[0], header[0])):
                continue
            if NA_RE.match(row[response]):
                continue
            if matrix_answer(row[response]):
                return True
            for key in re.findall(r"(?<![\d.])(?:\d+\.\d+|\d+[A-Z])(?![\d.])", row[3] if len(row) > 3 else ""):
                if key != target and any(substantive(unit) for unit in units(locations.get((audience, key), ""))):
                    return True
    return False


def requirement_rows(path):
    if path.is_file():
        for line in visible(path.read_text(encoding="utf-8-sig")):
            if line.lstrip().startswith("|"):
                cells = split_row(line)
                for req in REQ_RE.findall(cells[0]):
                    yield req, cells + [""] * max(0, 10 - len(cells))


def validate_links(req, cells, required, known, related, pending, errors, deferred):
    linked = {}
    for field, target, pattern, name in ((5, "5", DEL_RE, "DEL"), (5, "13", AT_RE, "AT"),
                                         (9, "4", PRB_RE, "PRB"), (9, "4", OBJ_RE, "OBJ")):
        ids = linked[name] = set(pattern.findall(cells[field]))
        if required and not ids and not reasoned(REASON_RE, cells[field]):
            errors.append(f"{req}: column {field + 1} needs a {name} link or a reasoned Not applicable exception")
        for ref in sorted(ids - set(known[name])):
            if ("technical", target) in pending:
                deferred.add(req)
            else:
                errors.append(f"{req}: undefined or omitted {ref} in column {field + 1}")
    if ("technical", "4") not in pending:
        problems, objectives = linked["PRB"], linked["OBJ"]
        if problems and objectives:
            for pid in sorted(problems):
                if not (known["PRB"].get(pid, set()) & objectives):
                    errors.append(f"{req}: {pid} is not linked to the listed objectives in 4.2")
            for oid in sorted(objectives):
                if not (known["OBJ"].get(oid, set()) & problems):
                    errors.append(f"{req}: {oid} is not linked to the listed problems in 4.3")
    if linked["AT"] and linked["DEL"] and not pending.intersection({("technical", "5"), ("technical", "13")}):
        for left, right in (("AT", "DEL"), ("DEL", "AT")):
            for ref in sorted(linked[left]):
                if not related.get(ref, set()).intersection(linked[right]):
                    errors.append(f"{req}: {ref} does not link to the registered {right} references")


def delivery_links(locations, pending, known, errors):
    related = {}
    definitions = set()
    for unit in units(locations.get(("technical", "5.3"), "")):
        first = split_row(unit)[0] if unit.startswith("|") else unit
        ref = DEL_RE.match(first.strip(" *"))
        if ref:
            if ref[0] in definitions:
                errors.append(f"5.3: consolidate duplicate deliverable definition {ref[0]} into one register entry.")
            definitions.add(ref[0])
    for (audience, target), value in locations.items():
        if audience != "technical":
            continue
        for pattern, name, chapter in ((DEL_RE, "DEL", "5"), (AT_RE, "AT", "13")):
            if (audience, chapter) not in pending:
                for ref in sorted(set(pattern.findall(value)) - known[name]):
                    errors.append(f"{target}: undefined or omitted {ref}")
        if target not in ("5.3", "13.2"):
            continue
        for unit in units(value):
            deliverables, tests = DEL_RE.findall(unit), AT_RE.findall(unit)
            if deliverables and tests and substantive(unit):
                for ref in deliverables:
                    related.setdefault(ref, set()).update(tests)
                for ref in tests:
                    related.setdefault(ref, set()).update(deliverables)
    if not pending.intersection({("technical", "5"), ("technical", "13")}):
        for ref in sorted((known["DEL"] | known["AT"]) - related.keys()):
            errors.append(f"{ref}: pair the deliverable and acceptance IDs in the same row or paragraph in 5.3 or 13.2")
    return related


def numeric_text(value):
    return re.sub(r"\d", lambda m: str(int(m[0])), normalize(value)).replace("٫", ".")


PAGE_RE = re.compile(r"(?:\bP(?:AGE)?\.?|ص(?:فحة)?\.?)\s*(\d+)")


CLAUSE_WORD = r"(?:CLAUSE|SECTION|§|(?:ال)?بند|(?:ال)?مادة)"


def clause_key(label, header=""):
    text = numeric_text(label).upper()
    heading = numeric_text(header).upper()
    refs = SRC_RE.findall(text) or SRC_RE.findall(heading)
    if len(refs) > 1:
        return None
    ref = refs[0] if refs else None
    page = PAGE_RE.search(text) or (PAGE_RE.search(heading) if ref is None or ref in heading else None)
    clause = PAGE_RE.sub("", SRC_RE.sub("", text)).strip(" \t,،:;*")
    if ref:
        match = re.fullmatch(rf"(?:{CLAUSE_WORD}\s*)?(\d+(?:\.\d+)*)", clause)
    else:
        match = re.fullmatch(rf"(?:[^\d]*?[\s,،:;(])?{CLAUSE_WORD}\s*(\d+(?:\.\d+)*)\)?", clause)
    if match:
        return ref, page[1] if page else "", match[1]


def same_clause(original, label, header=""):
    registered, cited = clause_key(original or ""), clause_key(label, header)
    return bool(registered and cited and registered[0] and registered[2] == cited[2]
                and cited[0] in (None, registered[0]) and (not registered[1] or not cited[1] or registered[1] == cited[1]))


MEASURE_RE = re.compile(
    r"(?<![\w.,٬])(\d+(?:[,٬]\d{3})*(?:\.\d+)?)\s*(?:(%|٪)|"
    r"(ms|milliseconds?|مللي ثانية|ميلي ثانية|seconds?|secs?|ثانية|ثواني?|s|"
    r"minutes?|mins?|دقيقة|دقايق|دقائق|hours?|hrs?|h|ساعة|ساعات)\b)")


def single_limit(text):
    value = re.sub(r"(?<=\d)[,٬](?=\d{3}(?!\d))", "", numeric_text(text))
    matches = list(MEASURE_RE.finditer(value))
    if len(matches) != 1 or re.search(r"\d\s*(?:-|–|to|الى)\s*\d", value):
        return None
    match = matches[0]
    unit = match[3] or "%"
    scale = 1
    if unit.startswith(("ms", "milli", "مللي", "ميلي")):
        scale = Decimal("0.001")
    elif unit.startswith(("min", "دق")):
        scale = 60
    elif unit.startswith(("h", "ساع")):
        scale = 3600
    upper = re.search(r"\b(?:within|at most|maximum|no more than|no later than|خلال|كحد اقصى|على الاكثر)\b|<=|≤", value)
    lower = re.search(r"\b(?:at least|minimum|no less than|على الاقل|كحد ادنى)\b|>=|≥", value)
    if upper and lower:
        return None
    return ("percent" if match[2] else "duration", Decimal(match[1]) * scale,
            "max" if upper else "min" if lower else "", match[0])


def limit_conflicts(expected, actual):
    if expected[2] and actual[2] and expected[2] != actual[2]:
        return True
    if expected[2] == "max":
        return actual[1] > expected[1]
    if expected[2] == "min":
        return actual[1] < expected[1]
    return actual[1] != expected[1]


FREQUENCY_RE = re.compile(r"frequency|cadence|periodicity|تكرار|دورية|وتيرة")


def check_response_tables(locations, records, report):
    if not records or not any(audience == "technical" for audience, _ in locations):
        return
    by_clause, by_test, ambiguous = {}, {}, set()
    for req, cells in records.items():
        key = clause_key(cells[1])
        if key and key[0]:
            by_clause.setdefault(key, set()).add(req)
        else:
            locator = PAGE_RE.sub("", numeric_text(cells[1]).upper())
            numbers = re.findall(r"\d+(?:\.\d+)*", SRC_RE.sub("", locator))
            ambiguous.update((ref, number) for ref in SRC_RE.findall(locator) for number in numbers)
        for test in AT_RE.findall(cells[5]):
            by_test.setdefault(test, set()).add(req)
    issues, manual, matched, compared = [], [], 0, 0
    columns = {"4.3": r"target|المستهدف|القيمة المستهدفة",
               "18.1": r"response|answer|استجابة|رد",
               "13.2": r"pass condition|pass criteria|شرط النجاح|معيار النجاح",
               "13.5": r"target|المستهدف|القيمة المستهدفة"}
    for section, column_pattern in columns.items():
        for header, rows in tables_in(locations.get(("technical", section), "")):
            if section == "4.3" and not any(FREQUENCY_RE.search(cell) for cell in header):
                continue
            index = next((i for i, cell in enumerate(header) if re.search(column_pattern, cell)), None)
            source = next((i for i, cell in enumerate(header) if re.search(r"requirement|متطلب", cell)), 0)
            for number, row in enumerate(rows, 1):
                label = f"{section} row {number} ({row[0][:80]})"
                cited = row[source] if section == "13.2" and source < len(row) else row[0]
                ids = set(REQ_RE.findall(cited))
                tests = set(AT_RE.findall(" ".join(row)))
                key = clause_key(row[0], header[0]) if section == "18.1" else None
                refs = ids or (by_clause.get(key, set()) if key else set())
                if key and not key[0] and not refs:
                    refs = set().union(*(by_clause[k] for k in by_clause
                                          if k[2] == key[2] and (not key[1] or not k[1] or k[1] == key[1])))
                elif key and not refs:
                    candidates = [k for k in by_clause if k[0] == key[0] and k[2] == key[2] and not (key[1] and k[1])]
                    if candidates:
                        refs = set().union(*(by_clause[k] for k in candidates))
                    elif (key[0], key[2]) not in ambiguous:
                        issues.append(f"18.1: {key[0]} page {key[1] or 'unspecified'} clause {key[2]} has no registered requirement")
                if ids - records.keys():
                    issues.append(f"{section}: unregistered requirement {sorted(ids - records.keys())}")
                if len(refs) == 1 and refs <= records.keys():
                    req = next(iter(refs))
                    registered = set(AT_RE.findall(records[req][5]))
                    if tests and not tests <= registered:
                        issues.append(f"{section}: {req} cites {sorted(tests - registered)} outside its registered acceptance checks")
                    matched += 1
                elif section == "18.1":
                    manual.append(f"{label}: check the source clause and requirement mapping")
                    continue
                if not refs and len(tests) == 1:
                    refs = by_test.get(next(iter(tests)), set())
                values = [(req, records[req][2]) for req in sorted(refs) if req in records]
                limits = [(req, single_limit(text)) for req, text in values if MEASURE_RE.search(numeric_text(text))]
                cell = row[index] if index is not None and index < len(row) else ""
                if not limits and not MEASURE_RE.search(numeric_text(cell)):
                    continue
                actual = single_limit(cell)
                if len(limits) != 1 or not limits[0][1] or not actual or limits[0][1][0] != actual[0]:
                    manual.append(f"{label}: check the measure, units and applicable limits")
                    continue
                req, expected = limits[0]
                compared += 1
                if limit_conflicts(expected, actual):
                    issues.append(f"{section}: {req} states {expected[3]} but the response uses {actual[3]}. Reconcile the limit.")
    if issues:
        report.incomplete("Clause and acceptance cross-check", {"errors": issues[:100], "count": len(issues)})
    elif matched or compared:
        report.add("Clause and acceptance cross-check", "Passed",
                   {"matched_rows": matched, "limits_compared": compared})
    if manual:
        report.add("Rows for manual comparison", "Not run", {"count": len(manual), "rows": manual})


def check_requirements(root, manifest, texts, attachments, report):
    locations, pending = retained_locations(manifest, texts)
    errors, deferred, seen, covered = [], set(), set(), set()
    deliverables, tests = delivery_ids(locations)
    problems = problem_links(locations.get(("technical", "4.2"), ""), [])
    objectives = objective_links(locations.get(("technical", "4.3"), ""), [])
    known = {"PRB": problems, "OBJ": objectives, "DEL": deliverables, "AT": tests}
    related = delivery_links(locations, pending, known, errors)
    for (audience, location), content in locations.items():
        for ref in sorted(set(EV_RE.findall(content))):
            if (audience, ref) not in attachments:
                errors.append(f"{audience} {location}: register referenced bid evidence {ref} for this audience")
    sources = {s.get("id") for s in manifest.get("sources", [])}
    records = {}
    for name in ("requirement-register.md", "product-requirements.md"):
        for req, cells in requirement_rows(root / "internal" / name):
            if req in seen:
                errors.append(f"{req}: duplicate ID")
            seen.add(req)
            records[req] = cells
            optional = bool(re.search(r"\b(?:optional|اختياري|اختيارية)\b", cells[3], re.I))
            if not optional and (not re.search(r"\w", cells[2]) or NA_RE.match(cells[2])):
                errors.append(f"{req}: state the exact obligation and applicable values in column 3")
            if not optional and (not SRC_RE.search(cells[1]) or not re.search(r"\w", SRC_RE.sub("", cells[1]))):
                errors.append(f"{req}: provide the original clause and source locator in column 2")
            for ref in sorted(set(SRC_RE.findall(cells[1])) - sources):
                errors.append(f"{req}: unregistered source {ref} in column 2")
            required = False
            audiences, technical_homes = set(), set()
            for home in cells[4].split(","):
                match = HOME_RE.fullmatch(home.strip())
                if not match:
                    errors.append(f"{req}: expected audience and exact response home in column 5, see records.md")
                    continue
                audience, target, anchor = match.groups()
                covered.add(audience)
                audiences.add(audience)
                if audience == "technical":
                    technical_homes.add(target.split(".")[0])
                key = audience, target
                if key in attachments and not anchor:
                    continue
                required |= audience == "technical" and not target.startswith("EV-")
                if (audience, target.split(".")[0]) in pending:
                    deferred.add(req)
                elif key not in locations:
                    errors.append(f"{req}: missing, excluded or inapplicable response at {home}")
                else:
                    value = anchored_content(locations[key], anchor)
                    if not direct_response(value, target, req, cells[1], locations, audience):
                        errors.append(f"{req}: no substantive response at {home}. Check the anchor, applicability and matrix references.")
            if technical_homes and technical_homes <= {"1", "2"} and (DEL_RE.search(cells[5]) or AT_RE.search(cells[5])):
                errors.append(f"{req}: a cover page or letter alone cannot answer a delivery or acceptance requirement")
            for match in EV_RE.finditer(cells[7]):
                prefix = re.search(r"\b(technical|financial):\s*$", cells[7][:match.start()], re.I)
                allowed = audiences.intersection({prefix[1].lower()}) if prefix else audiences
                if not any((a, match[0]) in attachments for a in allowed):
                    errors.append(f"{req}: missing or wrong-audience proof {match[0]} in column 8")
            required &= name == "requirement-register.md" and not optional
            validate_links(req, cells, required, known, related, pending, errors, deferred)
    check_response_tables(locations, records, report)
    if seen or errors:
        report.result("Requirement coverage", errors, requirements=len(seen), deferred=len(deferred))
    else:
        report.add("Requirement coverage", "Not run", "No requirement register rows. Record them in internal/requirement-register.md.")
    missing = [a for a in ("technical", "financial") if manifest.get(a) and a not in covered]
    if missing or deferred:
        report.incomplete("Unfinished requirement mapping", {"unmapped_audiences": missing, "pending": sorted(deferred)[:100]})
