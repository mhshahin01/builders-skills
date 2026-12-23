import re
from datetime import date
from pathlib import Path

from merge_proposal import chunk_path
from proposal_template import strip_comments
from traceability import normalize, tables_in

FILE = "open-items.md"
EXPORT_GLOB = "open-items-round-*-BUYER.md"
COLUMNS = ("clarification id", "clarification category", "clarification description", "clarification details",
           "clarification answer", "answer source", "affected sections", "sent", "status")
BUYER_HEADERS = ("Clarification ID", "Clarification category", "Clarification description", "Clarification details")
CATEGORIES_AR = {
    "Scope & Requirements": "النطاق والمتطلبات",
    "Solution & Architecture": "الحل والبنية التقنية",
    "Infrastructure & Hosting": "البنية التحتية والاستضافة",
    "Network & Connectivity": "الشبكة والاتصال",
    "Data, Integration & Reporting": "البيانات والتكامل والتقارير",
    "Security & Privacy": "الأمن والخصوصية",
    "Compliance & Regulatory": "الامتثال والمتطلبات التنظيمية",
    "Transition & Governance": "الانتقال والحوكمة",
    "Delivery & Timeline": "التنفيذ والجدول الزمني",
    "Team & Staffing": "فريق العمل",
    "Testing & Acceptance": "الاختبار والقبول",
    "Operations & Support (SLA)": "التشغيل والدعم (اتفاقية مستوى الخدمة)",
    "Training & Handover": "التدريب والتسليم",
    "Commercial & Contractual": "الشؤون المالية والتعاقدية",
    "Tender Documents, Submission & Eligibility": "وثائق المنافسة والتقديم والأهلية",
}
BUYER_HEADERS_AR = ("رقم الاستفسار", "فئة الاستفسار", "وصف الاستفسار", "تفاصيل الاستفسار")
CATEGORIES = {
    "Scope & Requirements": ("3", "4", "5", "18"),
    "Solution & Architecture": ("6",),
    "Infrastructure & Hosting": ("6", "14"),
    "Network & Connectivity": ("6", "7"),
    "Data, Integration & Reporting": ("7", "8"),
    "Security & Privacy": ("9",),
    "Compliance & Regulatory": ("9", "17", "18"),
    "Transition & Governance": ("10", "16"),
    "Delivery & Timeline": ("11",),
    "Team & Staffing": ("12",),
    "Testing & Acceptance": ("5", "13"),
    "Operations & Support (SLA)": ("14",),
    "Training & Handover": ("15",),
    "Commercial & Contractual": ("19",),
    "Tender Documents, Submission & Eligibility": ("1", "2", "17", "20", "21"),
}
STATUSES = ("Open", "Sent", "Answered", "Applied", "Closed without answer", "Superseded")
BLOCKING = ("Open", "Sent", "Answered")
ID_RE = re.compile(r"^Q-\d{3,}$")
REF_RE = re.compile(r"^(?:(technical|financial):)?(\d{1,2})([A-Z]?)(?:\.(\d{1,2}))?$")
SUBSECTION_RE = re.compile(r"(?<![\d.])(?:(technical|financial):)?(\d{1,2})\.(\d{1,2})(?!\d|\.\d)")
MARKER_RE = re.compile(r"\[NEEDS CLARIFICATION:?\s*(Q-\d{3,}):?\s*((?:[^\[\]]|\[[^\[\]]*\])*)\]", re.I)
MARKER_LINK_RE = re.compile(MARKER_RE.pattern + r"(?:\([^)\s]*\))?", re.I)
REGISTER_LINK_RE = re.compile(r"\]\(<?[^)\s]*open-items(?!-round-\d+-BUYER)[^)\s]*\.md>?(?:#[^)\s]*)?\)", re.I)
INTERNAL_ID_RE = re.compile(r"\b(?:(?:SRC|REQ|PRB|OBJ|DEL|AT|CF|EV|CHK|Q)[-\u2010\u2011\u2013]\d{3,}|REQ[-\u2010\u2011\u2013][A-Z]+[-\u2010\u2011\u2013]\d{3}[-\u2010\u2011\u2013]\d{3})\b|"
                            r"open-items\.md|decision-log\.md|source-register\.md|internal/", re.I)
PLACEHOLDER_RE = re.compile(
    r"^(?:|-+|tb[dca]|unknown|(?:pending|awaiting)(?: (?:the )?(?:buyer'?s? )?(?:reply|answer|response))?|"
    r"to be (?:confirmed|determined|advised|agreed)|\[needs clarification.*|قيد الانتظار|غير محدد)$", re.I)
ADDENDUM_RE = re.compile(r"(?:addendum|amendment|ملحق|published (?:answer|reply|clarification)|minutes)\s*(?:no\.?|رقم)?\s*\d+", re.I)
NULLISH_RE = re.compile(r"^(?:none|n/?a)$", re.I)
CURRENCY = r"(?:SAR|SR|USD|EUR|riyals?|ريال(?:ات|اً?|ين|ان)?[\u064b-\u0652]*(?:\s+سعودي)?|ر\s*\.?\s*س\.?|[$€\u20c1])"
AMOUNT = r"(?:\d+(?:[,.،\u066b\u066c]\d+)*|\d{1,3}(?:\s\d{3})+)"
GAP = r"[\s*|:：()\u200b-\u200f\u202a-\u202e\u2066-\u2069]*"
SCALE = r"(?:\s?(?:k|mn?|bn|million|billion|thousand|مليون|مليار|ألف|آلاف))?"
NUMBER_WORD = (r"(?:seventeen|thirteen|fourteen|eighteen|nineteen|fifteen|sixteen|seventy|eleven|twelve|twenty|thirty"
               r"|forty|fifty|sixty|eighty|ninety|hundred|thousand|million|billion|three|seven|eight|zero|four|five|nine"
               r"|one|two|six|ten)")
WORD_AMOUNT = rf"{NUMBER_WORD}(?:(?:\s+and\s+|[\s-]+){NUMBER_WORD})*"
WORD_CURRENCY = r"(?:[^\W\d_]+\s+)?(?:riyals?|dollars?|euros?|pounds?|dirhams?)"
WORD_SCALE = r"(?=(?:\w+[\s-]+(?:and\s+)?)*?(?:hundred|thousand|million|billion)\b)"
ARABIC_SCALE = r"(?:ألف|آلاف|ألفا|مليون|ملايين|مليار|مائة|مئة|مائتا|مائتي|مئتا|مئتي)"
PRICE_RE = re.compile(rf"(?<!\w){CURRENCY}{GAP}{AMOUNT}{SCALE}(?!\w)|(?<!\w){AMOUNT}{SCALE}{GAP}{CURRENCY}(?!\w)"
                      rf"|(?<!\w){WORD_AMOUNT}\s+{WORD_CURRENCY}(?!\w)|(?<!\w){WORD_SCALE}{WORD_AMOUNT}\s+(?:SAR|USD|EUR)(?!\w)"
                      rf"|(?<!\w){ARABIC_SCALE}\s+(?:ريال|دولار|يورو)", re.I)
DATE_RE = re.compile(r"\b(\d{4})-(\d{2})-(\d{2})\b")
BUYER_OWNER_RE = re.compile(r"\b(?:client|buyer|customer|purchaser|the authority)\b|العميل|المشتري|الجهة المستفيدة", re.I)
INTERNAL_ASK_RE = re.compile(
    r"\b(?:bid|proposal|sales|pricing|tender|delivery) (?:owner|team|manager|lead|director|committee)s?\b"
    r"|(?:\b(?:our|the bidder's|the service provider's)|\{service-provider\}'s) (?:margin|bid price|pricing strategy|discount|cost price)\b|\bcompetitors?\b"
    r"|\b(?:decide|agree|confirm|check|settle) (?:this |it )?internally\b|\bnote to self\b"
    r"|\b(?:do|did|can|could|should|shall|have|must|will|would|are) we\b|\bwe (?:still )?need to (?:ask|check|confirm|decide|find)\b|\bwe still need\b"
    r"|(?:فريق|مدير|لجنة) (?:العرض|العطاء)|هامش الربح|المنافسين", re.I)
SETTLED_RE = re.compile(r"^(?:resolved|rejected|decided|closed|applied|superseded)", re.I)
BUYER_WORD = r"(?:client|buyer|customer|purchaser|authority)"
ASK_BUYER_RE = re.compile(rf"\bask (?:the )?{BUYER_WORD}\b|(?:اسأل|سؤال) (?:العميل|المشتري|الجهة)", re.I)
ADDRESSES_BUYER_RE = re.compile(rf"\b(?:does|do|did|will|would|can|could|is|are|has|have) (?:the )?{BUYER_WORD}\b(?!['\u2019]s)"
                                rf"|\bthe {BUYER_WORD}'s (?:current|existing|expected|planned|preferred|own)\b|هل (?:لدى )?(?:العميل|المشتري)", re.I)


def real_date(value):
    try:
        return any(date(int(y), int(m), int(d)) for y, m, d in DATE_RE.findall(value))
    except ValueError:
        return False


def key(value):
    text = normalize(re.sub(r"\([^)]*\)", "", value)).replace(" and ", " & ").replace(",", " ")
    return re.sub(r"\s+", " ", text).strip()


CATEGORY_KEYS = {key(c): c for c in CATEGORIES} | {key(a): c for c, a in CATEGORIES_AR.items()}
STATUS_KEYS = {key(s): s for s in STATUSES}


def placeholder(value):
    return bool(PLACEHOLDER_RE.match(normalize(value).strip(" .")))


def empty(value):
    return placeholder(value) or bool(NULLISH_RE.match(normalize(value).strip(" .")))


def buyer_errors(cells):
    qid, category, description, details = cells[:4]
    name = qid or "Row without ID"
    errors = []
    if key(category) not in CATEGORY_KEYS:
        errors.append(f"{name}: category {category!r} is not a register category. Use one of: {'; '.join(CATEGORIES)}, or their Arabic names.")
    if empty(description):
        errors.append(f"{name}: describe the question.")
    if empty(details):
        errors.append(f"{name}: give the buyer's document and clause in the details.")
    if INTERNAL_ID_RE.search(description + " " + details):
        errors.append(f"{name}: internal IDs or file names in the buyer columns. Cite the buyer's document and clause instead.")
    if "<!--" in description + details or "-->" in description + details:
        errors.append(f"{name}: comment in the buyer columns. Remove it; the buyer sees every character.")
    if re.search(r"\]\([^)]*\)", description + details):
        errors.append(f"{name}: link in the buyer columns. Name the buyer's document and clause in words instead.")
    return errors


def amount_rows(rows):
    return [row[0] for row in rows if PRICE_RE.search(row[2] + " " + row[3])]


def id_errors(rows, internal_ids):
    errors, ids = [], set()
    for row in rows:
        qid = row[0]
        if not ID_RE.match(qid):
            errors.append(f"{qid or 'Row without ID'}: use the Q-NNN format.")
        elif qid in ids:
            errors.append(f"{qid}: defined twice in {FILE}. Give the second row a new Q ID, or delete it.")
        elif qid in internal_ids:
            errors.append(f"{qid}: also defined in internal/open-items.md. Keep each question in one file.")
        ids.add(qid)
    return errors


def buyer_copies(root: Path):
    found, errors = {}, []
    for path in sorted(root.glob(EXPORT_GLOB)):
        found[path.name] = []
        text = path.read_text(encoding="utf-8-sig")
        if INTERNAL_ID_RE.search(re.sub(r"(?m)^\|\s*Q-\d{3,}\s*\|", "|", text)) or len(tables_in(text)) > 1:
            errors.append(f"{path.name}: keep one title and one buyer table, without internal IDs. Delete the copy and export again.")
        lines = [line.strip() for line in text.splitlines() if line.strip()]
        extra = [line for n, line in enumerate(lines) if not line.startswith("|") and not (n == 0 and line.startswith("# "))]
        if extra:
            errors.append(f"{path.name}: holds text outside the title and the buyer table, such as {extra[0][:60]!r}. "
                          f"Delete the copy and export again.")
        for header, rows in tables_in(path.read_text(encoding="utf-8-sig")):
            if len(header) != len(BUYER_HEADERS):
                errors.append(f"{path.name}: a table has {len(header)} columns. A buyer copy holds only the "
                              f"{len(BUYER_HEADERS)} buyer columns. Delete the copy and export again.")
                continue
            for cells in rows:
                if any(cells) and len(cells) != len(BUYER_HEADERS):
                    errors.append(f"{path.name}: {cells[0] or 'row'} has {len(cells)} cells, expected {len(BUYER_HEADERS)}. "
                                  "Delete the copy and export again.")
                elif any(cells):
                    found[path.name].append(cells)
    return found, errors


def cites(text, qid):
    return bool(re.search(rf"(?<![\w-]){re.escape(qid)}(?![\w-])", text))


def register_rows(text):
    found, errors = [], []
    for header, rows in tables_in(text):
        if tuple(header) != COLUMNS:
            if header and header[0] == COLUMNS[0]:
                errors.append(f"A register table has the columns {', '.join(header)}. Use exactly: {', '.join(COLUMNS)}.")
            continue
        for cells in rows:
            if not any(cells):
                continue
            if len(cells) != len(COLUMNS):
                errors.append(f"{cells[0] or 'Row'}: has {len(cells)} cells, expected {len(COLUMNS)}. "
                              "Fill the missing cells, or write a | inside a cell as \\|.")
                continue
            found.append(cells)
    parsed = {cells[0] for cells in found}
    for line in text.splitlines():
        stray = re.match(r"^\s*\|\s*(Q-\d{3,})\s*\|", line)
        if stray and stray[1] not in parsed and not any(stray[1] in e for e in errors):
            errors.append(f"{stray[1]}: row outside the register table. Remove blank or comment lines inside the table.")
    return found, errors


def internal_register_ids(path: Path):
    return set(internal_register_list(path))


def internal_register_list(path: Path):
    if not path.is_file():
        return []
    ids = []
    for header, rows in tables_in(path.read_text(encoding="utf-8-sig")):
        if header and re.search(r"\bid\b|رقم|معرف", header[0], re.I):
            ids.extend(cells[0] for cells in rows if cells and ID_RE.match(cells[0]))
    return ids


def column_of(header, pattern):
    return next((i for i, h in enumerate(header) if re.search(pattern, h, re.I)), None)


def client_patterns(manifest):
    client = str(manifest.get("client") or "").strip()
    names = [n for n in dict.fromkeys((client, re.sub(r"\s*\([^)]*\)", "", client).strip())) if len(n) > 3]
    if not names:
        return [], None, None
    name = "(?:" + "|".join(re.escape(n) for n in names) + ")"
    ask = re.compile(rf"\bask (?:the )?{name}(?!\w)", re.I)
    addresses = re.compile(rf"\b(?:does|do|did|will|would|can|could|is|are|has|have) (?:the )?{name}(?!\w)(?!['\u2019]s)"
                           rf"|(?<!\w){name}['\u2019]s (?:current|existing|expected|planned|preferred|own)\b", re.I)
    return names, ask, addresses


def buyer_rows_kept_inside(root: Path, manifest, moved=()):
    path = root / "internal" / "open-items.md"
    if not path.is_file():
        return [], []
    names, ask_client, addresses_client = client_patterns(manifest)
    found, possible = [], []
    for header, rows in tables_in(path.read_text(encoding="utf-8-sig")):
        if not header or not re.search(r"\bid\b|رقم|معرف", header[0], re.I):
            continue
        owner, status = column_of(header, r"\bowner\b|المالك|المسؤول"), column_of(header, r"\bstatus\b|الحالة")
        question, advice = column_of(header, r"\bquestion\b|السؤال"), column_of(header, r"\brecommendation\b|التوصية")
        if owner is None:
            continue
        for cells in rows:
            if not cells or not ID_RE.match(cells[0]) or owner >= len(cells) or cells[0] in moved:
                continue
            who = cells[owner]
            if status is not None and status < len(cells) and SETTLED_RE.match(normalize(cells[status]).strip()):
                continue
            ask = advice is not None and advice < len(cells) and (
                ASK_BUYER_RE.search(cells[advice]) or (ask_client and ask_client.search(cells[advice])))
            if BUYER_OWNER_RE.search(who) or any(n.casefold() in who.casefold() for n in names) or ask:
                reason = f"says {cells[advice]!r}" if ask else f"names {who!r} as owner"
                where = (f"Move the row to {FILE} under the same ID" if moved or (root / FILE).is_file() else
                         f"No {FILE} is linked from the master. Copy the blank register from the skill's assets to {FILE}, "
                         "move the row there under the same ID and link it from the master")
                found.append(f"{cells[0]}: internal/open-items.md {reason}, so the buyer must answer it. {where}.")
            elif question is not None and question < len(cells) and (
                    ADDRESSES_BUYER_RE.search(cells[question]) or (addresses_client and addresses_client.search(cells[question]))):
                possible.append(f"{cells[0]}: {cells[question]}")
    return found, possible


def included(manifest):
    return {a: {e["section"]: e for e in manifest.get(a) or [] if e.get("include")} for a in ("technical", "financial")}


def marker_locations(root, manifest):
    found = {}
    for audience, rows in included(manifest).items():
        for section, entry in rows.items():
            path = chunk_path(root, audience, entry)
            if not path.is_file():
                continue
            where = section
            text = MARKER_LINK_RE.sub(lambda m: m[0].replace("\n", " "), strip_comments(path.read_text(encoding="utf-8-sig")))
            for line in text.splitlines():
                heading = re.match(r"^## (\d+\.\d+)\s", line)
                if heading:
                    where = heading[1]
                if REGISTER_LINK_RE.search(MARKER_LINK_RE.sub("", line)):
                    found.setdefault("links", []).append((audience, where, ""))
                for qid, text in MARKER_RE.findall(line):
                    found.setdefault(qid.upper(), []).append((audience, where, text.strip()))
    return found


def section_text(root, manifest, audience, number):
    entry = included(manifest)[audience].get(number.split(".")[0])
    path = entry and chunk_path(root, audience, entry)
    if not path or not path.is_file():
        return ""
    block, keep = [], False
    for line in strip_comments(path.read_text(encoding="utf-8-sig")).splitlines():
        heading = re.match(r"^## (\d+\.\d+)\s", line)
        if heading:
            keep = heading[1] == number
        elif keep:
            block.append(line)
    return "\n".join(block)


def parse_refs(value, manifest, subsections):
    sections = included(manifest)
    refs, bad = [], []
    for token in filter(None, (t.strip(" .") for t in re.split(r"[,;\s]+", value))):
        match = REF_RE.match(token)
        if not match:
            bad.append(token)
            continue
        section = str(int(match[2])) + match[3]
        number = section + (f".{int(match[4])}" if match[4] else "")
        if match[1] and not sections.get(match[1]):
            refs.append((match[1], number))
            continue
        audiences = [match[1]] if match[1] else [a for a in sections if section in sections[a]]
        if not audiences or any(section not in sections[a] for a in audiences):
            bad.append(token)
        elif match[4] and (match[3] or number not in subsections):
            bad.append(token)
        else:
            refs.append((match[1], number))
    return refs, bad


def covered(location, refs):
    audience, where = location[:2]
    return any((a is None or a == audience) and (where == n or where.startswith(n + ".")) for a, n in refs)


def label(refs):
    return ", ".join(f"{a}:{n}" if a else n for a, n in refs)


def check_clarifications(root: Path, manifest, sections, report):
    path = root / FILE
    if not path.is_file():
        if any(f"]({FILE})" in p.read_text(encoding="utf-8-sig") for p in root.glob("*proposal-master.md")):
            report.result("Buyer clarifications", [f"{FILE} is missing but the master links it. Restore the blank register from the skill's assets."])
        else:
            found, possible = buyer_rows_kept_inside(root, manifest)
            if found:
                report.incomplete("Buyer clarifications", found)
            possible_buyer_questions(report, possible)
        return {}, {}
    rows, errors = register_rows(path.read_text(encoding="utf-8-sig"))
    if not rows and not errors and not any(tuple(h) == COLUMNS for h, _ in tables_in(path.read_text(encoding="utf-8-sig"))):
        report.result("Buyer clarifications", [f"{FILE}: keep the register table with the columns " +
                                               ", ".join(COLUMNS) + "."])
        return {}, {}
    subsections = {sub.number for s in sections.values() for sub in s.subsections}
    internal_ids = internal_register_ids(root / "internal" / "open-items.md")
    markers = marker_locations(root, manifest)
    links = markers.pop("links", [])
    pending, unmarked = {}, []
    ids = {row[0] for row in rows}
    states = {row[0]: STATUS_KEYS.get(key(row[8])) for row in rows}
    asked = {row[0]: STATUS_KEYS.get(key(row[8])) for row in rows if not empty(row[7])}
    errors += id_errors(rows, internal_ids)
    listed = internal_register_list(root / "internal" / "open-items.md")
    errors += [f"{qid}: defined twice in internal/open-items.md. Give one of them a new ID." for qid in sorted({i for i in listed if listed.count(i) > 1})]
    for qid, category, description, details, answer, source, affected, sent, status in rows:
        name = qid or "Row without ID"
        errors += buyer_errors((qid, category, description, details))
        refs, bad = parse_refs(affected, manifest, subsections)
        if bad:
            errors.append(f"{name}: affected sections {bad} are not included in this proposal.")
        elif not refs:
            errors.append(f"{name}: name every affected section.")
        for location in markers.get(qid.upper(), []):
            if refs and not covered(location, refs):
                errors.append(f"{name}: marker in {location[0]}:{location[1]} is not listed in affected sections.")
            if normalize(location[2]).rstrip(" ?.") != normalize(description).rstrip(" ?."):
                errors.append(f"{name}: the marker in {location[0]}:{location[1]} must repeat the description exactly.")
        state = STATUS_KEYS.get(key(status))
        no_answer = empty(answer)
        sent_parts = [part for part in re.split(r"[,;،]", DATE_RE.sub("", sent)) if re.search(r"\w", part)]
        if not empty(sent) and not (real_date(sent) and len(sent_parts) >= 2):
            errors.append(f"{name}: give the round, the date as YYYY-MM-DD and the buyer reference in Sent.")
        if state is None:
            errors.append(f"{name}: status {status!r} is not one of {', '.join(STATUSES)}.")
        elif state in ("Open", "Sent") and not no_answer:
            errors.append(f"{name}: an answer is recorded, so set the status to Answered.")
        elif state == "Open" and not empty(sent):
            errors.append(f"{name}: the question was sent, so set the status to Sent.")
        elif state == "Sent" and empty(sent):
            errors.append(f"{name}: record the round, date and buyer reference in Sent.")
        elif state in ("Answered", "Applied") and empty(sent) and not ADDENDUM_RE.search(source):
            errors.append(f"{name}: record Sent, or name the numbered addendum that answered it.")
        elif state in ("Answered", "Applied") and (placeholder(answer) or empty(source)):
            errors.append(f"{name}: {state} needs the answer text and its source.")
        elif state == "Superseded" and not (any(cites(source, other) and states[other] != "Superseded" for other in ids if other != qid)
                                            or ADDENDUM_RE.search(source)):
            errors.append(f"{name}: name the later question in this register, not itself superseded, or the numbered addendum in Answer source.")
        elif state == "Closed without answer" and empty(sent):
            errors.append(f"{name}: only a sent question can close without an answer. Record Sent, or delete the row.")
        elif state == "Closed without answer":
            found = [(m[1], f"{int(m[2])}.{int(m[3])}") for m in SUBSECTION_RE.finditer(answer)]
            found = [(a, n) for a, n in found if n in subsections]
            if not found:
                errors.append(f"{name}: name the subsection, such as 16.1, that states the assumption used.")
            elif not any(cites(section_text(root, manifest, a or aud, n), qid)
                         for a, n in found for aud in (["technical", "financial"] if a is None else [a])):
                errors.append(f"{name}: {label(found)} must state the assumption used and cite {qid}.")
        if state in ("Applied", "Closed without answer", "Superseded") and markers.get(qid.upper()):
            where = label([(a, n) for a, n, _ in markers[qid.upper()]])
            errors.append(f"{name}: {state}, but its marker remains in {where}. Remove it.")
        if state in BLOCKING:
            pending[qid] = f"{qid}: {state.lower()}. Affected: {label(refs) or 'not listed'}."
            if not markers.get(qid.upper()):
                unmarked.append(f"{qid}: no marker in {label(refs) or 'the proposal'}")
    by_id = {row[0]: row for row in rows}
    copies, copy_errors = buyer_copies(root)
    errors += copy_errors
    for copy, copied in copies.items():
        for cells in copied:
            row = by_id.get(cells[0])
            same_category = row is not None and CATEGORY_KEYS.get(key(cells[1])) == CATEGORY_KEYS.get(key(row[1]))
            if row is None:
                errors.append(f"{copy}: {cells[0] or 'row'} is not in {FILE}.")
            elif not same_category or [normalize(c) for c in cells[2:4] + cells[:1]] != [normalize(c) for c in row[2:4] + row[:1]]:
                errors.append(f"{copy}: {cells[0]} differs from {FILE}. If the copy was sent, restore the register "
                              f"wording and ask any change as a new question. If not, delete the copy and export again.")
            elif STATUS_KEYS.get(key(row[8])) == "Open":
                pending[cells[0]] = (f"{cells[0]}: open, already in {copy}. Set it to Sent once sent, "
                                     f"or delete the copy.")
    in_copy = {cells[0] for copied in copies.values() for cells in copied}
    for row in rows:
        first = re.split(r"[,،]", row[7])[0]
        named = None if DATE_RE.search(first) else re.search(r"(\d+)", first)
        copy = root / EXPORT_GLOB.replace("*", named[1]) if named else None
        if copy and copy.is_file() and row[0] not in in_copy:
            errors.append(f"{row[0]}: Sent names round {named[1]}, but {copy.name} does not hold it. Export it in a later round.")
    if links:
        report.incomplete("Links to private registers in client text",
                          [f"{a}:{n}: link outside a clarification marker. Remove it." for a, n, _ in links])
    amounts = amount_rows(rows)
    if amounts:
        report.add("Buyer columns with amounts for manual review", "Not run",
                   {"rows": amounts, "note": "Keep only amounts the buyer published; never the bid price."})
    report.result("Buyer clarifications", errors, questions=len(ids))
    if pending:
        report.incomplete("Buyer clarifications awaiting answers", list(pending.values()))
    if unmarked:
        report.add("Buyer clarifications without markers for manual review", "Not run",
                   {"count": len(unmarked), "passages": unmarked[:100]})
    kept, possible = buyer_rows_kept_inside(root, manifest, ids)
    if kept:
        report.incomplete("Buyer questions in the internal register", kept)
    inside = [f"{row[0]}: {FILE} is sent to the buyer, but this row is for the bid team ({hit[0]!r}). Move it to "
              f"internal/open-items.md under a new ID, or reword it as a question for the buyer."
              for row in rows for hit in [INTERNAL_ASK_RE.search(" ".join(row[1:4]))] if hit]
    if inside:
        report.incomplete("Internal questions in the buyer register", inside)
    possible_buyer_questions(report, possible)
    return states, asked


def possible_buyer_questions(report, possible):
    if possible:
        report.add("Internal questions addressed to the buyer for manual review", "Not run",
                   {"count": len(possible), "questions": possible[:100],
                    "note": f"If the buyer must answer, move the row to {FILE} under the same ID."})
