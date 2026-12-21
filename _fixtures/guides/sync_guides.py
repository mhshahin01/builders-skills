import argparse
import hashlib
import html
import json
import re
import shutil
import subprocess
import sys
import tempfile
import zipfile
from datetime import datetime, timezone
from pathlib import Path

REPO = Path(__file__).resolve().parents[2]
SKILLS = {
    "brd-unifier": "brd",
    "pre-brd-unifier": "pre-brd",
    "sdd-unifier": "sdd",
    "pre-sdd-unifier": "pre-sdd",
    "lld-unifier": "lld",
    "impl-unifier": "impl",
    "business-reviewer-unifier": "business-reviewer",
    "tutorialize-unifier": "tutorialize",
    "proposal-unifier": "proposal",
}
VERSION = re.compile(r"^Version (\d+\.\d+) \(\d{4}-\d{2}-\d{2}\)\.", re.M)
HASH = re.compile(r"[0-9a-f]{40}")
DESIGNS = ("design-a", "design-b")
PRIVATE = re.compile(r"(?<![A-Za-z])[A-Z]:[\\/]|[\w.+-]+@[\w-]+\.[A-Za-z]{2,}")
DASHES = ("\u2013", "\u2014")


def skill_dir(name):
    for key, guide in SKILLS.items():
        if name in (key, guide):
            return key
    raise SystemExit(f"unknown skill: {name}")


def guides_dir(repo, skill):
    return repo / skill / "guides"


def readme_version(repo, skill):
    m = VERSION.search((repo / skill / "README.md").read_text(encoding="utf-8"))
    if not m:
        raise SystemExit(f"{skill}: README.md has no 'Version X.Y (YYYY-MM-DD).' line")
    return m.group(1)


def sync_point(repo, skill, synced):
    path = f"{skill}/guides/SYNCED.json"
    point = synced["commit"]
    if not git(repo, "status", "--porcelain", "--", path).strip():
        point = git(repo, "log", "-1", "--format=%H", "--", path).strip() or point
    if not HASH.fullmatch(str(point)):
        raise SystemExit(f"{skill}: SYNCED.json commit is not a full commit hash")
    return point


def sha256(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def git(repo, *args):
    res = subprocess.run(["git", "-C", str(repo), *args], capture_output=True, encoding="utf-8")
    if res.returncode:
        raise SystemExit(f"git {' '.join(args)} failed: {res.stderr.strip()}")
    return res.stdout


def load_synced(repo, skill):
    path = guides_dir(repo, skill) / "SYNCED.json"
    if not path.is_file():
        raise SystemExit(f"{path.relative_to(repo).as_posix()} not found; run update first")
    return json.loads(path.read_text(encoding="utf-8"))


def load_terms(path):
    deny, allow = [], []
    for line in Path(path).read_text(encoding="utf-8").splitlines():
        line = line.strip()
        if not line or line.startswith("#"):
            continue
        if line.startswith("allow "):
            allow.append(line[6:].strip())
        else:
            deny.append(line)
    words = "|".join(re.escape(t) for t in sorted(deny, key=len, reverse=True))
    return re.compile(r"(?i)(?<![A-Za-z])(" + words + r")(?![A-Za-z])"), [a.lower() for a in allow]


def office_texts(path):
    with zipfile.ZipFile(path) as z:
        for name in z.namelist():
            data = z.read(name)
            if name.endswith((".xml", ".rels")):
                yield name, html.unescape(data.decode("utf-8", "replace")), False
            else:
                yield name, data.decode("latin-1"), True


def scan_terms(path, terms):
    pattern, allow = terms
    hits, allowed = [], []
    for name, text, binary in office_texts(path):
        for m in pattern.finditer(text):
            if binary and len(m.group(1)) < 5:
                continue
            around = re.sub(r"<[^>]+>", "", text[max(0, m.start() - 400):m.end() + 400]).lower()
            if not binary and any(a in around and m.group(1).lower() in a for a in allow):
                allowed.append(f"{name}: {m.group(1)!r} in an allowed phrase")
                continue
            hits.append(f"{name}: {m.group(1)!r}")
        if not binary:
            hits += [f"{name}: private path or email {m.group(0)!r}" for m in PRIVATE.finditer(text)]
    return sorted(set(hits)), sorted(set(allowed))


def static_checks(path):
    problems = []
    with zipfile.ZipFile(path) as z:
        names = z.namelist()
        if any("thumbnail" in n.lower() for n in names):
            problems.append("has a preview thumbnail")
        if path.suffix == ".docx":
            settings = z.read("word/settings.xml").decode("utf-8") if "word/settings.xml" in names else ""
            if "updateFields" in settings:
                problems.append("settings.xml asks Word to update fields")
            for n in names:
                if n.startswith("word/") and n.endswith(".xml") and "w:dirty=" in z.read(n).decode("utf-8", "replace"):
                    problems.append(f"{n} has w:dirty")
            doc = z.read("word/document.xml").decode("utf-8")
            problems += toc_links(doc)
    return problems


def toc_links(doc):
    paras = re.findall(r"<w:p\b.*?</w:p>", doc, re.S)
    entries = [p for p in paras if re.search(r'<w:pStyle w:val="TOC\d"/>', p) and re.search(r"<w:t[ >]", p)]
    if not entries:
        return ["no table of contents entries found"]
    marks = set(re.findall(r'<w:bookmarkStart [^>]*w:name="([^"]+)"', doc))
    problems = []
    for p in entries:
        anchor = re.search(r'<w:hyperlink [^>]*w:anchor="([^"]+)"', p)
        text = "".join(re.findall(r"<w:t(?: [^>]*)?>([^<]*)</w:t>", p))
        if not anchor:
            problems.append(f"TOC entry not clickable: {html.unescape(text)[:60]}")
        elif anchor.group(1) not in marks:
            problems.append(f"TOC entry links to a missing bookmark: {anchor.group(1)}")
    return problems


def word_toc_check(files, tools, scratch):
    docs = [f for f in files if f.suffix == ".docx"]
    if not docs:
        return []
    work = Path(tempfile.mkdtemp(prefix="toc-check-", dir=scratch))
    copies = []
    for k, f in enumerate(docs):
        dst = work / f"c{k:02d}" / f.name
        dst.parent.mkdir(parents=True)
        shutil.copy(f, dst)
        copies.append(dst)
    res = subprocess.run([sys.executable, "-X", "utf8", "-B", str(Path(tools) / "toc_pages.py"), *map(str, copies), "--profile", str(work / "lo"), "--scratch", str(work / "s"), "--engine", "word"], capture_output=True, encoding="utf-8")
    if res.returncode:
        return [f"toc_pages failed: {(res.stdout + res.stderr).strip()[-300:]}"]
    problems = []
    for f, c in zip(docs, copies):
        with zipfile.ZipFile(f) as a, zipfile.ZipFile(c) as b:
            if a.read("word/document.xml") != b.read("word/document.xml"):
                problems.append(f"{f.name}: TOC page numbers differ from Word")
    shutil.rmtree(work, ignore_errors=True)
    return problems


def validate(files, validator, references):
    problems = []
    for f in files:
        ref = references.get(f)
        extra = ["--original", str(ref)] if ref else []
        res = subprocess.run([sys.executable, "-X", "utf8", "-B", str(validator), str(f), *extra], capture_output=True, encoding="utf-8")
        if res.returncode:
            problems.append(f"{f.parent.name}/{f.name}: validate failed" + (" against its reference" if ref else "") + f": {(res.stdout + res.stderr).strip()[-300:]}")
    return problems


def references(files, *roots):
    out = {}
    for f in files:
        for root in roots:
            if root and (Path(root) / f.parent.name / f.name).is_file() and (Path(root) / f.parent.name / f.name).resolve() != f.resolve():
                out[f] = Path(root) / f.parent.name / f.name
                break
    return out


def check_files(files, args, label, refs=None):
    problems, notes = [], []
    terms = load_terms(args.terms) if args.terms else None
    for f in files:
        for p in static_checks(f):
            problems.append(f"{label}/{f.parent.name}/{f.name}: {p}")
        if terms:
            hits, allowed = scan_terms(f, terms)
            problems += [f"{label}/{f.parent.name}/{f.name}: {h}" for h in hits]
            notes += [f"{label}/{f.parent.name}/{f.name}: {a}" for a in allowed]
    if not terms:
        notes.append("names scan skipped (no --terms)")
    if args.validate:
        problems += [f"{label}: {p}" for p in validate(files, args.validate, refs or {})]
    else:
        notes.append("validate skipped (no --validate)")
    if args.tools:
        scratch = Path(args.scratch) if args.scratch else Path(tempfile.mkdtemp(prefix="guides-"))
        scratch.mkdir(parents=True, exist_ok=True)
        problems += [f"{label}: {p}" for p in word_toc_check(files, args.tools, scratch)]
    else:
        notes.append("Word TOC page check skipped (no --tools)")
    return problems, notes


def text_problems(path):
    text = path.read_text(encoding="utf-8")
    out = [f"{path.name}: has U+{ord(d):04X}" for d in DASHES if d in text]
    out += [f"{path.name}: private path or email {m.group(0)!r}" for m in PRIVATE.finditer(text)]
    return out


def cmd_check(args):
    repo = Path(args.repo)
    skills = list(SKILLS) if args.skill == "all" else [skill_dir(args.skill)]
    total = 0
    for skill in skills:
        gdir = guides_dir(repo, skill)
        synced = load_synced(repo, skill)
        problems = text_problems(gdir / "SYNCED.json")
        listed = {f["path"]: f for f in synced["files"]}
        present = {p.relative_to(gdir).as_posix() for p in gdir.rglob("*") if p.is_file() and p.name != "SYNCED.json"}
        problems += [f"not listed in SYNCED.json: {p}" for p in sorted(present - set(listed))]
        problems += [f"missing: {p}" for p in sorted(set(listed) - present)]
        for p in sorted(present & set(listed)):
            if sha256(gdir / p) != listed[p]["sha256"]:
                problems.append(f"changed since sync: {p}")
        files = [gdir / p for p in sorted(present)]
        more, notes = check_files(files, args, skill, references(files, Path(args.baseline) / SKILLS[skill] if args.baseline else None))
        problems += more
        version = readme_version(repo, skill)
        if version != synced.get("version"):
            problems.append(f"README.md version {version} differs from SYNCED.json version {synced.get('version')}; run update")
        point = sync_point(repo, skill, synced)
        if git(repo, "log", "--format=%H", f"{point}..HEAD", "--", skill, f":(exclude){skill}/guides").strip():
            notes.append(f"skill has commits after {point[:7]}; run compare")
        print(f"{skill}: {len(files)} files, {len(problems)} problems")
        for p in problems:
            print("  -", p)
        for n in notes:
            print("  note:", n)
        total += len(problems)
    print("problems:", total)
    return 1 if total else 0


def section_titles(build, guide):
    spec = Path(build) / guide / "deck-spec-EN.json" if build else None
    if not spec or not spec.is_file():
        return {}
    return {s["n"]: s["title"] for s in json.loads(spec.read_text(encoding="utf-8")).get("sections", [])}


def map_file(rel, titles):
    name = rel.split("/")[-1]
    m = re.match(r"(\d{2})-", name)
    if m and ("/chunks/" in f"/{rel}" or "template-chunks/" in rel):
        title = titles.get(m.group(1))
        return f"Word section {m.group(1)}" + (f" ({title})" if title else "") + " and its deck slide"
    if name in ("TEMPLATE-COMBINED.md", "proposal-template.md"):
        return "Word template: every section"
    if rel == "SKILL.md":
        return "deck intro slides (modes, steps, hard blocks, checks) and the Word guide pages"
    if rel == "README.md":
        return "deck intro slides (files, outputs, versions)"
    if rel.startswith("scripts/"):
        return "deck slides that name scripts, options and checks"
    if rel.startswith("tests/"):
        return "no guide change expected (tests)"
    if rel.startswith("assets/deck-template/"):
        return "deck slides on client decks"
    return "unmapped: read the change"


def cmd_compare(args):
    repo = Path(args.repo)
    skill = skill_dir(args.skill)
    guide = SKILLS[skill]
    synced = load_synced(repo, skill)
    base = sync_point(repo, skill, synced)
    changed = []
    for line in git(repo, "diff", "--name-status", base, "--", skill, f":(exclude){skill}/guides").splitlines():
        status, *paths = line.split("\t")
        changed.append((status[0], paths[-1]))
    for line in git(repo, "ls-files", "--others", "--exclude-standard", "--", skill, f":(exclude){skill}/guides").splitlines():
        changed.append(("?", line))
    titles = section_titles(args.build, guide)
    rows = []
    for status, path in changed:
        rel = path[len(skill) + 1:]
        if rel.startswith("guides/"):
            continue
        rows.append((status, rel, map_file(rel, titles)))
    print(f"{skill}: synced at {base[:7]} on {synced['date']}, {len(rows)} changed file(s)")
    for status, rel, where in sorted(rows, key=lambda r: r[1]):
        print(f"  {status} {rel} -> {where}")
    return 0


def build(guide, args, out):
    cmd = [sys.executable, "-X", "utf8", "-B", str(Path(args.tools) / "build_pack.py"), guide, "--repo", str(out), "--build", str(args.build)]
    res = subprocess.run(cmd, capture_output=True, encoding="utf-8")
    if res.returncode:
        raise SystemExit(f"build_pack failed:\n{res.stdout}\n{res.stderr}")
    print(res.stdout.strip())


def cmd_update(args):
    repo = Path(args.repo)
    skill = skill_dir(args.skill)
    guide = SKILLS[skill]
    version = readme_version(repo, skill)
    if not args.terms:
        raise SystemExit("update needs --terms")
    scratch = Path(args.scratch) if args.scratch else Path(tempfile.mkdtemp(prefix="guides-"))
    out = scratch / f"out-{guide}"
    if out.exists():
        shutil.rmtree(out)
    build(guide, args, out)
    files = sorted(p for d in DESIGNS for p in (out / d).iterdir() if p.suffix in (".docx", ".pptx"))
    args.scratch = str(scratch)
    gdir = guides_dir(repo, skill)
    refs = references(files, Path(args.baseline) / guide if args.baseline else None)
    problems, notes = check_files(files, args, skill, refs)
    for n in notes:
        print("note:", n)
    if problems:
        for p in problems:
            print("  -", p)
        raise SystemExit(f"{len(problems)} problems; guides/ left unchanged")
    for d in DESIGNS:
        if (gdir / d).exists():
            shutil.rmtree(gdir / d)
        shutil.copytree(out / d, gdir / d)
    dirty = git(repo, "status", "--short", "--", skill).splitlines()
    record = {
        "skill": skill,
        "version": version,
        "commit": git(repo, "log", "-1", "--format=%H", "--", skill).strip(),
        "date": datetime.now(timezone.utc).date().isoformat(),
        "files": [{"path": p.relative_to(gdir).as_posix(), "bytes": p.stat().st_size, "sha256": sha256(p)} for p in sorted(gdir.rglob("*")) if p.is_file() and p.name != "SYNCED.json"],
    }
    (gdir / "SYNCED.json").write_text(json.dumps(record, indent=2) + "\n", encoding="utf-8", newline="\n")
    print(f"{skill}: {len(record['files'])} files in {gdir.relative_to(repo).as_posix()}, commit {record['commit'][:7]}")
    for line in dirty:
        if "/guides/" not in line:
            print("note: uncommitted skill change used:", line.strip())
    return 0


def main():
    ap = argparse.ArgumentParser(description="Keep each skill's guides/ folder in step with the skill.")
    ap.add_argument("--repo", default=str(REPO))
    sub = ap.add_subparsers(dest="cmd", required=True)
    c = sub.add_parser("compare")
    c.add_argument("skill")
    c.add_argument("--build")
    u = sub.add_parser("update")
    u.add_argument("skill")
    u.add_argument("--tools", required=True)
    u.add_argument("--build", required=True)
    k = sub.add_parser("check")
    k.add_argument("skill")
    k.add_argument("--tools")
    for p in (u, k):
        p.add_argument("--terms")
        p.add_argument("--validate")
        p.add_argument("--baseline")
        p.add_argument("--scratch")
    args = ap.parse_args()
    sys.stdout.reconfigure(encoding="utf-8")
    return {"compare": cmd_compare, "update": cmd_update, "check": cmd_check}[args.cmd](args)


if __name__ == "__main__":
    sys.exit(main())
