import argparse
import json
import re
import sys
from datetime import datetime, timezone
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))

from merge_proposal import read_manifest
from proposal_master import console
from proposal_template import SERVICE_PROVIDER, provider_name, with_provider

BUILT_RE = re.compile(r"-(?:MERGED|SUBMISSION|PREVIEW|BUYER|deck-outline|proposal-master)\.md$")


def working_files(root: Path) -> list:
    folders = [root, root / "internal", root / "technical" / "chunks", root / "financial" / "chunks"]
    return [path for folder in folders if folder.is_dir() for path in sorted(folder.glob("*.md")) if not BUILT_RE.search(path.name)]


def fill(root: Path, value: str) -> list:
    name = provider_name(value)
    if not name:
        raise ValueError("Pass --name with the service provider's name.")
    manifest_path = root / "internal" / "manifest.json"
    if not manifest_path.is_file():
        raise ValueError(f"Missing {manifest_path}. Create the proposal with init_proposal.py first.")
    manifest = read_manifest(manifest_path)
    current = str(manifest.get("service_provider") or "").strip()
    if current and current != name:
        raise ValueError(f"The service provider is already {current!r}. This script only fills {SERVICE_PROVIDER}. "
                         "Change the name in the text and in internal/manifest.json by hand.")
    changed = []
    for path in working_files(root):
        text = path.read_bytes().decode("utf-8")
        if SERVICE_PROVIDER in text:
            path.write_bytes(with_provider(text, name).encode("utf-8"))
            changed.append(path.relative_to(root).as_posix())
    if changed or current != name:
        manifest["service_provider"] = name
        manifest["updated_utc"] = datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")
        manifest_path.write_text(json.dumps(manifest, indent=2, ensure_ascii=False) + "\n", encoding="utf-8", newline="\n")
    return changed


def main() -> int:
    console()
    parser = argparse.ArgumentParser(description="Replace {service-provider} with the name in the working files of a proposal.")
    parser.add_argument("proposal_dir")
    parser.add_argument("--name", required=True, help="Name of the company that makes the offer.")
    args = parser.parse_args()
    root = Path(args.proposal_dir).resolve()
    try:
        changed = fill(root, args.name)
    except (ValueError, OSError) as error:
        print(f"set_service_provider.py: error: {error}", file=sys.stderr)
        return 2
    print(f"Filled the name in {len(changed)} file(s).")
    for name in changed:
        print(f"- {name}")
    print("Merge again, and rebuild any deck, so that they show the name.")
    return 0


if __name__ == "__main__":
    sys.exit(main())
