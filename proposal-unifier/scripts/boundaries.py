import re

from traceability import normalize, retained_locations, substantive, tables_in, units

REQUIRED_BOUNDARIES = ("5.2", "10.4", "11.1", "14.1", "16.2")
EXCLUDED_RE = re.compile(r"exclu|out[- ]of[- ]scope|not (?:covered|included|in scope)|مستبعد|مستثن|استثناء|خارج|غير مشمول")
INCLUDED_RE = re.compile(r"includ|in[- ]scope|covered|مشمول|يشمل|ضمن النطاق|داخل النطاق")
ACTIVITY_RE = re.compile(r"activit|responsib|\btask|نشاط|انشطة|مسوولي|مهام|مهمة")
CATEGORY_RE = re.compile(r"categor|\bgroup|فية|فئة|تصنيف")
DEPENDENCY_RE = re.compile(r"dependenc|prerequisite|needed input|required input|اعتمادي|اعتماديات|متطلب مسبق|مدخلات")
EFFECT_RE = re.compile(r"affect|effect|impact|if late|delay|اثر|تاثير|يوثر|تاخر")
STATUS_HEADER_RE = re.compile(r"status|الحالة|حالة")
OPEN_RE = re.compile(r"(?:unknown|pending|undecided|to be (?:determined|discussed|agreed|confirmed)|tb[dca]|n/?a|"
                     r"not applicable|(?:مدة |المدة )?قيد التحديد|غير محدد|لا ينطبق)[. ]*", re.I)
T_ZERO = r"(?<![\w-])T[- ]?(?:0|٠|₀)(?![\w])"
T_ZERO_DEFINED_RE = re.compile(
    rf"{T_ZERO}\s*(?:,|:|=|\bis\b|\bmeans\b|\brefers to\b|\bwill be\b|\bstarts\b|هو|هي|يعني|يقصد)(?! (?:plus|not)\b)"
    rf"|\b(?:defin\w+|call\w*|known as|set)\b[^.]*{T_ZERO}(?!\s*(?:\+|plus\b))"
    rf"|\(\s*{T_ZERO}\s*\)|(?:يمثل|يعرف|نعرف)\s+{T_ZERO}", re.I)
START_EVENT_RE = re.compile(r"kick[- ]?off|start(?:s|ing)? (?:date|of)|commence|sign(?:ed|ature|ing)|award|mobili[sz]|"
                            r"work order|purchase order|notice|handover|انطلاق|بدء|بداية|توقيع|ترسية|اشعار|امر (?:العمل|الشراء)", re.I)
QUESTION_RE = re.compile(r"\[NEEDS CLARIFICATION Q-\d{3,}", re.I)
NONE_RE = re.compile(r"(?:none|nobody|no one|not (?:assigned|named)|لا يوجد|لا احد)[. ]*", re.I)
NO_EFFECT_RE = re.compile(r"(?:none|no)\b|لا (?:يوجد|يتاثر|اثر|تاثير)", re.I)
NUMBER = r"(?:\d+|[٠-٩]+|one|two|three|four|five|six|seven|eight|nine|ten|a|each)"
MEASURED_EFFECT_RE = re.compile(
    rf"day[- ]for[- ]day|\b{NUMBER}(?:[- ](?:working|business|calendar|full))?[- ](?:days?|weeks?|months?)\b"
    r"|يوما? بيوم|(?:\d+|[٠-٩]+) (?:يوم|ايام|اسبوع|اسابيع|شهر|اشهر)|يومين|اسبوعين|شهرين", re.I)
WORD_RE = re.compile(r"[^\W_]+")
STATUSES = {
    "in scope": re.compile(r"(?:in scope|included|(?:ضمن|داخل) النطاق|مشمول)\b"),
    "optional": re.compile(r"(?:optional|اختياري)\b"),
    "out of scope": re.compile(r"(?:out of scope|excluded|خارج النطاق|مستبعد|غير مشمول)\b"),
}
SUPPORT_ROWS = {
    "L1 support": r"\bl1\b|level (?:1|one)\b|first[- ]line|المستوى (?:الاول|1)",
    "L2 support": r"\bl2\b|level (?:2|two)\b|second[- ]line|المستوى (?:الثاني|2)",
    "L3 support": r"\bl3\b|level (?:3|three)\b|third[- ]line|المستوى (?:الثالث|3)",
    "Operations": r"\boperations?\b|تشغيل|عمليات",
    "Preventive maintenance": r"preventi|وقايية",
    "Corrective maintenance": r"correctiv|تصحيحية",
    "Enhancements": r"enhancement|تحسين|تطوير",
    "Warranty": r"warrant|ضمان",
}


def filled(value):
    return bool(WORD_RE.search(value)) and not OPEN_RE.fullmatch(value.strip())


def named(value):
    return filled(value) and not NONE_RE.fullmatch(normalize(value).strip())


def undecided(target, row, waiting):
    if any(QUESTION_RE.search(cell) for cell in row):
        waiting.append(f"{target}: {row[0]}")
        return True
    return False


def data_rows(tables, accept):
    for header, rows in tables:
        if accept(header):
            for row in rows:
                if any(cell.strip() for cell in row):
                    yield header, row + [""] * (len(header) - len(row))


def check_scope(value, errors, waiting):
    def excluded(header):
        return any(EXCLUDED_RE.search(label) for label in header)

    def included(header):
        return not excluded(header) and any(INCLUDED_RE.search(label) for label in header)

    tables = tables_in(value)
    for name, accept in (("In scope", included), ("Out of scope", excluded)):
        rows = list(data_rows(tables, accept))
        if not rows:
            errors.append(f"5.2: complete the {name} table with at least one item")
        for _, row in rows:
            if undecided("5.2", row, waiting):
                continue
            if len(row) < 3 or not named(row[0]) or not all(filled(cell) for cell in row[:3]):
                errors.append(f"5.2: name the item and complete every {name} cell for {row[0]!r}")


def check_responsibilities(value, errors, waiting):
    def grouped(header):
        return len(header) >= 4 and CATEGORY_RE.search(header[0]) and ACTIVITY_RE.search(header[1])

    rows = list(data_rows(tables_in(value), lambda h: grouped(h) or len(h) >= 3 and ACTIVITY_RE.search(h[0])))
    if not rows:
        errors.append("10.4: add a responsibility matrix with an activity, the service provider's duty and the client's duty")
    seen, current = set(), None
    for header, row in rows:
        if grouped(header):
            category, row = normalize(row[0]).strip(), row[1:]
            if not named(category):
                errors.append(f"10.4: give the category of {row[0]!r}")
            elif category != current:
                if category in seen:
                    errors.append(f"10.4: keep the rows of one category together, starting with {row[0]!r}")
                seen.add(category)
                current = category
        if undecided("10.4", row, waiting):
            continue
        if not all(filled(cell) for cell in row[:3]):
            errors.append(f"10.4: state the service provider's and the client's duty for {row[0]!r}, or write None")
        elif not any(named(cell) for cell in row[1:]):
            errors.append(f"10.4: name at least one party with a duty for {row[0]!r}")


def check_start(value, errors, waiting):
    for unit in units(value):
        text = normalize(unit)
        if (T_ZERO_DEFINED_RE.search(text) and START_EVENT_RE.search(text) and substantive(unit)
                and len(WORD_RE.findall(unit)) >= 7):
            return
    if QUESTION_RE.search(value):
        waiting.append("11.1: T0")
    else:
        errors.append("11.1: define T0 as the event that sets it, such as the agreed kickoff date, and what must be ready first")


def check_support(value, errors, waiting):
    rows = [(normalize(row[0]), row, next(i for i, label in enumerate(header) if STATUS_HEADER_RE.search(label)))
            for header, row in data_rows(tables_in(value), lambda h: any(STATUS_HEADER_RE.search(x) for x in h))]
    if not rows:
        errors.append("14.1: add the support boundary table with a status, owner and period for each service")
        return
    for service, pattern in SUPPORT_ROWS.items():
        matches = [(row, index) for label, row, index in rows if re.search(pattern, label)]
        if not matches:
            errors.append(f"14.1: state whether {service} is in scope, optional or out of scope")
        for row, index in matches:
            if undecided("14.1", row, waiting):
                continue
            text = normalize(row[index]).strip()
            status = next((name for name, choice in STATUSES.items() if choice.match(text)), None)
            if status is None:
                errors.append(f"14.1: {service} must be In scope, Optional or Out of scope, not {row[index]!r}")
                continue
            details = [cell for i, cell in enumerate(row) if i > index]
            needed = details[:1] if status == "out of scope" else details[:2]
            if (len(needed) < (1 if status == "out of scope" else 2) or not all(filled(cell) for cell in needed)
                    or (status != "out of scope" and not named(needed[0]))):
                errors.append(f"14.1: name the owner of {service}" +
                              ("" if status == "out of scope" else " and its period and coverage"))


def check_dependencies(value, errors, waiting):
    rows = list(data_rows(tables_in(value), lambda h: (
        len(h) >= 5 and DEPENDENCY_RE.search(h[0]) and any(EFFECT_RE.search(x) for x in h[1:]))))
    if not rows:
        errors.append("16.2: add the dependency table with an owner, needed-by date, affected T0 or milestone and effect on ETA")
    for _, row in rows:
        if undecided("16.2", row, waiting):
            continue
        if not all(filled(cell) for cell in row[:5]) or not all(named(cell) for cell in row[:3]):
            errors.append(f"16.2: complete the owner, needed-by date, affected T0 or milestone and effect on ETA for {row[0]!r}")
            continue
        effect = normalize(row[4]).strip()
        unaffected = NO_EFFECT_RE.match(effect) and len(WORD_RE.findall(effect)) >= 5
        if not unaffected and (not named(row[3]) or not MEASURED_EFFECT_RE.search(effect)):
            errors.append(f"16.2: say how far the dates move if {row[0]!r} is late, such as day for day or two weeks, "
                          "or explain why they do not move")


CHECKS = {
    "5.2": check_scope,
    "10.4": check_responsibilities,
    "11.1": check_start,
    "14.1": check_support,
    "16.2": check_dependencies,
}


def check_delivery_boundaries(manifest, texts, report):
    if not manifest.get("technical"):
        return
    locations, pending = retained_locations(manifest, texts)
    errors, waiting, questions = [], [], []
    for target in REQUIRED_BOUNDARIES:
        if ("technical", target.split(".")[0]) in pending:
            waiting.append(target)
            continue
        value = locations.get(("technical", target), "")
        if value:
            CHECKS[target](value, errors, questions)
        else:
            errors.append(f"{target}: required in every technical proposal, so it cannot be empty, omitted or Not applicable")
    report.result("Delivery boundaries and dependencies", errors, pending=waiting)
    if waiting:
        report.incomplete("Delivery boundaries awaiting sections", waiting)
    if questions:
        report.incomplete("Delivery boundaries awaiting decisions", sorted(set(questions)))
