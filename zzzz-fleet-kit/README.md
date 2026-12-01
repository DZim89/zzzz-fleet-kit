# ZzzZ Fleet Kit

Skills for running more than one AI coding agent on the same repository without the agents
stepping on each other. Built by ZzzZDevelopment from the workflow it uses to run a fleet of AI
tools (Claude, Codex, Antigravity, Cursor and local models) on one codebase.

## What's inside

| Skill | What it does |
|---|---|
| `parallel-coordination` | Claims a lane (which paths this agent may edit) so another agent, on this clone or in an open pull request, is not already writing them. |
| `branch-naming` | Creates one topic branch from the repo's own convention, or from `feat/`, `fix/`, `design/`, `docs/`, `chore/`, or a required `cursor/` name. It will not check out `main` or someone else's branch. |
| `worktree-lease` | Adds a locked git worktree and a lease file outside the committed tree, so two agents do not share `HEAD` or the index. |
| `scoped-commit` | Commits only the files you approved while other sessions keep changing the same checkout, and proves nothing else was swept in. |
| `minecraft-kid-safety` | Gates Minecraft changes before commit or pull request. Player-facing work needs the repo's live kid-safety rules, a hard-rules pass, and a different reviewer rating it G or PG. |
| `pr-hygiene` | Opens one reviewable pull request: one topic, a body that separates verified from not verified, and the kid-safety record when players will see the change. |
| `pr-to-green` | Works an open pull request through conflicts, failing checks and review comments to a green state without force-pushing anyone's branch or skipping tests, then hands it back for a human to merge. |
| `session-close-out` | Ends a session with one honest log entry: what was verified, what still needs checking (with the exact command), and the next step. It leaves the status file alone while another agent is writing it. |
| `skill-canary` | Replies with one token line so you can check whether each AI tool you use can see your skills. |

## Suggested order

Use them in this order on a fleet run. Skip a step when it does not apply.

1. `parallel-coordination` — claim paths. Game content stays in the game repo. Deploy and host config stay in the fleet repo.
2. `branch-naming` — choose a free name. Leave it unchecked when a worktree is next.
3. `worktree-lease` — create that branch in a private checkout.
4. Do the work inside that checkout.
5. `minecraft-kid-safety` — when players will see or hear the change, and before you commit it.
6. `scoped-commit` — commit only the approved files.
7. `pr-hygiene` — open the pull request when you are asked to.
8. `pr-to-green` — only if that pull request is then stuck.
9. `session-close-out` — write what was verified, then release the worktree lease.
10. `skill-canary` — only for the one-line load check.

Ask for the step by name ("lease a worktree", "kid-safety gate", "open a PR") or describe the job in those words. The skill's description is what makes the agent pick it up.

## What it runs, sends and stores

- Skills only. No hooks, no MCP servers, no scripts that run on their own.
- No network calls of its own and no data collection. `pr-hygiene` and `pr-to-green` ask the
  agent to use the GitHub CLI (`gh`) you already have, against repositories you already have
  access to. `parallel-coordination` uses `gh pr list` and `gh pr diff --name-only` the same way,
  and only to see which paths an open pull request already holds.
- Skills may suggest `git` and `pre-commit` commands. The agent runs them in your terminal under
  your own tool permissions, and nothing is pushed unless you ask.

## Install

**Claude Code:**

```bash
/plugin install zzzz-fleet-kit --marketplace DZim89/zzzz-fleet-kit
```

**Codex:** add the repository as a plugin marketplace with `codex plugin marketplace add`, or
install the plugin from the ChatGPT and Codex plugin directory once it is listed there.

**Antigravity, Gemini CLI, Cursor and OpenCode:** copy the folders under `skills/` into your
project's `.agents/skills/` folder, or into the tool's global skills folder (for Antigravity,
`~/.gemini/config/skills/`).

Then ask "skill canary" in each tool. Every tool that loaded the kit answers with
`SKILL-CANARY-OK <tool>`.

## License

MIT. See `LICENSE`.
