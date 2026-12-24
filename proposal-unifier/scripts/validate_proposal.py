import argparse
import hashlib
import html
import json
import re
import sys
from datetime import datetime, timezone
from pathlib import Path
from urllib.parse import unquote

sys.path.insert(0, str(Path(__file__).resolve().parent))

from proposal_master import console, inclusion, master_name, named_line, section_rows
from proposal_template import (
    CHUNKS_DIR,
    TEMPLATE_PATH,
    asset_text,
    expected_chunk_files,
    heading_anchor,
    headings,
    SERVICE_PROVIDER,
    parse_template,
    strip_comments,
)

from boundaries import REQUIRED_BOUNDARIES, check_delivery_boundaries
from clarifications import CURRENCY, EXPORT_GLOB, FILE as CLARIFICATIONS, MARKER_LINK_RE, PRICE_RE, check_clarifications
from editorial import check_editorial
from merge_proposal import HANDOFF_RE, chunk_path, output_path, read_manifest, render
from todo import FILE as TODO, FIRST_VERSION, check_todo, version_of
from traceability import (
    PRB_RE, OBJ_RE, SRC_RE, DEL_RE, AT_RE, retained_locations, delivery_ids,
    check_problem_framing, check_requirements, problem_rows, objective_links, tables_in, split_row,
    units, substantive, ASSUMPTION_RE, FREQUENCY_RE, normalize, cites_source, REQ_RE as REQ_ID_RE, requirement_rows,
)

VERSION = "0.8"
COMPATIBLE_VERSIONS = ("0.5", "0.6", "0.7", "0.8")
CURRENT_TEMPLATE_VERSIONS = ("0.7", "0.8")
RENAMED_HEADINGS = {
    "1.2 Bidder and Contact Information": "1.2 Service Provider and Contact Information",
    "10.4 Governance and Decision Rights": "10.4 Governance and Responsibility Matrix",
    "21.1 Bidder Declaration and Authorized Signature": "21.1 Service Provider Declaration and Authorized Signature",
}
AUDIENCES = ("technical", "financial")
MARKER_RE = re.compile(r"\[NEEDS CLARIFICATION\b|\b(?:TBD|TBC|TODO)\b|<reason>|\[insert\b", re.I)
NA_RE = re.compile(r"Not applicable:\s*([^\n]+)")
NA_DEFERRED_RE = re.compile(
    r"\b(?:pending|once drafted|TBD|TBC|TBA|unknown|not known|awaiting|subject to confirmation"
    r"|not yet (?:known|confirmed|decided|agreed|defined|determined|clear)"
    r"|(?:to|will) be (?:confirmed|determined|agreed|advised|decided|clarified|defined|specified|finali[sz]ed)"
    r"|will (?:confirm|advise|decide)|not been (?:confirmed|decided|agreed|settled)"
    r"|depend(?:s|ing|ent)? (?:on|upon)|(?:contingent|conditional) (?:on|upon)|to follow|will follow|in due course"
    r"|full proposal|(?:next|later|final|future|coming) (?:draft|version|revision|issue)s?|will (?:be )?add(?:ed)?|covered (?:in|by) (?:the )?(?:full|main|final|complete) (?:proposal|response|submission|bid)"
    r"|subject to (?:the )?(?:(?:client|buyer|customer|authority|owner)(?:'s)? )?(?:confirmation|approval|answer|decision|reply|response|agreement|clarification|review)"
    r"|until\b(?!\s+(?:\d|(?:jan|feb|mar|apr|may|jun|jul|aug|sep|oct|nov|dec)[a-z]*\b))"
    r"|(?:once|after|when|before) (?:the )?(?:client|buyer|customer|authority|bid owner|owner|we|they|it)\b[^.;]*?\b(?:confirms?|answers?|decides?|repl(?:y|ies)|responds?|provides?"
    r"|shares?|suppl(?:y|ies)|clarif(?:y|ies)|approves?|agrees?|selects?|chooses?|names?|advises?|defines?|finali[sz]es?|settles?|signs?"
    r"|has (?:confirmed|decided|answered|replied|approved|agreed|chosen|selected|named|supplied|provided))"
    r"|once (?:known|confirmed|decided|agreed|available|approved|settled)"
    r"|(?:confirm|decid|defin|agre|provid|suppl|suppli|shar|advis|settl|add|answer|clarifi|clarify|review|finali[sz]|determin|specifi|specify|select|chos|choos|nam)(?:e|ed|es|s|y)?"
    r" later|(?:known|given|sent|done) later|(?:will|shall|to) (?:\w+ ){0,4}?later|at a later (?:date|time|point|stage)|in a later (?:round|answer|reply|response|revision|version))\b"
    r"|\b(?:Q|CF)[-\u2010\u2011\u2013]\d{3,}\b|\blater[\s.!]*$|سيتم (?:ال)?(?:تأكيد|تحديد)|قيد (?:التحديد|الانتظار)|بانتظار|لاحقاً?[\s.!]*$"
    r"|حتى (?:يؤكد|يحدد|يقرر|يرد|تأكيد|تحديد|موافقة)|بعد (?:تأكيد|رد|موافقة|قرار) |يعتمد على", re.I)
STOCK_REASON_RE = re.compile(r"(?:n/?a|none|nil|not applicable|no|-+)", re.I)
STATUSES = {"Pending", "Draft", "Reviewed", "Needs decision", "Not applicable"}
FINANCIAL_SECTIONS = {"1", "2", "19", "20", "21"}
SECTION_ID_RE = re.compile(r"^(\d{1,2})([A-Z]?)$")
LINK_RE = re.compile(r"\]\((<[^>]+>|[^)\s]+)(?:\s+\"[^\"]*\")?\)")
INDEX_LINK_RE = re.compile(r"(?<![!\\])\[[^\]\n]+" + LINK_RE.pattern)
QID_RE = re.compile(r"\b((?:Q|CF)[-\u2010\u2011\u2013]\d{3,})\b", re.I)


def qids(text):
    return {re.sub(r"[\u2010\u2011\u2013]", "-", i.upper()) for i in QID_RE.findall(text)}
REQ_RE = re.compile(r"\bREQ-[A-Z0-9]+(?:-[A-Z0-9]+)*\b")
CLIENT_ID_RE = re.compile(
    r"(?<![\w-])(?:REQ-[A-Z0-9]+(?:-[A-Z0-9]+)*|(?i:src)(?:[-\u2010\u2011\u2013]|[ \u00a0])\d{3,}"
    r"|(?i:req)[-\u2010\u2011\u2013](?=[\w\u2010\u2011\u2013-]*\d)[A-Za-z0-9]+(?:[-\u2010\u2011\u2013][A-Za-z0-9]+)*)(?![\w-])")
EM_DASH = "\u2014"
EM_DASH_RE = re.compile(r"\u2014|&mdash;|&#0*8212;|&#x0*2014;", re.I)
PLACEHOLDER_RE = re.compile(r"\[(?!NEEDS CLARIFICATION)(?:[^\W\d_][^\[\]\n]{0,59}|0+%?)\]|\{\{[^{}\n]{1,60}\}\}|\{service-provider\}", re.I)
ANGLE_RE = re.compile(r"<(?!/)([^\W\d_][^<>\n=\"']{0,59})>")
FILLER_X_RE = re.compile(r"(?<![\w-])X{2,}(?![\w-])")
LOREM_RE = re.compile(r"\blorem ipsum\b|\bdolor sit amet\b", re.I)
INTERNAL_FILE_RE = re.compile(
    r"(?<![\w-])(?:\.\./)*internal/(?!external\b)[\w./-]*(?<!\.)|[\w.-]*(?:open-items(?:-round-\d+-BUYER)?\.md"
    r"|(?:decision-log|source-register|requirement-register|evidence-register|review-checklist|brd-handoff|deck-outline)(?:\.md)?"
    r"|product-requirements\.md|manifest\.json|validation-results\.json|22-todo\.md|proposal-master\.md|-PREVIEW\b(?:\.md)?)"
    r"|\bpresales to-?do\b|\bsource registers?\b|\bbrd hand-?off\b|\bdecision logs?\b|\breview checklists?\b|(?<!submission )\bevidence registers?\b"
    r"|\brequirements? registers?\b", re.I)
RECORD_ID_RE = re.compile(r"(?<![\w-])(?i:d|chk)[-\u2010\u2011\u2013]\d{3,}(?![\w-])")
ROMAN_CONTEXT_RE = re.compile(r"\b(?:article|chapter|part|section|clause|annex|appendix|schedule|volume|book|title)\s*$", re.I)
HTML_TAGS = {"a", "abbr", "b", "br", "code", "dd", "del", "details", "div", "dl", "dt", "em", "hr", "i", "img", "ins", "kbd",
             "li", "mark", "ol", "p", "pre", "s", "small", "span", "strong", "sub", "summary", "sup", "table", "tbody", "td",
             "th", "thead", "tr", "u", "ul"}
REQUIRED_TECHNICAL = ("3.1", "4.2", *REQUIRED_BOUNDARIES)
MANDATORY_HOMES = {"6.1": "Describe the proposed solution in 6.1", "18.1": "Map each one in the 18.1 compliance matrix"}
MANDATORY_RE = re.compile(r"\bmandatory\b|إلزامي", re.I)
NOT_MANDATORY_RE = re.compile(r"\b(?:non|not)[- ]?mandatory\b|\boptional\b|اختياري|غير إلزامي", re.I)
MARKETING_RE = re.compile(
    r"\b(?:world[- ]class|cutting[- ]edge|best[- ]in[- ]class|state[- ]of[- ]the[- ]art|next[- ]generation|seamless(?:ly)?"
    r"|game[- ]chang\w*|revolutionary|synerg\w*|unparalleled|industry[- ]leading)\b", re.I)
LIMITATIONS = [
    "Mechanical checks only. Content accuracy, source fidelity and commercial soundness need a human or separate review pass.",
    "Compare every governing clause against the register. Review grouped clauses, compound limits and unlinked checks manually.",
    "No PDF or Word parity check and no Mermaid rendering test.",
    "Anchor checks use the common lowercase-and-hyphen heading slugs and may differ in some Markdown renderers.",
    "Price detection covers technical Markdown, labels and supported UTF-8 text attachments. Inspect unlabelled amounts, images, Office and PDF files manually.",
    "Release inventory covers generated Markdown and registered evidence. Check any converted buyer files, forms and signatures separately.",
]


class Report:
    def __init__(self, release=False):
        self.release = release
        self.checks = []
        self.inventory = []

    def add(self, name, result, evidence):
        self.checks.append({"check": name, "result": result, "evidence": evidence})

    def result(self, name, errors, **details):
        self.add(name, "Failed" if errors else "Passed", dict(errors=errors[:100], count=len(errors), **details))

    def incomplete(self, name, evidence):
        self.add(name, "Failed" if self.release else "Partial", evidence)

    @property
    def failed(self):
        return any(c["result"] == "Failed" for c in self.checks)


def read(path: Path) -> str:
    return path.read_text(encoding="utf-8-sig")


def strip_fences(text: str) -> str:
    out, fence = [], False
    for line in text.split("\n"):
        if re.match(r"^\s*(```|~~~)", line):
            fence = not fence
            continue
        if not fence:
            out.append(line)
    return "\n".join(out)


def anchors_of(text: str) -> set:
    seen, result = {}, set()
    for _, title in headings(text):
        base = heading_anchor(title)
        n = seen.get(base, 0)
        result.add(base if n == 0 else f"{base}-{n}")
        seen[base] = n + 1
    return result


def entries(manifest, audience):
    return manifest.get(audience, []) or []


def check_manifest(root, manifest, sections_by_num, report):
    errors = []
    if manifest.get("mode", "chunks") not in ("combined", "chunks"):
        errors.append("mode must be chunks or combined")
    kind = manifest.get("proposal_type", "both")
    if kind not in (*AUDIENCES, "both"):
        errors.append("Unknown proposal_type")
    for field in ("project", "client", "slug", "baseline", "language"):
        if not isinstance(manifest.get(field), str) or not manifest[field].strip():
            errors.append(f"Missing or empty {field}")
    if not isinstance(manifest.get("service_provider", ""), str):
        errors.append("service_provider must be text")
    if not isinstance(manifest.get("brd_handoff", False), bool):
        errors.append("brd_handoff must be boolean")
    if not isinstance(manifest.get("proposal_master_required", False), bool):
        errors.append("proposal_master_required must be boolean")
    if manifest.get("input", "from-rfp") not in ("from-rfp", "from-sow"):
        errors.append(f"input must be from-rfp or from-sow, not {manifest.get('input')!r}")
    for field in ("technical", "financial", "sources", "attachments", "price_reviews"):
        if not isinstance(manifest.get(field, []), list) or any(not isinstance(x, dict) for x in manifest.get(field, [])):
            errors.append(f"Expected a list of objects for {field}. Migrate legacy manifests in a copy first.")
    version = manifest.get("skill_version")
    if version is not None and str(version) not in COMPATIBLE_VERSIONS:
        errors.append(f"Manifest skill_version {version} is not supported by v{VERSION} (supported: {', '.join(COMPATIBLE_VERSIONS)}). Migrate a copy as described in "
                      "references/chunking-and-parts.md (Upgrade an existing proposal) before running current checks.")
    if "sources" not in manifest or not isinstance(manifest.get("submission_order", {}), dict):
        errors.append("Supply sources and use an object for submission_order, as documented in references/manifest.md")
    if errors:
        report.result("Manifest schema", errors)
        return
    for audience in AUDIENCES:
        rows = entries(manifest, audience)
        if kind not in ("both", audience):
            if rows or audience in manifest.get("submission_order", {}):
                errors.append(f"Unexpected {audience} entries for {kind} run")
            continue
        expected = FINANCIAL_SECTIONS if audience == "financial" else set(sections_by_num) - {"19"}
        last, previous, seen, paths, included = 0, (0, ""), set(), set(), set()
        for e in rows:
            sec = e.get("section")
            m = SECTION_ID_RE.fullmatch(sec) if isinstance(sec, str) else None
            if not m or m[1] not in expected or sec in seen:
                errors.append(f"{audience}: invalid or duplicate section {sec}")
                continue
            base, letter = m.groups()
            if type(e.get("order")) is not int or e["order"] <= last or (int(base), letter) <= previous:
                errors.append(f"{audience} {sec}: canonical order required")
            else:
                last, previous = e["order"], (int(base), letter)
            if not isinstance(e.get("status"), str) or e.get("status") not in STATUSES or type(e.get("include")) is not bool:
                errors.append(f"{audience} {sec}: invalid status or include flag")
            if letter and (base not in seen or (e.get("include") and base not in included)):
                errors.append(f"{audience} {sec}: missing matching parent")
            seen.add(sec)
            if e.get("include"):
                included.add(sec)
            if not isinstance(e.get("file"), str):
                errors.append(f"{audience} {sec}: missing file")
                continue
            try:
                path = chunk_path(root, audience, e)
                if path in paths:
                    errors.append(f"Duplicate chunk {path.name}")
                paths.add(path)
            except ValueError as exc:
                errors.append(str(exc))
        if expected - seen:
            errors.append(f"{audience}: missing planned sections {sorted(expected - seen, key=int)}")
        if not included and rows and (report.release or not all(e.get("status") == "Pending" for e in rows)):
            errors.append(f"{audience}: no included files")
    if set(manifest.get("submission_order", {})) - set(AUDIENCES):
        errors.append("Unexpected key in submission_order")
    report.result("Manifest schema and audience separation", errors)


def bodies(text):
    blocks, key = {}, ""
    for line in strip_fences(text).splitlines():
        m = re.match(r"^## (\d+\.\d+)\s", line)
        if m:
            key = m[1]
        elif not re.match(r"^#{1,2}\s", line):
            blocks.setdefault(key, []).append(line)
    return {k: "\n".join(v).strip() for k, v in blocks.items()}


def reasoned_na(value):
    m = NA_RE.fullmatch(value.strip())
    return bool(m and re.search(r"\w", m[1]) and not MARKER_RE.search(value) and not NA_DEFERRED_RE.search(m[1])
                and not STOCK_REASON_RE.fullmatch(m[1].strip(" .")))


def placeholders(text):
    text = re.sub(r"`+[^`\n]*`+", " ", MARKER_LINK_RE.sub(" ", strip_comments(strip_fences(text))))
    found = []
    for m in PLACEHOLDER_RE.finditer(text):
        before, after = text[max(0, m.start() - 1):m.start()], text[m.end():m.end() + 1]
        if (after and after in "([:") or before in ("!", "\\", "]") or m[0].lower() == "[x]":
            continue
        found.append(m[0])
    for m in ANGLE_RE.finditer(text):
        inner = m[1].strip()
        tag = re.match(r"[a-z][a-z0-9]*", inner)
        if (text[max(0, m.start() - 2):m.start()] == "](" or re.search(r"[:@]", inner)
                or (tag and tag[0] in HTML_TAGS and inner[tag.end():].strip() in ("", "/"))):
            continue
        found.append(m[0])
    for m in FILLER_X_RE.finditer(text):
        if not ROMAN_CONTEXT_RE.search(text[max(0, m.start() - 20):m.start()]):
            found.append(m[0])
    found += [m[0] for m in LOREM_RE.finditer(text)]
    return found


def unfilled(value):
    lines = value.splitlines()
    for n, line in enumerate(lines):
        if line.strip().startswith("|") and not line.strip(" \t|"):
            return True
        if re.match(r"^\s*\|\s*:?-{2,}", line) and (n + 1 == len(lines) or not lines[n + 1].lstrip().startswith("|")):
            return True
    content = re.sub(r"^#{1,6}\s.*$", "", value, flags=re.M).strip()
    return not re.search(r"\w", REQ_RE.sub("", content)) or content.lower() in {"n/a", "na", "not applicable", "tbd", "todo"}


def check_chunks(root, manifest, sections, report):
    errors, pending, unfinished, texts = [], [], [], {}
    for audience in AUDIENCES:
        for e in entries(manifest, audience):
            sec, file = e["section"], e["file"]
            if not e["include"]:
                if report.release and not str(e.get("exclusion_reason") or "").strip():
                    errors.append(f"{file}: excluded without a reason")
                continue
            if e["status"] == "Pending":
                pending.append(file)
                continue
            if e["status"] == "Needs decision" or (report.release and e["status"] == "Draft"):
                unfinished.append(file)
            path = chunk_path(root, audience, e)
            if not path.is_file():
                errors.append(f"Missing {file}")
                continue
            text = read(path)
            texts[audience, sec] = text
            found = [(lvl, t) for lvl, t in headings(text) if lvl <= 2]
            if "<!--" in strip_fences(text) or HANDOFF_RE.search(unquote(text)):
                errors.append(f"{file}: author guidance or internal proposal document present")
            if report.release and MARKER_RE.search(text):
                errors.append(f"{file}: unresolved draft marker")
            if sec not in sections:
                top = [t for lvl, t in found if lvl == 1]
                if len(top) != 1 or not re.match(rf"^{sec}\. \S", top[0]) or unfilled("\n".join(bodies(text).values())):
                    errors.append(f"{file}: expected a titled {sec} schedule with content")
                continue
            section = sections[sec]
            if str(manifest.get("skill_version")) not in CURRENT_TEMPLATE_VERSIONS:
                found = [(lvl, RENAMED_HEADINGS.get(t, t)) for lvl, t in found]
            expected = [(1, section.heading)] + [(2, s.heading) for s in section.subsections]
            if found != expected:
                errors.append(f"{file}: headings differ from template v{VERSION}. Check names, order and new subsections.")
            blocks = bodies(text)
            for sub in section.subsections:
                value = blocks.get(sub.number, "")
                must_skip = e["status"] == "Not applicable" or (audience == "technical" and sub.number == "20.7")
                if must_skip or value.lower().startswith("not applicable"):
                    if NA_DEFERRED_RE.search(value):
                        errors.append(f"{file} {sub.number}: Not applicable needs a settled reason. While the answer is pending, "
                                      "draft the subsection with a [NEEDS CLARIFICATION Q-NNN: question] marker instead.")
                    elif not reasoned_na(value):
                        errors.append(f"{file} {sub.number}: expected one reasoned Not applicable line")
                elif unfilled(value) or sub.comment in value:
                    errors.append(f"{file} {sub.number}: empty body, blank table or retained prompt")
            if section.comment in blocks.get("", ""):
                errors.append(f"{file}: retained section prompt")
    report.result("Included chunk headings, content and applicability", errors, checked=len(texts))
    if pending or unfinished:
        report.incomplete("Draft progress", {"pending": pending, "unfinished": unfinished})
    return texts


def mandatory_requirements(root):
    found = []
    for name in ("requirement-register.md", "product-requirements.md"):
        for req, cells in requirement_rows(root / "internal" / name):
            if MANDATORY_RE.search(cells[3]) and not NOT_MANDATORY_RE.search(cells[3]):
                found.append(req)
    return list(dict.fromkeys(found))


def unanswered_homes(root, manifest):
    reqs = mandatory_requirements(root)
    plan = {e["section"]: e for e in entries(manifest, "technical")}
    if not reqs or not plan:
        return reqs, []
    found = []
    for target in MANDATORY_HOMES:
        entry = plan.get(target.split(".")[0])
        if entry is None or not entry.get("include", True):
            found.append((target, "is left out of the technical proposal"))
            continue
        path = chunk_path(root, "technical", entry)
        body = bodies(read(path)).get(target, "") if path.is_file() else ""
        if entry.get("status") == "Not applicable" or body.strip().lower().startswith("not applicable"):
            found.append((target, "is marked Not applicable"))
    return reqs, found


def mandatory_note(target, state, reqs):
    shown = ", ".join(reqs[:5]) + (", ..." if len(reqs) > 5 else "")
    return (f"{target} {state}, but internal/requirement-register.md holds {len(reqs)} mandatory requirement(s) ({shown}). "
            f"{MANDATORY_HOMES[target]} instead.")


def check_mandatory_homes(root, manifest, report):
    reqs, found = unanswered_homes(root, manifest)
    if reqs and entries(manifest, "technical"):
        report.result("Responses to mandatory requirements", [mandatory_note(t, s, reqs) for t, s in found], mandatory=len(reqs))


def output_labels(manifest, report):
    labels = {}
    for audience in AUDIENCES:
        if not entries(manifest, audience):
            continue
        labels[audience, "project"] = manifest["project"]
        plan = manifest.get("submission_order", {}).get(audience)
        if plan is not None:
            values = [plan["title"], *(group["heading"] for group in plan["sections"])]
            values.extend(plan.get("headings", {}).values())
            labels[audience, "submission headings"] = "\n".join(values)
    unresolved = [f"{a} {k}" for (a, k), value in labels.items() if MARKER_RE.search(value)]
    if unresolved:
        report.incomplete("Unresolved markers in output headings", unresolved)
    private = [f"{a} {k}" for (a, k), value in labels.items() if HANDOFF_RE.search(unquote(value))]
    if private:
        report.result("Internal documents in output headings", private)
    return labels


def check_submission_language(manifest, path, errors):
    if str(manifest["language"]).strip().lower() not in {"ar", "arabic", "العربية", "ar-sa"}:
        return
    original = {sub.heading for chapter in parse_template() for sub in chapter.subsections} | set(RENAMED_HEADINGS)
    for level, title in headings(read(path)):
        if level == 3 and title in original:
            errors.append(f"{path.name}: unmapped English heading {title}. Provide the Arabic heading in submission_order.")


def check_outputs(root, manifest, report):
    errors, checked = [], []
    if report.release:
        for path in root.glob("*-PREVIEW.md"):
            errors.append(f"Remove the internal preview {path.name} before release.")
    for audience in AUDIENCES:
        if not entries(manifest, audience):
            continue
        mapped = audience in manifest.get("submission_order", {})
        combined = manifest.get("mode") == "combined"
        for submission in (False, True):
            path = output_path(root, manifest, audience, submission)
            required = mapped if submission else combined
            if not path.is_file():
                if required and report.release:
                    errors.append(f"Missing requested output {path.name}")
                elif report.release and not submission and not mapped:
                    try:
                        render(root, manifest, audience)
                    except ValueError as exc:
                        errors.append(str(exc))
                continue
            checked.append(path.name)
            if submission and report.release:
                check_submission_language(manifest, path, errors)
            try:
                if read(path) != render(root, manifest, audience, submission):
                    errors.append(f"{path.name} differs from the current included chunks and mapping. Regenerate it.")
            except ValueError as exc:
                errors.append(f"{path.name}: {exc}")
    if errors or checked:
        report.result("Current merged and submission drafts", errors, checked=checked)
    else:
        report.add("Current merged and submission drafts", "Not run", "No combined drafts requested or present.")


def release_inventory(root, manifest, report):
    if not report.release or report.failed:
        return
    errors, files = [], []
    registered = {(root / item["file"]).resolve() for item in manifest.get("attachments", [])}
    for audience in AUDIENCES:
        if not entries(manifest, audience):
            continue
        mapped = audience in manifest.get("submission_order", {})
        output = output_path(root, manifest, audience, submission=mapped)
        paths = [output] if output.is_file() else [
            chunk_path(root, audience, entry) for entry in entries(manifest, audience) if entry["include"]]
        proof = [(root / item["file"]).resolve() for item in manifest.get("attachments", []) if item["audience"] == audience]
        for path in paths:
            for link in LINK_RE.finditer(strip_fences(read(path))):
                dest, _ = resolve_link(path, link.group(1))
                if dest and dest not in paths and dest not in proof:
                    errors.append(f"{path.name}: unlisted destination {dest.name}. Register the attachment or fix the link.")
        for path in paths + proof:
            files.append({"audience": audience, "role": "evidence" if path in registered else "response",
                          "file": path.relative_to(root).as_posix(), "sha256": hashlib.sha256(path.read_bytes()).hexdigest()})
    report.result("Release inventory", errors, files=len(files))
    if not errors:
        report.inventory = files


def resolve_link(src: Path, target: str):
    target = target[1:-1] if target.startswith("<") and target.endswith(">") else target
    if re.match(r"^[a-z][a-z0-9+.-]*:", target, re.I):
        return None, None
    path_part, _, fragment = target.partition("#")
    path_part = unquote(path_part)
    dest = src if not path_part else (src.parent / path_part).resolve()
    return dest, unquote(fragment)


def proposal_masters(root):
    return [p for p in root.glob("*-proposal-master.md") if p.is_file() and not p.is_symlink()]


def check_proposal_master(root, manifest, report):
    if not manifest.get("proposal_master_required"):
        return ()
    master = root / master_name(manifest)
    pointer = root / "README.md"
    sections = {entry["file"].replace("\\", "/"): entry for audience in AUDIENCES for entry in entries(manifest, audience)}
    expected = {file for file, entry in sections.items() if entry["include"] and entry["section"].isdigit()}
    expected.add("internal/manifest.json")
    if manifest.get("source_register_required"):
        expected.add("internal/source-register.md")
    handoff = "internal/brd-handoff.md"
    if manifest.get("brd_handoff"):
        expected.add(handoff)
    if (root / CLARIFICATIONS).is_file():
        expected.add(CLARIFICATIONS)
    if (root / TODO).is_file():
        expected.add(TODO)
    errors = []
    for path, required in ((master, expected), (pointer, {master.name})):
        if not path.is_file() or path.is_symlink() or not (text := read(path).strip()):
            errors.append(f"Missing or empty {path.name}")
            continue
        visible = re.sub(r"`+[^`\n]*`+", "code", strip_comments(strip_fences(text)))
        targets = {unquote(m[1].strip("<>").partition("#")[0]).removeprefix("./") for m in INDEX_LINK_RE.finditer(visible)}
        for target in sorted(required - targets):
            errors.append(f"{path.name}: missing link to {target}")
        if path == master:
            if version_of(manifest) >= FIRST_VERSION:
                shown = re.sub(r"\]\([^)]*\)", "]", html.unescape(strip_comments(strip_fences(text))))
                named = named_line(shown, manifest, parse_template())
                if named:
                    errors.append(f"{path.name}: names the client or the service provider in {named[:120]!r}. "
                                  "Write {client} or {service-provider}; the names stay in the manifest.")
            for _, target, cells in section_rows(visible.splitlines()):
                if target in sections and cells[4].strip() != sections[target]["status"]:
                    errors.append(f"{target}: master status {cells[4].strip()!r} differs from manifest {sections[target]['status']!r}. "
                                  "Run proposal_master.py sync <proposal> to update the master.")
                if target in sections:
                    include, reason = inclusion(sections[target])
                    if cells[5].strip() != include:
                        errors.append(f"{target}: master Include in merge {cells[5].strip()!r} differs from manifest {include!r}. "
                                      "Run proposal_master.py sync <proposal> to update the master.")
                    elif include == "No" and cells[6].strip() in ("", "-") and reason != "-":
                        errors.append(f"{target}: master gives no Exclusion reason. Run proposal_master.py sync <proposal> to copy it from the manifest.")
        if handoff in targets and handoff not in required:
            errors.append(f"{path.name}: unexpected link to {handoff}")
    if errors:
        report.incomplete("Proposal master coverage", {"errors": errors[:100], "count": len(errors)})
    else:
        report.result("Proposal master coverage", [], file=master.name, required_links=len(expected))
    return master, pointer


def check_links_and_text(root, md_files, report, master_files=()):
    broken, dashes, checked = [], [], 0
    anchor_cache = {}
    for path in md_files:
        text = read(path)
        if EM_DASH_RE.search(text):
            dashes.append(path.relative_to(root).as_posix())
        for match in LINK_RE.finditer(strip_fences(text)):
            dest, fragment = resolve_link(path, match.group(1))
            if dest is None:
                continue
            checked += 1
            if not dest.exists():
                broken.append({"file": path.relative_to(root).as_posix(), "link": match.group(1)})
                continue
            if fragment and dest.suffix.lower() == ".md":
                if dest not in anchor_cache:
                    anchor_cache[dest] = anchors_of(read(dest))
                if fragment.lower() not in anchor_cache[dest]:
                    broken.append({"file": path.relative_to(root).as_posix(), "link": match.group(1), "error": "anchor not found"})
    evidence = {"checked": checked, "broken": broken}
    if broken and all(root / item["file"] in master_files for item in broken):
        report.incomplete("Local links and anchors resolve", evidence)
    else:
        report.add("Local links and anchors resolve", "Failed" if broken else "Passed", evidence)
    report.add("No em dash", "Failed" if dashes else "Passed", {"files": dashes})


def defined_ids(path: Path, pattern):
    if not path.exists():
        return set()
    ids = set()
    for line in read(path).split("\n"):
        cell = re.match(r"^\|\s*([^|]+?)\s*\|", line)
        if cell:
            ids.update(pattern.findall(cell.group(1)))
        heading = re.match(r"^#{2,6}\s+(.+)$", line)
        if heading:
            ids.update(pattern.findall(heading.group(1)))
    return ids


UNDECIDED_RE = re.compile(
    r"(?:(?:مدة |المدة )?قيد التحديد|غير محدد|unknown|pending|to be determined)[. ]*", re.I)


def complete_plan(row):
    return len(row) >= 7 and all(row) and not any(UNDECIDED_RE.fullmatch(cell) for cell in row)


def check_outcomes(manifest, texts, report):
    if not entries(manifest, "technical"):
        return
    locations, pending = retained_locations(manifest, texts)
    waiting = [label for section, label in (("4", "section 4 (objectives in 4.3)"), ("13", "section 13 (measurement plan in 13.5)"))
               if ("technical", section) in pending]
    if waiting:
        report.incomplete("Business outcome verification", f"Waiting for {' and '.join(waiting)}.")
        return
    source = locations.get(("technical", "4.3"), "")
    expected = set(objective_links(source, []))
    if not expected:
        return
    plan = locations.get(("technical", "13.5"), "")
    errors, measured = [], set()
    for header, rows in tables_in(plan):
        if not any(re.search(r"objective|هدف|اهداف", col) for col in header):
            continue
        for row in rows:
            ids = set(OBJ_RE.findall(" ".join(row)))
            if not ids or not complete_plan(row):
                errors.append("13.5: complete the objective, measure, baseline, target, method, frequency and owner.")
            measured.update(ids)
    for unit in units(plan):
        if unit.startswith("|") or not substantive(unit):
            continue
        cadence = re.search(r"\b(?:daily|weekly|monthly|quarterly|annually|annual|yearly|every|each|per|at launch|"
                            r"at acceptance|after launch|on release|once|during|before|after|عند|بعد|قبل|لكل|كل|"
                            r"يوميا|اسبوعيا|شهريا|سنويا|دوريا)\b", normalize(unit))
        if cadence and len(re.findall(r"[^\W\d_]+", OBJ_RE.sub("", unit))) >= 6:
            measured.update(OBJ_RE.findall(unit))
    for header, rows in tables_in(source):
        if not any(FREQUENCY_RE.search(col) for col in header):
            continue
        for row in rows:
            if complete_plan(row):
                measured.update(OBJ_RE.findall(" ".join(row)))
    for obj in sorted(expected - measured):
        errors.append(f"{obj}: complete the baseline, target, measure, method, source, frequency and owner in 4.3.")
    report.result("Business outcome verification", errors, objectives=len(expected))


def currency_columns(text):
    currency = re.compile(rf"(?<!\w){CURRENCY}(?!\w)", re.I)
    for header, rows in tables_in(text):
        for index, label in enumerate(header):
            if currency.search(label) and any(index < len(row) and re.search(r"\d", row[index]) for row in rows):
                yield label


def has_price(text):
    return bool(PRICE_RE.search(text) or next(currency_columns(text), None))


def handoff_errors(root, manifest, texts, content, blocks):
    errors = []
    if has_price(content):
        errors.append("Remove commercial amounts from the BRD handoff.")
    locations, _ = retained_locations(manifest, texts)
    problems = {row["id"]: row for row in problem_rows(locations.get(("technical", "4.2"), ""), [])}
    objectives = set(objective_links(locations.get(("technical", "4.3"), ""), []))
    deliverables, checks = delivery_ids(locations)
    sources = {item.get("id") for item in manifest["sources"]}
    requirements = {}
    for filename in ("requirement-register.md", "product-requirements.md"):
        path = root / "internal" / filename
        if not path.is_file():
            continue
        for line in read(path).splitlines():
            if line.lstrip().startswith("|"):
                cells = split_row(line)
                for req in REQ_RE.findall(cells[0]):
                    requirements[req] = cells
    selected = manifest.get("handoff_requirements")
    if selected is None:
        selected = [req for req, row in requirements.items() if len(row) > 4 and "technical:" in row[4]]
    if not isinstance(selected, list) or not selected or any(not isinstance(r, str) or r not in requirements for r in selected):
        errors.append("Set a nonempty handoff scope using registered requirement IDs.")
        selected = []
    for pattern, known in ((PRB_RE, set(problems)), (OBJ_RE, objectives), (SRC_RE, sources),
                           (DEL_RE, deliverables), (AT_RE, checks), (REQ_RE, set(selected))):
        for unknown in sorted(set(pattern.findall(content)) - known):
            errors.append(f"Unknown or out-of-scope handoff reference {unknown}")
    rows = [row for _, table in tables_in(blocks[3]) for row in table]
    mapped, excluded = set(), set()
    for row in rows:
        if len(row) < 5 or not all(row[:5]) or not REQ_RE.search(row[0]) or not SRC_RE.search(row[0]):
            errors.append("Each scope row needs the requirement, source, boundary, proposal reference, timing and authority.")
            continue
        if SRC_RE.search(row[4]) and len(re.findall(r"\w+", SRC_RE.sub("", row[4]))) < 3:
            errors.append(f"{row[0]}: include the authorizing clause, date and scope alongside the source ID.")
        if not SRC_RE.search(row[4]) and not re.search(
                r"\b(?:pending|unapproved|proposed|not (?:yet )?authori[sz]ed|excluded|not applicable|awaiting)\b"
                r"|قيد الانتظار|بانتظار|غير معتمد|مستبعد|مقترح|لا ينطبق", row[4], re.I):
            errors.append(f"{row[0]}: cite the authorization source or mark delivery pending.")
        for req in REQ_RE.findall(row[0]):
            if req in mapped:
                errors.append(f"{req}: use a single authoritative handoff scope row.")
            mapped.add(req)
            if re.match(r"^(?:excluded|outside scope|مستبعد|خارج النطاق)\s*[:：]\s*\S", row[3], re.I):
                excluded.add(req)
            record = requirements.get(req, [])
            if len(record) < 6:
                continue
            required_sources = set(SRC_RE.findall(record[1]))
            if required_sources and not required_sources.intersection(SRC_RE.findall(row[0])):
                errors.append(f"{req}: original source differs from the requirement register.")
            if not set(DEL_RE.findall(record[5])) <= set(DEL_RE.findall(row[2])):
                errors.append(f"{req}: include the registered deliverable in the proposal reference.")
            if not set(AT_RE.findall(record[5])) <= set(AT_RE.findall(row[2])):
                errors.append(f"{req}: include the registered acceptance checks in the proposal reference.")
    for req in sorted(set(selected) - mapped):
        errors.append(f"{req}: missing from handoff scope and authority.")
    destinations = set(REQ_RE.findall("\n".join(blocks[5:8])))
    journey_checks, journey_links = {}, {}
    for _, table in tables_in(blocks[4]):
        trace = " ".join(" ".join(row[1:]) for row in table if row and
                         re.search(r"traceability|تتبع", normalize(row[0])))
        acceptance = " ".join(" ".join(row[1:]) for row in table if row and
                              re.search(r"acceptance|قبول", normalize(row[0])))
        for req in REQ_RE.findall(trace):
            journey_checks.setdefault(req, set()).update(AT_RE.findall(acceptance))
            journey_links.setdefault(req, set()).update(PRB_RE.findall(trace) + OBJ_RE.findall(trace))
    for req in sorted(set(selected) - excluded):
        if req not in journey_checks and req not in destinations:
            errors.append(f"{req}: map the obligation to a journey, shared expectation, technical input or open decision.")
        if req in journey_checks:
            row = requirements[req]
            if len(row) > 5 and not set(AT_RE.findall(row[5])) <= journey_checks[req]:
                errors.append(f"{req}: reconcile the acceptance references in the linked journeys.")
            if len(row) > 9 and not set(PRB_RE.findall(row[9]) + OBJ_RE.findall(row[9])) <= journey_links[req]:
                errors.append(f"{req}: reconcile problem and objective references in the linked journeys.")
    expected = set(problems)
    if "handoff_requirements" in manifest:
        expected = {pid for req in selected for cell in requirements[req][9:10] for pid in PRB_RE.findall(cell)}
    seen = set()
    for _, table in tables_in(blocks[1]):
        for row in table:
            if len(row) < 7 or not all(row[:7]) or not PRB_RE.search(row[0]):
                errors.append("Complete every business problem row and include the PRB ID.")
                continue
            for pid in PRB_RE.findall(row[0]):
                seen.add(pid)
                if pid not in problems:
                    continue
                linked = set(OBJ_RE.findall(problems[pid]["objective"]))
                if set(OBJ_RE.findall(row[5])) != linked or not linked <= set(OBJ_RE.findall(blocks[2])):
                    errors.append(f"{pid}: reconcile the handoff objective links and business need with 4.2 and 4.3.")
                if not linked and not re.search(r"outside proposed scope|خارج (?:ال)?نطاق", row[5], re.I):
                    errors.append(f"{pid}: retain its outside-scope reason.")
                if not set(SRC_RE.findall(problems[pid]["evidence"])) <= set(SRC_RE.findall(row[3])):
                    errors.append(f"{pid}: carry the problem evidence sources into the impact field.")
    for pid in sorted(expected - seen):
        errors.append(f"{pid}: missing from the business problems table.")
    if len(re.findall(r"(?m)^[ \t]*[-*] \[[xX]\]", blocks[-1])) < 5:
        errors.append("Complete the handoff review checklist.")
    if not re.search(rf"(?<![\w.]){re.escape(manifest['baseline'])}(?![\w-]|\.\d)", blocks[0]):
        errors.append("Record the current proposal baseline in the handoff.")
    return errors


def check_handoff(root, manifest, texts, report):
    if not manifest.get("brd_handoff"):
        return
    path = root / "internal" / "brd-handoff.md"
    template = asset_text(TEMPLATE_PATH.parent / "internal" / "brd-handoff.md").lstrip("\ufeff")
    if not path.is_file():
        report.incomplete("Internal BRD handoff", "Requested but not yet produced.")
        return
    text = read(path)
    remaining = sorted(set(re.findall(r"\[[^\]\n]+\]", template)).intersection(re.findall(r"\[[^\]\n]+\]", text)))
    expected = [h for level, h in headings(template) if level == 2]
    sections = re.split(r"^##[ \t]+(.+?)[ \t]*$", strip_fences(text), flags=re.M)
    actual, blocks = sections[1::2], sections[2::2]
    empty = [name for name, content in zip(actual, blocks) if unfilled(content)]
    errors = []
    if actual == expected and not remaining and not empty:
        errors = handoff_errors(root, manifest, texts, text, blocks)
    if remaining or actual != expected or empty or errors or MARKER_RE.search(text):
        report.incomplete("Internal BRD handoff", {"unfilled": remaining, "empty_sections": empty, "errors": errors,
                                                 "expected_order": expected, "found": actual,
                                                 "draft_markers": bool(MARKER_RE.search(text))})
    else:
        report.add("Internal BRD handoff", "Passed", "Reconciled IDs and baseline. Confirm scope and authority with the sources.")


def check_attachments(root, manifest, report):
    errors, pending, available, paths = [], [], set(), set()
    private = [root / "README.md", root / "proposal-master.md", root / CLARIFICATIONS, root / TODO, *proposal_masters(root)]
    if manifest.get("attachments"):
        private.extend((root / "internal").rglob("*"))
    private_hashes = {hashlib.sha256(p.read_bytes()).hexdigest() for p in private if p.is_file() and not p.is_symlink()}
    for item in manifest.get("attachments", []):
        ref, audience, file = item.get("id"), item.get("audience"), item.get("file")
        if not isinstance(ref, str) or not re.fullmatch(r"EV-\d{3,}", ref) or audience not in AUDIENCES or not entries(manifest, audience):
            errors.append(f"Invalid attachment ID or audience {ref}, {audience}")
            continue
        key = (audience, ref)
        if key in available:
            errors.append(f"Duplicate attachment {key}")
        available.add(key)
        if not file:
            pending.append(ref)
            continue
        path = (root / file).resolve()
        if ((root / audience / "attachments") not in path.parents or path in paths
                or path != (root / file) or HANDOFF_RE.search(unquote(str(file)))
                or path.name.upper().endswith("-PREVIEW.MD")):
            errors.append(f"{ref}: invalid attachment path")
        elif not path.is_file() or not path.stat().st_size or item.get("verified") is not True:
            pending.append(ref)
        else:
            paths.add(path)
            digest = hashlib.sha256(path.read_bytes()).hexdigest()
            if audience == "technical" and PRICE_RE.search(str(file)):
                errors.append(f"{ref}: possible price in technical attachment name")
            if path.stat().st_nlink != 1 or digest in private_hashes:
                errors.append(f"{ref}: private or linked evidence file. Use a standalone approved file.")
            if digest != str(item.get("sha256", "")).lower():
                pending.append(f"{ref}: verified SHA-256 absent or changed. Recheck the file and record its hash.")
            if path.suffix.lower() in {".md", ".txt", ".csv", ".tsv", ".html", ".xml", ".json"}:
                content = read(path)
                if HANDOFF_RE.search(unquote(content)):
                    errors.append(f"{ref}: internal proposal document in attachment")
                if audience == "technical" and has_price(content):
                    errors.append(f"{ref}: possible price in technical attachment")
    report.result("Audience attachment locations", errors, listed=len(available))
    if pending:
        report.incomplete("Missing or unverified bid evidence", pending)
    return available


def check_client_ids(root, manifest, texts, report):
    found = []
    for audience in AUDIENCES:
        for entry in entries(manifest, audience):
            path = chunk_path(root, audience, entry)
            key = audience, entry["section"]
            if not entry["include"] or (key not in texts and not path.is_file()):
                continue
            text = strip_comments(MARKER_LINK_RE.sub("", texts[key] if key in texts else read(path)))
            ids = sorted(set(SRC_RE.findall(text)) | set(REQ_ID_RE.findall(text)) | set(CLIENT_ID_RE.findall(text)))
            if ids:
                found.append(f"{entry['file']}: {', '.join(ids)}. Cite the client's own document title, clause or page "
                             "and keep the ID in the registers.")
    if found:
        report.incomplete("Internal source and requirement IDs in client text", found)


def internal_records(text):
    text = strip_comments(MARKER_LINK_RE.sub("", text))
    return list(dict.fromkeys([m[0] for m in INTERNAL_FILE_RE.finditer(unquote(text))] + RECORD_ID_RE.findall(text)))


def check_internal_records(root, manifest, texts, report):
    found = []
    for audience in AUDIENCES:
        for entry in entries(manifest, audience):
            path = chunk_path(root, audience, entry)
            key = audience, entry["section"]
            if not entry["include"] or (key not in texts and not path.is_file()):
                continue
            hits = internal_records(texts[key] if key in texts else read(path))
            if hits:
                found.append(f"{entry['file']}: {', '.join(hits)}. Keep internal file names and decision or check IDs "
                             "in the internal records; state the decision itself in client text.")
    if found:
        report.incomplete("Internal record names and IDs in client text", found)


def record_columns(root, report):
    from init_proposal import REGISTERS, record_table
    found = []
    for name, heading, _ in REGISTERS:
        path = root / "internal" / name
        if name == "requirement-register.md" or not path.is_file():
            continue
        tables = tables_in(read(path))
        if not tables:
            continue
        expected = [normalize(c) for c in split_row(record_table(heading).splitlines()[0])]
        missing = [c for c in expected if c not in tables[0][0]]
        if missing:
            found.append(f"internal/{name}: no column {', '.join(missing)}. Use the columns in the skill's references/records.md, {heading}.")
    if found:
        report.add("Internal record columns for manual review", "Not run", {"count": len(found), "files": found})
    else:
        report.add("Internal record columns for manual review", "Passed", {"count": 0})


def check_placeholders(manifest, texts, report):
    found = []
    for audience in AUDIENCES:
        for entry in entries(manifest, audience):
            text = texts.get((audience, entry["section"]))
            if text is None:
                continue
            for where, value in bodies(text).items():
                for token in dict.fromkeys(placeholders(value)):
                    fix = ("Fill in the name with set_service_provider.py before release." if token.lower() == SERVICE_PROVIDER else
                           "Replace it with the approved value, or use a [NEEDS CLARIFICATION Q-NNN: question] marker while it is open.")
                    found.append(f"{entry['file']}{' ' + where if where else ''}: placeholder {token}. {fix}")
    if found:
        report.incomplete("Placeholders in client text", found)


def check_ids(root, manifest, texts, attachments, labels, report, buyer_ids=None, asked=None):
    buyer_ids, asked = buyer_ids or {}, asked or {}
    internal = root / "internal"
    registered = {i for t in defined_ids(internal / "open-items.md", QID_RE) | defined_ids(internal / "decision-log.md", QID_RE) for i in qids(t)}
    registered |= set(buyer_ids)
    client = list(texts.values())
    for audience in AUDIENCES:
        for entry in entries(manifest, audience):
            path = chunk_path(root, audience, entry)
            if entry["include"] and (audience, entry["section"]) not in texts and path.is_file():
                client.append(strip_comments(read(path)))
    for item in manifest.get("attachments", []):
        path = root / str(item.get("file") or "")
        if item.get("file") and path.is_file() and path.suffix.lower() in {".md", ".txt", ".csv", ".tsv", ".html", ".xml", ".json"}:
            client.append(read(path))
    scan = client + list(labels.values()) + [read(p) for p in proposal_masters(root)]
    if manifest.get("brd_handoff") and (internal / "brd-handoff.md").is_file():
        scan.append(read(internal / "brd-handoff.md"))
    used = {i for text in scan for i in qids(text)}
    report.result("Clarification IDs resolve", sorted(used - registered), registered=len(registered), used=len(used))
    internal_only = registered - set(asked)
    leaked = sorted({i for text in client for i in qids(MARKER_LINK_RE.sub("", text))} & internal_only)
    if leaked and ((root / CLARIFICATIONS).is_file() or defined_ids(internal / "open-items.md", QID_RE)):
        report.incomplete("Internal question IDs in client text", [f"{i}: the buyer never received this question. Remove the ID; cite the tender or addendum instead, or ask the buyer under this ID." for i in leaked])
    if manifest.get("technical"):
        locations, _ = retained_locations(manifest, texts)
        rows = problem_rows(locations.get(("technical", "4.2"), ""), [])
        unresolved = []
        for row in rows:
            evidence = row["evidence"]
            questions = sorted(qids(evidence))
            if (questions and not cites_source(QID_RE.sub("", evidence))
                    and not all(buyer_ids.get(q) == "Applied" for q in questions)
                    and not ASSUMPTION_RE.search(normalize(evidence))):
                unresolved.append(f"{row['id']}: a clarification alone does not establish a fact. Cite the answer or label the assumption.")
        if unresolved:
            report.incomplete("Problem evidence awaiting confirmation", unresolved)
    check_requirements(root, manifest, texts, attachments, report)


def check_sources(root, manifest, report):
    errors = []
    expected = {}
    for src in manifest["sources"]:
        ref = src.get("id", "")
        digest = str(src.get("sha256", "")).lower()
        path = (root / src.get("path", "")).resolve()
        if not isinstance(ref, str) or not SRC_RE.fullmatch(ref) or ref in expected:
            errors.append(f"Missing, malformed or duplicate source ID {ref!r}")
        else:
            expected[ref] = (digest, path if manifest.get("source_register_required") else None)
        if not path.is_file():
            errors.append(f"Missing source {path}")
        elif hashlib.sha256(path.read_bytes()).hexdigest() != digest:
            errors.append(f"Missing or changed source hash for {path.name}")
    if manifest["sources"]:
        report.result("Source integrity", errors, sources=len(manifest["sources"]))
    else:
        report.incomplete("Source integrity", "No sources recorded")
    register = root / "internal" / "source-register.md"
    if register.is_file():
        check_source_register(register, expected, report)
    elif manifest.get("source_register_required"):
        report.incomplete("Source register reconciliation", "Missing internal/source-register.md")


def check_source_register(register, expected, report):
    errors, seen = [], set()
    for header, rows in tables_in(strip_fences(read(register))):
        if len(header) != 9:
            continue
        for row in rows:
            ref = row[0]
            if ref in seen:
                errors.append(f"Duplicate source ID {ref}")
            seen.add(ref)
            if ref not in expected:
                errors.append(f"Source ID {ref!r} missing from manifest")
            elif len(row) != 9:
                errors.append(f"{ref} needs nine columns")
            else:
                digest, path = expected[ref]
                if row[-1].lower() != digest:
                    errors.append(f"{ref} SHA-256 differs from manifest")
                if path and row[1]:
                    label = row[1].strip("`").replace(r"\|", "|").replace("\\", "/")
                    archive = re.match(r"^(.+\.(?:zip|7z|rar|tar|tgz|tar\.gz))\s*(?:!|::|#|>|/)\s*.+$", label, re.I)
                    if (register.parent.parent / label).resolve() != path and (
                            not archive or (register.parent.parent / archive[1]).resolve() != path):
                        errors.append(f"{ref} path differs from manifest: {row[1]}")
                if any(cell.casefold() in ("", "pending") for cell in row[1:-1]):
                    errors.append(f"{ref} has blank or Pending fields")
    for ref in sorted(expected.keys() - seen):
        errors.append(f"Missing source ID {ref} in register")
    if errors:
        report.incomplete("Source register reconciliation", {"file": register.name, "errors": errors[:100], "count": len(errors)})
    else:
        report.result("Source register reconciliation", [], sources=len(seen))


def check_price_separation(root, manifest, texts, report):
    hits = []
    reviewed = {(r["section"], r["sha256"]) for r in manifest.get("price_reviews", [])
                if r.get("section") and r.get("sha256") and str(r.get("reason") or "").strip()}
    for (audience, section), text in texts.items():
        if audience != "technical":
            continue
        digest = hashlib.sha256(text.encode("utf-8")).hexdigest()
        if SECTION_ID_RE.fullmatch(section) and (section, digest) in reviewed:
            continue
        for label in currency_columns(text):
            hits.append({"section": section, "currency_column": label, "sha256": digest})
        for m in PRICE_RE.finditer(text):
            hits.append({"section": section, "line": text.count("\n", 0, m.start()) + 1,
                         "text": m.group(0), "sha256": digest})
    if hits:
        report.incomplete("Technical price warnings", {"hits": hits[:100], "count": len(hits)})
    else:
        report.add("Technical price warnings", "Passed", "No unreviewed matches.")


def check_tables(root, md_files, report):
    errors = []
    for path in md_files:
        block = []
        lines = strip_fences(read(path)).split("\n") + [""]
        for n, line in enumerate(lines, 1):
            if line.lstrip().startswith("|"):
                block.append((n, line))
                continue
            if len(block) >= 2:
                cols = lambda l: len(re.split(r"(?<!\\)\|", re.sub(r"`[^`]*`", "", l.strip()).strip("|")))
                width = cols(block[0][1])
                for ln, row in block[1:]:
                    if cols(row) != width:
                        errors.append({"file": path.relative_to(root).as_posix(), "line": ln, "expected": width, "found": cols(row)})
            block = []
    report.add("Markdown table column consistency", "Failed" if errors else "Passed", {"errors": errors[:100], "error_count": len(errors)})


def check_template_assets(report):
    expected = expected_chunk_files(parse_template(TEMPLATE_PATH))
    drift = [n for n, t in expected.items() if not (CHUNKS_DIR / n).exists() or (CHUNKS_DIR / n).read_text(encoding="utf-8") != t]
    drift.extend(sorted(p.name for p in CHUNKS_DIR.glob("*.md") if p.name not in expected))
    report.add("Template chunks match proposal-template.md", "Failed" if drift else "Passed", {"drift": drift})


def validate(root, manifest, report):
    sections = {s.number: s for s in parse_template()}
    check_template_assets(report)
    check_manifest(root, manifest, sections, report)
    if report.failed:
        return
    texts = check_chunks(root, manifest, sections, report)
    check_mandatory_homes(root, manifest, report)
    labels = output_labels(manifest, report)
    check_problem_framing(manifest, texts, report, MARKETING_RE)
    check_delivery_boundaries(manifest, texts, report)
    check_editorial(root, manifest, texts, report)
    check_outputs(root, manifest, report)
    master_files = check_proposal_master(root, manifest, report)
    check_outcomes(manifest, texts, report)
    check_handoff(root, manifest, texts, report)
    attachments = check_attachments(root, manifest, report)
    buyer_ids, asked = check_clarifications(root, manifest, sections, report)
    check_ids(root, manifest, texts, attachments, labels, report, buyer_ids, asked)
    check_client_ids(root, manifest, texts, report)
    check_internal_records(root, manifest, texts, report)
    record_columns(root, report)
    check_todo(root, manifest, report)
    check_placeholders(manifest, texts, report)
    check_sources(root, manifest, report)
    check_price_separation(root, manifest, {**texts, **labels}, report)
    files = [p for p in (root / "internal").glob("*.md") if p.is_file()]
    files += proposal_masters(root)
    if report.release:
        empty = [p.name for p in files if not read(p).strip() and
                 (p.name.endswith(("-register.md", "-proposal-master.md")) or p.name == "review-checklist.md")]
        if empty:
            report.result("Internal review records", [f"Complete the empty record {name}." for name in empty])
    for name in ("README.md", CLARIFICATIONS, TODO):
        if (root / name).is_file():
            files.append(root / name)
    files += sorted(p for p in root.glob(EXPORT_GLOB) if p.is_file())
    for audience in AUDIENCES:
        for entry in entries(manifest, audience):
            if (audience, entry["section"]) in texts:
                files.append(chunk_path(root, audience, entry))
        if entries(manifest, audience):
            for submission in (False, True):
                path = output_path(root, manifest, audience, submission)
                if path.is_file():
                    files.append(path)
    check_links_and_text(root, files, report, master_files)
    check_tables(root, files, report)
    release_inventory(root, manifest, report)


def main() -> int:
    console()
    parser = argparse.ArgumentParser(description="Check draft mechanics or run stricter release checks.")
    parser.add_argument("proposal_dir")
    parser.add_argument("--out", help="JSON report path, default internal/validation-results.json")
    parser.add_argument("--release", action="store_true", help="Fail on incomplete coverage, unreviewed evidence or open warnings.")
    args = parser.parse_args()
    root = Path(args.proposal_dir).resolve()
    manifest_path = root / "internal" / "manifest.json"
    if not root.is_dir():
        parser.error(f"Proposal folder not found: {root}. Pass the folder that holds internal/manifest.json.")
    if not manifest_path.is_file():
        parser.error(f"Missing {manifest_path}. Create the proposal with init_proposal.py, or, for an older layout, "
                     "migrate a copy per references/manifest.md.")
    report = Report(args.release)
    manifest = {}
    try:
        manifest = read_manifest(manifest_path)
        validate(root, manifest, report)
    except (ValueError, OSError, TypeError, KeyError, AttributeError) as exc:
        report.result("Input format and paths", [str(exc)])
    status = "Passed mechanical checks"
    if report.failed:
        status = "Failed mechanical checks"
    elif any(c["result"] == "Partial" for c in report.checks):
        status = "Incomplete draft checks"
    result = {
        "checked_at_utc": datetime.now(timezone.utc).strftime("%Y-%m-%d %H:%M:%S UTC"),
        "checker": f"proposal-unifier scripts/validate_proposal.py v{VERSION}",
        "proposal": manifest.get("project"),
        "baseline": manifest.get("baseline"),
        "status": status,
        "mode": "release" if args.release else "draft",
        "checks": report.checks,
        "release_inventory": report.inventory if report.release and not report.failed else [],
        "limitations": LIMITATIONS,
    }
    out = Path(args.out) if args.out else root / "internal" / "validation-results.json"
    out.parent.mkdir(parents=True, exist_ok=True)
    out.write_text(json.dumps(result, indent=2, ensure_ascii=False) + "\n", encoding="utf-8", newline="\n")
    for c in report.checks:
        print(f"{c['result']:<8} {c['check']}")
    print(f"{result['status']} -> {out}")
    return 1 if report.failed else 0


if __name__ == "__main__":
    sys.exit(main())
