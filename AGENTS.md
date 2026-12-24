# Working on these skills

These rules are for agents that change the skills in this repository. They do not apply when you use a skill in another project.

## Principles

- **The repository is public.** Never write a client, project, company or person name, a local path or an email address into a file, a commit message or a guide. Examples use made-up names or placeholders such as `{service-provider}`.
- **Commit and push only on the owner's word.**
- **One change, one commit.** A skill change, its version bump and its refreshed guides go in the same commit.
- **No em dash or en dash** (U+2014, U+2013) in text you write. `check_chain_skills.py` reports them in the skill folders.
- **No new dependency** without the owner's OK.
- **Keep line endings.** Edit a file in its own line endings. A new file takes those of the files beside it.
- **Share the checkout.** Other agents may work in this checkout at the same time. Run `git fetch` first, stage only the paths you changed, and tell the other agents before and after each push.
- **proposal-unifier**, including its `guides/`, also has a source copy outside this repository. Change both copies together and keep them identical, so that a later sync does not undo the change.

## Versions

Each skill's README states its version on line 3, for example `Version 1.0 (2026-12-20).`

- The eight skills other than proposal-unifier started at 1.0 on 2026-12-20. proposal-unifier keeps its own version line.
- A behaviour or template change bumps the minor version (1.0 to 1.1) and updates the date.
- A typo fix needs no bump.

## Guides

Each skill keeps its guide documents in `guides/`: an English Word guide and deck in two sample designs (`design-a/` and `design-b/`), and `SYNCED.json`, which records the skill version and commit they match. `_fixtures/guides/sync_guides.py` compares a skill with its guides, rebuilds them and checks them. Its manual is `_fixtures/guides/README.md`. The `_fixtures/` folder is git-ignored: it exists only in the owner's checkout. The build tools, the build inputs and the list of names that must not appear stay outside this repository.

The root `README.md` links each guide file by name, and stays short: put detail in `docs/`. When a guide file is renamed or a skill joins, update its tables.

## Changing a skill

Without a version bump (a typo fix):

1. Make the change and run the checks below.
2. Commit and push on the owner's word. The guides catch up at the next bump; until then, `sync_guides.py compare <skill>` lists the gap.

With a version bump (a behaviour or template change):

1. Make the change and set the new version on line 3 of the skill's README.
2. Update the working guides (the build inputs, outside this repository) with the change.
3. Run `sync_guides.py update <skill>` with `--tools`, `--build`, `--terms` (the private-name scan) and `--validate` (the Office schema check), then `sync_guides.py check <skill>`.
4. Run the checks below. One commit holds the change, the bump and the guides; push it on the owner's word.

## Checks before each commit

From the repository root, in a checkout that has the local `_fixtures/` folder:

```text
python -B _fixtures/checkers/check_shared.py .
python -B _fixtures/checkers/check_chain_skills.py .
python -B -m unittest discover -s _fixtures/checkers/tests -p test_check_chain_skills.py
python -X utf8 -B _fixtures/guides/sync_guides.py check all
```

- `check_shared.py` reports 0 problems, and the tests pass.
- `check_chain_skills.py` reports some known problems today. It must report no new one.
- `sync_guides.py check all` reports 0 problems. Its notes are for information.
- Run the tests of the skill you changed too, for example `python -B -m pytest -q -p no:cacheprovider tests` from `pre-brd-unifier/scripts/`, or `node --test "pre-sdd-unifier/studio/tests/*.test.mjs"`.
- The other checkers and their fixtures are listed in `_fixtures/README.md`.
