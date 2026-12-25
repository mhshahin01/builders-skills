# Sync and drift

1. Read each doc master's version (cover/changelog). Compare with `config.md` baseline.
2. Bumped → read the changelog rows since the baseline; collect changed anchors / IDs.
3. Every task whose own cited item changed → `Stale` / `Done-stale` (Done / Verified); gap `doc-changed` with the
   changelog line quoted. The cited item is the row, field, rule or clause the task cites inside the section. A
   task that cites a changed section whose own item did not change keeps its status. When the changelog does not
   say which item changed, compare the two versions of the section; when that is not possible either, mark the
   task.
4. Ownership check: each owned item of a Done task still exists in code (grep). Missing → `code-drift`.
5. Untracked code: new classes under feature packages, new migrations, new routes not in
   `ownership.md` → `untracked-code`.
6. Commits since last sync without `Task:` → listed in next standup.
7. Ask the user once whether to move the baseline to the new versions (re-plan) - direction-level. A bump
   whose changelog rows all name a `Verified` DU is already decided: move the baseline without asking and
   note the DU IDs; the task that raised each DU is not marked Stale by it (doc-impact-rules.md § 8).
8. Re-run the code inventory and diff it with the previous one (discovery-rules.md § 5).
