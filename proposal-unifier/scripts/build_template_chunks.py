import argparse
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))

from proposal_master import console
from proposal_template import CHUNKS_DIR, TEMPLATE_PATH, expected_chunk_files, parse_template


def main() -> int:
    console()
    parser = argparse.ArgumentParser(description="Build the template chunk files from assets/proposal-template.md.")
    parser.add_argument("--check", action="store_true", help="Report drift without writing files. Exit 1 on drift.")
    args = parser.parse_args()

    try:
        expected = expected_chunk_files(parse_template(TEMPLATE_PATH))
    except ValueError as error:
        print(f"build_template_chunks.py: error: {error}", file=sys.stderr)
        return 2
    existing = {p.name for p in CHUNKS_DIR.glob("*.md")} if CHUNKS_DIR.exists() else set()
    drift = sorted(
        name for name, text in expected.items()
        if not (CHUNKS_DIR / name).exists() or (CHUNKS_DIR / name).read_text(encoding="utf-8") != text
    )
    extra = sorted(existing - set(expected))

    if args.check:
        for name in drift:
            print(f"DRIFT {name}")
        for name in extra:
            print(f"EXTRA {name}")
        print("OK" if not drift and not extra else "FAILED")
        return 0 if not drift and not extra else 1

    CHUNKS_DIR.mkdir(parents=True, exist_ok=True)
    for name in drift:
        (CHUNKS_DIR / name).write_text(expected[name], encoding="utf-8", newline="\n")
    for name in extra:
        (CHUNKS_DIR / name).unlink()
    print(f"Wrote {len(drift)} file(s), removed {len(extra)}, {len(expected)} expected.")
    return 0


if __name__ == "__main__":
    sys.exit(main())
