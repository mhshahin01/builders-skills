# Setup and workflow

Part of the [suite README](../README.md): how to install the skills in each agent, how to call them, and the suggested order.

## Installation and usage

These skills follow the open Agent Skills format (`SKILL.md` folders) and run in Claude (claude.ai and Claude Code), OpenAI Codex, and Kimi Code. Each chain skill's `SKILL.md` has a "Running outside Claude Code" section that maps Claude-only tools to plain fallbacks (`tutorialize-unifier` calls it "Running in different agents"). `impl-unifier` works on a local code repository with git and Python, so run it in Claude Code, Codex, or Kimi Code rather than claude.ai.

**Node.js is required for `pre-sdd-unifier`.** Its engine and CLI (`studio/cli.mjs`) run only under Node.js, with built-in modules only (no npm packages, no `package.json`); the build is tested with Node.js 24.14.0. The skill checks `node --version` before its first engine command and stops when Node.js is missing, so run it in an agent with a shell and Node.js on the PATH. Its Studio page needs only a browser and works offline. Python with `jsonschema` is needed only for its optional blueprint validator.

To change a skill rather than use it, follow [AGENTS.md](../AGENTS.md): the principles, the version rule, how each skill's `guides/` stay in step, and the checks to run.

### claude.ai (web or desktop)

Upload each skill through Settings, under Capabilities or Customize, then Skills. Each skill must be a folder containing its `SKILL.md` (plus any reference files), zipped and uploaded individually, then toggled on. Custom skills are private to your account; on Team or Enterprise plans an owner can optionally share them org-wide.

Note the 1024-character cap on the `description` frontmatter field. All descriptions are kept under it, and the chain skills write theirs as YAML block scalars (`description: >-`) so strict parsers accept them; keep both rules when editing.

### Claude Code (CLI)

Install at user scope by extracting the skill into:

```text
C:\Users\<username>\.claude\skills\<skill-name>\
```

List installed skills with `/skills` inside a session, or this command in PowerShell outside one:

```powershell
dir $env:USERPROFILE\.claude\skills
```

Common failure causes if a skill does not appear: the session was not reloaded, Windows extraction created a double-nested folder, or the `SKILL.md` frontmatter is invalid. Four caveats for CLI use: the Miro MCP must be configured separately via `claude mcp add`; the pre-BRD Excel export needs Python with `openpyxl` installed; `pre-sdd-unifier` needs Node.js on the PATH; and `impl-unifier init` offers to add its optional Stop hook (Node.js) to the code repo's `.claude/settings.json`.

### Codex and Kimi Code

Both scan `~/.agents/skills` for user-level skills (Kimi also reads `~/.kimi-code/skills`; Codex also reads `.agents/skills` in a repo). Keep this repo as the single source and link each skill in with a junction, so edits here apply everywhere:

```powershell
$src = "$env:USERPROFILE\.claude\skills"; $dst = "$env:USERPROFILE\.agents\skills"
foreach ($s in 'pre-brd-unifier','brd-unifier','pre-sdd-unifier','sdd-unifier','lld-unifier','business-reviewer-unifier','impl-unifier','tutorialize-unifier','proposal-unifier') {
  New-Item -ItemType Junction -Path "$dst\$s" -Target "$src\$s"
}
```

Add a junction whenever a skill joins this repo: a copied folder does not follow later edits. Start a new agent session to load a new skill, then check that it is listed.

| Agent | List skills | Invoke explicitly | Automatic |
| ----- | ----------- | ----------------- | --------- |
| Claude Code | `/skills` | `/brd-unifier chunks parts` | Yes, from the description |
| Codex (CLI, IDE, app) | `/skills` | `$brd-unifier chunks parts` | Yes, from the description |
| Kimi Code | ask "which skills do you have" | `/skill:brd-unifier chunks parts` | Yes, from the description |

Differences outside Claude Code: agents without sub-agents run the reviewer pass in the same context (weaker than Claude's fresh-context review) and run the tracker's audit as a separate pass that starts from its fixed inputs only, and questions are asked in chat instead of through a question tool. The BRD to-do's grill-me step starts the runtime's way (`$grill-me` in Codex, `/skill:grill-me` in Kimi); with no grill-me skill, paste its prompt into a new chat. The pre-BRD Excel export needs Python with `openpyxl` in every runtime.

### How to use each skill

Call a skill by name with its arguments, or just describe the task in plain words and the agent picks the skill from its description. The prefix depends on the agent: `/` in Claude Code, `$` in Codex, `/skill:` in Kimi Code.

| Skill | Arguments | Claude Code | Codex | Kimi Code | Plain-words example |
| ----- | --------- | ----------- | ----- | --------- | ------------------- |
| pre-BRD | `[chunks\|combined] [light]` | `/pre-brd-unifier chunks` | `$pre-brd-unifier chunks` | `/skill:pre-brd-unifier chunks` | "Validate this idea with a pre-BRD" |
| BRD | `[chunks\|combined] [parts\|whole] [light]` | `/brd-unifier chunks parts` | `$brd-unifier chunks parts` | `/skill:brd-unifier chunks parts` | "Turn this SoW into a BRD" |
| Pre-SDD | `[quick\|full] [web\|prompt] [chunks\|combined] [light]` | `/pre-sdd-unifier full web` | `$pre-sdd-unifier full web` | `/skill:pre-sdd-unifier full web` | "Run the Pre-SDD for the BRD in ./brd-acme" |
| SDD | `[chunks\|combined] [parts\|whole] [light]` | `/sdd-unifier chunks parts` | `$sdd-unifier chunks parts` | `/skill:sdd-unifier chunks parts` | "Derive an SDD from the BRD in ./brd-acme" |
| LLD | `[chunks\|combined] [parts\|whole] [light]` | `/lld-unifier chunks` | `$lld-unifier chunks` | `/skill:lld-unifier chunks` | "Write the LLD for the wallet service from the SDD" |
| Business reviewer | `[panel\|walkthrough\|apply\|verify] [light]` | `/business-reviewer-unifier panel` | `$business-reviewer-unifier panel` | `/skill:business-reviewer-unifier panel` | "Review the BRD and SDD from different angles" |
| Implementation tracker | `<command> [target] [flags]` | `/impl-unifier next` | `$impl-unifier next` | `/skill:impl-unifier next` | "Plan the REFUNDS feature from its LLD", then "what's next?" |
| Tutorial (companion) | plain words | `/tutorialize-unifier` | `$tutorialize-unifier` | `/skill:tutorialize-unifier` | "Tutorialize this system design question: ..." |
| Presales (optional) | `[from-rfp\|from-sow] [chunks\|combined] [parts\|whole] [technical\|financial\|both] [brd-handoff] [deck]` | `/proposal-unifier from-rfp chunks` | `$proposal-unifier from-rfp chunks` | `/skill:proposal-unifier from-rfp chunks` | "Draft the technical proposal for this RFP and its annexes" |

Tips:

- Run from the project folder where the documents should be written; chunked output goes there, so sibling folders (`brd-*`, `pre-sdd-*`, `sdd-*`, `lld-*`) link to each other with relative paths, and the status board `unifier-status.md` sits beside them.
- Point each skill at its input: an idea, notes, or an existing pre-BRD for pre-BRD, a SoW, old BRD, or pre-BRD folder for BRD, the BRD folder for Pre-SDD, the BRD folder for SDD (it finds the signed Pre-SDD beside it), the SDD folder or a code path for LLD.
- In `parts` mode (with checkpoints) the BRD, the SDD, and the LLD (a first build) stop after parts 1 and 2; reply "continue" to go on, or "do the rest in one go". A light run does not stop.
- Say "export to Excel" after approving a pre-BRD to get the `.xlsx`.
- On the Pre-SDD's web path, save in the Studio, then tell the skill you have saved: it finds the newest save file (normally in Downloads), confirms its path with you, and checks it against its own computation. At the G1 and G2 review stops reply "continue"; G3 is signed in chat, role by role.
- Run the tracker from the code repository: it writes `./tracking/` there and reaches the documents through the paths `init` records in `config.md`.

---

## Suggested workflow

1. Optionally, run **pre-BRD** to validate the idea and get a go / no-go verdict. It can also run later, on an existing BRD; it then reports its verdict and offers its changes to that BRD, which you accept one by one.
2. Run the **BRD** skill on the validated concept after a go verdict, or straight on an inbound SoW or brief when there is no pre-BRD. Review after parts 1 and 2, decide the open items, then work through the to-do in chunk 14. Once the delivery gate is open, ask for the implementation plan, the UAT/BAT test cases, and the presentation brief.
3. Run **Pre-SDD** on the finished BRD folder(s) of the system (the BRD's hand-off offers it). Answer each stage in the Studio or in chat, keeping or changing the pre-filled values and confirming them group by group; give the owners and due dates of what stays open; review at the G1 and G2 stops; take the stage 4 decisions; decide the open items; then each applicable role signs G3. A `quick` run gives the discovery only, and no SDD can start from it.
4. Run **SDD** on the finished BRD folder(s) once their Pre-SDD is G3-signed (the E2E Architect's hand-off request starts it). Confirm the architecture and the ecosystem, review after parts 1 and 2, and decide the open items; settle the gate-blocking design choices and send owner-only questions to their owners; a disagreement with a locked Pre-SDD item goes back to the E2E Architect as an open item and a request; the end-to-end design follows once E1-E4 are met, and on request the architecture deck brief (chunk 20) behind the same gate.
5. Optionally, run the **business reviewer** after the SDD and before the LLD, to challenge the document chain from several angles when the product is complex, sensitive, or high-stakes (simple, medium, and non-sensitive products can skip it). A full SDD build asks you yes or no and hands off to the skill you choose. It ends by handing the changed documents back to their skills (the BRD's to-do, the Pre-SDD's update, the SDD's reconciliation, each LLD's refresh).
6. Run **LLD** from the SDD, by default once for the whole system (or once per group of services): `from-sdd` before code exists, `hybrid` once it does. Approve the stack, and review after parts 1 and 2 of a first build. It registers itself in the SDD. On request, once chunk 18 is cleared (every item applied or rejected), it writes the implementation deck brief (chunk 19).
7. Build with the **implementation tracker** in the code repository: `init`, then `plan KEY` (approve the plan), then `next`, `start`, and `done` for each task (or `wave` for several at once), with `standup`, `status`, and `report` for progress. Nothing counts as done without its audit. Every doc point found during the build becomes a doc update: a background doc worker applies it through the owning skill and a fresh verifier checks it (in `team` run mode, a `Decided change` or `Doc gap` request to the folder's owner instead); `docs` shows the queue, and `docs approve` decides a BRD or SoW update.
8. When the BRD changes later, `brd-unifier` carries the change down the chain in the same request ([Lineage and change flow](conventions-and-mappings.md#lineage-and-change-flow)): the Pre-SDD first ("BRD `KEY` has a new version"; a content change to a signed Pre-SDD needs G3 again, a version that changes nothing in it does not), then the SDD ("BRD `KEY` has a new version", and "Pre-SDD has a new version" once it is signed again), then each child LLD the change reaches (a targeted refresh), then the tracker's `sync` (and `plan` for new scope). A hop you leave for later is named as pending: the SDD marks a child LLD out of date and the LLD offers a targeted refresh on its next run, and a `sync` you run later turns the tasks whose own cited item changed `Stale` or `Done-stale` and asks before moving its baseline.
9. To see where a use case stands across the chain, open `traceability-map.md` in the project root ([Shared conventions](conventions-and-mappings.md#shared-conventions)). Its owners refresh it before each handoff; a `GAP` cell or a Findings row is a defect to fix in the source document, not in the map.
