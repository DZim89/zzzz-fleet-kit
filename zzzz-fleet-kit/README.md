# ZzzZ Fleet Kit

Skills for running more than one AI coding agent on the same repository without the agents
stepping on each other. Built by ZzzZDevelopment from the workflow it uses to run a fleet of AI
tools (Claude, Codex, Antigravity, Cursor and local models) on one codebase — including Bedrock
Minecraft world/add-on work that must stay split from fleet-host ops.

How ZzzZDevelopment, this kit, and Minecraft ops connect: **[docs/fleet-map.md](../docs/fleet-map.md)**.

## What's inside

| Skill | What it does |
|---|---|
| `scoped-commit` | Commits only the files you approved while other sessions keep changing the same checkout, and proves nothing else was swept in. |
| `session-close-out` | Ends a session with one honest log entry: what was verified, what still needs checking (with the exact command), and the next step. It leaves the status file alone while another agent is writing it. |
| `pr-to-green` | Works an open pull request through conflicts, failing checks and review comments to a green state without force-pushing anyone's branch or skipping tests, then hands it back for a human to merge. |
| `skill-canary` | Replies with one token line so you can check whether each AI tool you use can see your skills. |
| `minecraft-ops` | Picks world/add-on vs fleet-host, pins community packs (version, license, SHA-256) instead of vendoring them, and refuses world saves, secrets, Java-edition stacks, and deploys from the wrong repo. |

## What it runs, sends and stores

- Skills only. No hooks, no MCP servers, no scripts that run on their own.
- No network calls of its own and no data collection. The `pr-to-green` skill asks the agent to
  use the GitHub CLI (`gh`) you already have, against repositories you already have access to.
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

## Check the kit

From the marketplace root (this git checkout):

```bash
python3 scripts/validate-kit.py
```

That is also the GitHub Actions check on pull requests. It confirms plugin JSON, skill
frontmatter, README coverage and a no-secrets scan. It does not talk to the network.

## License

MIT. See `LICENSE`.
