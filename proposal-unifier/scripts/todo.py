import re
from pathlib import Path

from clarifications import BLOCKING, STATUS_KEYS, column_of, empty, key, real_date, register_rows
from traceability import tables_in

FILE = "22-todo.md"
FIRST_VERSION = (0, 8)
STEP_COLUMNS = ("step", "what to do", "owner", "due", "status", "evidence")
ACTION_COLUMNS = ("id", "step", "action", "source", "owner", "due", "status", "evidence")
STEPS = ("1", "2", "3", "4", "5", "6")
RELEASE_STEPS = STEPS[:5]
LAST_STEP = "6"
PRICE_STEP = "5"
STEP_STATUSES = ("Not started", "In progress", "Blocked", "Complete", "Not applicable")
ACTION_STATUSES = ("Open", "In progress", "Blocked", "Done", "Dropped")
DATES = ("Questions to the buyer due", "Submission due")
ID_RE = re.compile(r"^TODO-\d{3,}$")
CITED_RE = re.compile(r"\b(Q|CF|EV)-(\d{3,})(?:\s*(?:to|through|-)\s*(?:\1-)?(\d{3,}))?\b")
SETTLED_RE = re.compile(r"^(?:resolved|rejected|closed|applied|superseded)\b(?!.*\b(?:pending|partly|partially)\b)", re.I)
VERIFIED_RE = re.compile(r"^(?:supplied(?:,| and) )?verified\b(?!.*\b(?:not|pending|insufficient|conflicting|expired)\b)", re.I)
STRAY_RE = re.compile(r"(?m)^[ \t]*\|[ \t]*[*_`]{0,3}(TODO-\d+)")
NOT_DUE_RE = re.compile(r"^not applicable:\s*\S", re.I)
PRICE_ROW_RE = re.compile(r"(?m)^(\| 5 \| [^|]+ \| - \| - \| )Not started \| - \|$")


def blank_todo(template: str, manifest: dict, cell) -> str:
    text = template.replace("[Project]", cell(manifest["project"])).replace("[Version]", cell(manifest["baseline"]))
    if not manifest["financial"]:
        text = PRICE_ROW_RE.sub(r"\1Not applicable | This proposal has no financial part. |", text)
    return text


def version_of(manifest) -> tuple:
    return tuple(int(n) for n in re.findall(r"\d+", str(manifest.get("skill_version") or "0"))[:2])


def plain(value: str) -> str:
    return re.sub(r"[*_`]", "", value).strip()


def cited_ids(value: str) -> set:
    found = set()
    for prefix, first, last in CITED_RE.findall(value):
        numbers = range(int(first), int(last) + 1) if last and 0 <= int(last) - int(first) < 1000 else (int(first),)
        found |= {f"{prefix}-{n:0{len(first)}d}" for n in numbers}
    return found


def rows_under(text: str, columns: tuple, name: str, errors: list) -> list:
    tables = [rows for header, rows in tables_in(text) if tuple(header) == columns]
    if len(tables) != 1:
        errors.append(f"{FILE}: keep one {name} table with the columns {', '.join(columns)}.")
        return []
    rows = [r for r in tables[0] if any(r)]
    errors.extend(f"{FILE}: {name} row {r[0] or '?'} has {len(r)} cells, expected {len(columns)}." for r in rows if len(r) != len(columns))
    return [dict(zip(columns, r)) for r in rows if len(r) == len(columns)]


def status_rows(path: Path, prefix: str) -> dict:
    found = {}
    if not path.is_file():
        return found
    for header, rows in tables_in(path.read_text(encoding="utf-8-sig")):
        position = column_of(header, r"\bstatus\b|الحالة")
        if position is None:
            continue
        for cells in rows:
            if cells and re.fullmatch(rf"(?:{prefix})-\d{{3,}}", plain(cells[0])) and len(cells) > position:
                found[plain(cells[0])] = plain(cells[position])
    return found


def open_records(root: Path) -> tuple:
    found, droppable = {}, set()
    buyer = root / "open-items.md"
    if buyer.is_file():
        rows, _ = register_rows(buyer.read_text(encoding="utf-8-sig"))
        found.update({r[0]: "open-items.md" for r in rows if STATUS_KEYS.get(key(r[8])) in (None, *BLOCKING) and r[0]})
    for item, status in status_rows(root / "internal" / "open-items.md", "Q|CF").items():
        if not SETTLED_RE.match(status):
            found[item] = "internal/open-items.md"
            if status.lower().startswith("deferred"):
                droppable.add(item)
    for item, status in status_rows(root / "internal" / "evidence-register.md", "EV").items():
        if not VERIFIED_RE.match(status):
            found[item] = "internal/evidence-register.md"
            droppable.add(item)
    return found, droppable


def details(text: str) -> dict:
    return {r[0]: r[1] for header, rows in tables_in(text) if header[:1] == ["to-do details"] for r in rows if len(r) == 2}


def check_row(name, row, statuses, closed, errors, gaps):
    status = next((s for s in statuses if s.lower() == row["status"].lower()), None)
    if status is None:
        errors.append(f"{name}: status {row['status']!r} is not one of {', '.join(statuses)}.")
    elif status in (*closed, "Blocked") and empty(row["evidence"]):
        errors.append(f"{name}: {status} needs the {'proof' if status in ('Complete', 'Done') else 'reason'} in Evidence.")
    if not empty(row["due"]) and not real_date(row["due"]):
        errors.append(f"{name}: write Due as a real date, YYYY-MM-DD.")
    missing = [c for c in ("owner", "due") if empty(row[c])]
    if missing and row["step"] in RELEASE_STEPS and status not in (*closed, None):
        gaps.append(f"{name}: no {' or '.join(missing)}.")
    return status


def check_todo(root: Path, manifest, report):
    path = root / FILE
    if not path.is_file():
        linked = any(f"]({FILE})" in p.read_text(encoding="utf-8-sig") for p in root.glob("*proposal-master.md"))
        if linked or version_of(manifest) >= FIRST_VERSION:
            report.result("Presales to-do", [f"{FILE} is missing. Copy the blank form from the skill's assets/{FILE}."])
        return
    text, errors, gaps = path.read_text(encoding="utf-8-sig"), [], []
    steps = rows_under(text, STEP_COLUMNS, "steps", errors)
    actions = rows_under(text, ACTION_COLUMNS, "actions", errors)
    if steps and tuple(s["step"] for s in steps) != STEPS:
        errors.append(f"{FILE}: keep steps 1 to 6, once each and in order.")
    values = details(text)
    for name in DATES:
        value = values.get(name, "")
        if empty(value) and not NOT_DUE_RE.match(value):
            gaps.append(f"{name}: no date. Write YYYY-MM-DD, or Not applicable: <reason>.")
        elif not real_date(value) and not NOT_DUE_RE.match(value):
            errors.append(f"{name}: write a real date, YYYY-MM-DD, or Not applicable: <reason>.")
    if empty(values.get("Next action", "")):
        gaps.append("Next action: say what happens next.")

    pending, droppable = open_records(root)
    later = []
    open_actions, cited, dropped, seen = {}, set(), set(), set()
    for row in actions:
        name = row["id"] or "Action without ID"
        if not ID_RE.match(row["id"]) or row["id"] in seen:
            errors.append(f"{name}: give each action its own ID, such as TODO-001.")
        seen.add(row["id"])
        if row["step"] not in STEPS:
            errors.append(f"{name}: step {row['step']!r} is not 1 to 6.")
        if empty(row["action"]):
            errors.append(f"{name}: say what to do.")
        status = check_row(name, row, ACTION_STATUSES, ("Done", "Dropped"), later if row["step"] == LAST_STEP else errors, gaps)
        ids = cited_ids(row["source"] + " " + row["action"])
        cited |= ids
        if status == "Dropped":
            dropped |= ids
        elif status == "Done":
            errors += [f"{name}: Done, but {i} is still open in {pending[i]}." for i in sorted(ids & set(pending))]
        if status not in ("Done", "Dropped"):
            open_actions.setdefault(row["step"], []).append(name)
            if row["step"] in RELEASE_STEPS:
                gaps.append(f"{name}: {row['status'] or 'no status'} in step {row['step']}.")
    errors += [f"{i}: row outside the actions table. Remove blank or comment lines inside the table." for i in dict.fromkeys(STRAY_RE.findall(text))
               if i not in seen and not any(i in e for e in errors)]
    for item in dropped & droppable:
        pending.pop(item, None)
    gaps += [f"{i}: open in {where} with no action here." for i, where in sorted(pending.items()) if i not in cited]

    waiting = {"1": [i for i in sorted(pending) if i.startswith("Q-")],
               "2": [i for i in sorted(pending) if i.startswith("EV-")],
               "3": [i for i in sorted(pending) if i.startswith("CF-")]}
    unfinished = []
    for row in steps:
        number, name = row["step"], f"Step {row['step']}"
        found = later if number == LAST_STEP else errors
        status = check_row(name, row, STEP_STATUSES, ("Complete", "Not applicable"), found, gaps)
        if status == "Not applicable" and (number != PRICE_STEP or manifest.get("financial")):
            found.append(f"{name}: only step 5 can be Not applicable, and only without a financial proposal.")
        if status == "Complete":
            if unfinished:
                (later if number == LAST_STEP else gaps).append(f"{name}: Complete while step {', '.join(unfinished)} is not. Close the steps in order.")
            left = open_actions.get(number, []) + waiting.get(number, [])
            if left:
                found.append(f"{name}: Complete while {', '.join(left)} is still open.")
        if status not in ("Complete", "Not applicable"):
            unfinished.append(number)
            if number in RELEASE_STEPS:
                gaps.append(f"{name}: {row['status'] or 'no status'}.")
    report.result("Presales to-do", errors, actions=len(actions), step_6_notes=later)
    if gaps:
        report.incomplete("Presales to-do awaiting completion", {"items": gaps[:100], "count": len(gaps)})
