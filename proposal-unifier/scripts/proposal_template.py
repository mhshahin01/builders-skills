import re
import unicodedata
from dataclasses import dataclass, field
from pathlib import Path

from proposal_master import render_master

SKILL_ROOT = Path(__file__).resolve().parent.parent
TEMPLATE_PATH = SKILL_ROOT / "assets" / "proposal-template.md"
CHUNKS_DIR = SKILL_ROOT / "assets" / "proposal-template-chunks"

SECTION_RE = re.compile(r"^## (\d+)\. (.+)$")
SUBSECTION_RE = re.compile(r"^### (\d+\.\d+) (.+)$")
TAG_RE = re.compile(r"^\*\*Tag:\*\* \S.*$")
SERVICE_PROVIDER = "{service-provider}"
COMMENT_RE = re.compile(r"<!--.*?-->", re.S)
FENCE_RE = re.compile(r"^\s*(```|~~~)")


@dataclass
class Subsection:
    number: str
    title: str
    comment: str
    table: str = ""
    tag: str = ""

    @property
    def heading(self) -> str:
        return f"{self.number} {self.title}"


@dataclass
class Section:
    number: str
    title: str
    comment: str
    subsections: list = field(default_factory=list)

    @property
    def heading(self) -> str:
        return f"{self.number}. {self.title}"

    @property
    def filename(self) -> str:
        return f"{int(self.number):02d}-{slugify(self.title)}.md"


ALEF_RE = re.compile("[\u0622\u0623\u0625\u0671]")


def slugify(text: str) -> str:
    text = "".join(c if "\u0600" <= c <= "\u06ff" else unicodedata.normalize("NFKD", c)
                   for c in unicodedata.normalize("NFC", text))
    text = ALEF_RE.sub("\u0627", text).lower()
    text = re.sub(r"[^\w\s-]|_", "", text)
    return re.sub(r"[\s-]+", "-", text).strip("-")


def heading_anchor(heading_text: str) -> str:
    text = heading_text.strip().lower()
    text = re.sub(r"[^\w\- ]", "", text, flags=re.UNICODE)
    return text.replace(" ", "-")


def _comment_after(lines, index):
    for line in lines[index + 1:]:
        stripped = line.strip()
        if not stripped or TAG_RE.match(stripped):
            continue
        match = re.fullmatch(r"<!--\s*(.*?)\s*-->", stripped)
        return match.group(1) if match else ""
    return ""


def _tag_after(lines, index):
    first = next((line.strip() for line in lines[index + 1:] if line.strip()), "")
    return first if TAG_RE.match(first) else ""


def _scaffold_after(lines, index):
    body = []
    for line in lines[index + 1:]:
        if re.match(r"^#{2,3} ", line):
            break
        if not line.lstrip().startswith("<!--") and not TAG_RE.match(line.strip()):
            body.append(line)
    return "\n".join(body).strip("\n")


def asset_text(path: Path) -> str:
    try:
        return path.read_text(encoding="utf-8")
    except FileNotFoundError:
        raise ValueError(f"Template not found: {path}. Restore it from the skill package.") from None
    except UnicodeDecodeError as error:
        raise ValueError(f"Template {path} is not UTF-8 text ({error.reason} at byte {error.start}). "
                         "Restore it from the skill package.") from None
    except OSError as error:
        raise ValueError(f"Cannot read template {path}: {error.strerror or error}. "
                         "Check that the file can be opened, or restore it from the skill package.") from None


def parse_template(path: Path = TEMPLATE_PATH) -> list:
    lines = asset_text(path).split("\n")
    sections = []
    for i, line in enumerate(lines):
        section_match = SECTION_RE.match(line)
        if section_match:
            sections.append(Section(section_match.group(1), section_match.group(2).strip(), _comment_after(lines, i)))
            continue
        sub_match = SUBSECTION_RE.match(line)
        if sub_match:
            if not sections or not sub_match.group(1).startswith(sections[-1].number + "."):
                raise ValueError(f"Subsection out of place in template {path.name}: {line}. Restore it from the skill package.")
            sections[-1].subsections.append(Subsection(
                sub_match.group(1), sub_match.group(2).strip(), _comment_after(lines, i), _scaffold_after(lines, i),
                _tag_after(lines, i)
            ))
    if not sections:
        raise ValueError(f"No sections found in {path}. Restore it from the skill package.")
    return sections


def with_provider(text: str, name: str) -> str:
    return text.replace(SERVICE_PROVIDER, name.replace("|", r"\|")) if name else text


def provider_name(value: str) -> str:
    name = (value or "").strip()
    if re.search(r"[\r\n{}<>\[\]]", name):
        raise ValueError("Give the service provider name on one line, without { }, < > or [ ].")
    return name


def render_chunk(section: Section, *, working_copy: bool = False) -> str:
    parts = []
    if not working_copy:
        parts = [
            f"<!-- Generated from ../proposal-template.md section {section.number} by scripts/build_template_chunks.py. Edit the template, not this file. -->",
            "",
        ]
    parts += [
        f"# {section.heading}",
        "",
        f"<!-- {section.comment} -->",
    ]
    for sub in section.subsections:
        parts += ["", f"## {sub.heading}"]
        if sub.tag:
            parts += ["", sub.tag]
        parts += ["", f"<!-- {sub.comment} -->"]
        if sub.table:
            parts += ["", sub.table]
    return "\n".join(parts) + "\n"


def render_chunk_index(sections: list) -> str:
    rows = "\n".join(
        f"| {int(s.number):02d} | [{s.title}]({s.filename}) |" for s in sections
    )
    return (
        "# Proposal Template Chunks\n\n"
        "Start with the [proposal master](proposal-master.md) for section links, dependencies and review progress. "
        "Keep the master out of client files.\n\n"
        "Generated from [proposal-template.md](../proposal-template.md) by `scripts/build_template_chunks.py`. "
        "Do not edit these files by hand. The rules for using them are in the [skill README](../../README.md).\n\n"
        "Each numbered file holds one section. Use `# N.` and `## N.M` in chunks and `## N.` and `### N.M` in combined drafts. "
        "Fill or adapt the blank tables using verified inputs. Remove unused rows and author guidance. Use prescribed forms where required.\n\n"
        "When a BRD is needed, complete the separate [BRD handoff](../internal/brd-handoff.md) in "
        "`proposal/internal/brd-handoff.md`. Exclude it from both submission manifests and all client files.\n\n"
        "| Order | Section |\n| --- | --- |\n" + rows + "\n"
    )


def expected_chunk_files(sections: list) -> dict:
    files = {s.filename: render_chunk(s) for s in sections}
    files["README.md"] = render_chunk_index(sections)
    files["proposal-master.md"] = render_master(sections)
    return files


def strip_comments(text: str) -> str:
    return COMMENT_RE.sub("", text)


def headings(text: str):
    in_fence = False
    for line in text.split("\n"):
        if FENCE_RE.match(line):
            in_fence = not in_fence
            continue
        if in_fence:
            continue
        match = re.match(r"^(#{1,6}) (.+?)\s*#*\s*$", line)
        if match:
            yield len(match.group(1)), match.group(2).strip()
