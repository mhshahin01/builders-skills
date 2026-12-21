# Guide sync

Each unifier skill carries its guide documents in `<skill>/guides/`:

- `design-a/` and `design-b/`: the English Word template and the explainer deck in two sample designs. proposal-unifier has three Word files and one deck per design.
- `SYNCED.json`: the skill version (read from the `Version X.Y (YYYY-MM-DD).` line of the skill's `README.md`), the skill's last commit when the guides were built, the date (UTC), and each file with its size and SHA-256.

`sync_guides.py` keeps these folders in step with the skills. It uses the Python standard library only. Run it from the repo root.

## Commands

```text
python -X utf8 -B _fixtures/guides/sync_guides.py compare <skill> [--build DIR]
python -X utf8 -B _fixtures/guides/sync_guides.py update <skill> --tools DIR --build DIR --terms FILE [--validate FILE] [--baseline DIR] [--scratch DIR]
python -X utf8 -B _fixtures/guides/sync_guides.py check <skill|all> [--tools DIR] [--terms FILE] [--validate FILE] [--baseline DIR] [--scratch DIR]
```

`<skill>` is the folder name (`brd-unifier`) or the short name (`brd`).

- `compare` lists the skill files changed since the sync point, uncommitted and untracked files included, and the guide part each one likely touches. A numbered chunk maps to its Word section and deck slide; with `--build` the section title is shown too. Files with no clear mapping read `unmapped: read the change`. Turning a change into guide wording is review work: update the build inputs, then run `update`.
- `update` rebuilds the English files of both designs with the build tools, runs every check below, and only then replaces `design-a/` and `design-b/` and rewrites `SYNCED.json`. If a check fails, `guides/` is left unchanged.
- `check` runs the checks on the files in `guides/`. It fails when the README version differs from the `SYNCED.json` version, and notes when the skill has commits after the sync point.

The sync point is the last commit that changed `SYNCED.json`, since that commit carries the skill change with its guides. While `SYNCED.json` has uncommitted changes, it is the commit recorded inside it. Changes under `guides/` are not counted as skill changes.

## Options

| Option | Meaning |
| --- | --- |
| `--tools DIR` | The guide build tools folder, holding `build_pack.py` (with its `--repo` mode) and `toc_pages.py`. They are kept outside this repo. |
| `--build DIR` | The build inputs: the `_build` folder for the chain skills, or the proposal pack's `templates` folder for proposal-unifier. |
| `--terms FILE` | The names that must not appear, one per line. `allow <phrase>` lines list phrases where a term is an ordinary word. Kept outside this repo, so this repo never names them. |
| `--validate FILE` | An Office XML `validate.py`, run on each file. A file with a `--baseline` reference is checked for new errors only (`--original`). |
| `--baseline DIR` | Optional reference copies for `--validate`, laid out as `<guide>/design-a/` and `<guide>/design-b/`. Without it, the full schema check runs. |
| `--scratch DIR` | Working folder for builds and renders. A temporary folder by default. |
| `--repo DIR` | The repo root, given before the command. The folder two levels above the script by default. |

## Checks

- The file list and SHA-256 match `SYNCED.json`, with no unlisted files.
- No term from `--terms`, drive path (such as `X:\` or `X:/`) or email in any part of a file (text parts, and longer terms in binary parts).
- No preview thumbnail; no `updateFields` and no `w:dirty` in Word files.
- Every table of contents entry is a link to a bookmark that exists.
- With `--tools`: the table of contents page numbers match Word (`toc_pages.py --engine word` on a copy leaves the document unchanged). This needs Word on Windows.
- With `--validate`: each file passes the full schema check (or, with `--baseline`, adds no errors to its reference).
