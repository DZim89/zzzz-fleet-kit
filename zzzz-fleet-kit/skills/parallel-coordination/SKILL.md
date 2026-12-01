---
name: parallel-coordination
description: Split a multi-agent run into lanes so each agent owns different paths and does not edit another agent's files, journal, or live service. Use for "parallel agents", "don't collide", "who owns this file", "claim a lane", "split this work", several agents on Zimmerman Realms, or an nvidia fleet run.
---

# Parallel coordination

Branch names stop agents sharing a ref. They do not stop two branches editing the same file. A lane is a path claim the other agents can read before they write.

## Not for

- The checkout itself (`worktree-lease`) or the commit (`scoped-commit`).
- Writing the session journal. That stays `session-close-out`, which will skip a status file another agent is already updating.
- Deploying, restarting a server, killing a process, or freeing a GPU. A lane is a claim, not permission to touch a live service.

## Lane file

Same common git dir as a worktree lease, different folder:

```bash
COMMON=$(git rev-parse --git-common-dir)
case "$COMMON" in
  /*) ;;
  *) COMMON="$(git rev-parse --show-toplevel)/$COMMON" ;;
esac
SAFE=$(printf '%s' "$BRANCH" | tr '/' '__')
LANE="$COMMON/fleet-lanes/$SAFE.json"
```

Lanes are local to this clone. Open pull requests are the claim other machines can see.

## Rules

1. **Read every lane, then claim.** Never edit another lane file. Your note goes in yours.
2. **Overlap loses.** If an active, unexpired lane already lists a path you need, pick different paths or stop. The earlier claim keeps the path.
3. **Hot files stay unclaimed unless the task is that file** and no active lane holds it: the pack lock, the allowlist, the permissions file, `AGENTS.md`, `CLAUDE.md`, dependency manifests and lockfiles, and the journal or status file.
4. **One repo per lane.** Game content and add-on code stay in the game repo. Deploy units, backups, and host config stay in the fleet repo. Do not put one inside the other's branch.
5. **Live services are read-only** unless the user asked for a deploy in this session. One writer per service unit, port, and model endpoint. Read the fleet endpoint registry before binding a port. Do not restart a shared game server, change firewall rules, or rotate secrets as a side effect.
6. **A lane note is five lines.** Task, paths, done, next, blocked-on. Other agents read it instead of interrupting.

## Procedure

### 1. See who is already here

Compute `COMMON` as in the block above, then:

```bash
mkdir -p "$COMMON/fleet-lanes"
find "$COMMON/fleet-lanes" -name '*.json' -print -exec cat {} \;
git worktree list --porcelain
git status --short
gh pr list --state open --json number,headRefName,title
```

When a pull request title or branch looks like your area, list its files before you claim:

```bash
gh pr diff <number> --name-only
```

Treat those paths as held. If `gh` is not authenticated, say "cross-machine check did not run" and keep the lane local. Do not pretend the paths are free on other clones.

### 2. Write your lane

Name the branch with `branch-naming` first. Write `LANE` only after you have read the others:

```json
{
  "agent": "<tool name>",
  "repo": "<origin name>",
  "branch": "<branch>",
  "worktree": "<path from worktree-lease, or empty until leased>",
  "paths": ["<directories or files you will edit>"],
  "hands_off": ["<hot files and anything another lane owns>"],
  "status": "active",
  "task": "<one line>",
  "note": "<five lines>",
  "claimed_at": "<ISO-8601>",
  "expires_at": "<ISO-8601>"
}
```

Then lease a worktree whose `paths` equal this list.

### 3. Order a game change that also needs the fleet

1. Design lane, only if the mechanic is not already in the game repo's design docs.
2. Add-on or content lane.
3. A different agent runs `minecraft-kid-safety` on anything players will see or hear.
4. `pr-hygiene` in the game repo.
5. A deploy lane in the fleet repo only after that pull request exists and the user asked to deploy.

### 4. Hand off

Set `status` to `handed-off` and put the pull request URL in `note`. Downstream work (review, deploy) is a new lane with different paths. Set `status` to `done` only after your worktree is released. Leave the file so the next agent can see what you held.

An expired lane whose worktree is clean does not block you. Name it in your `note`. Do not delete it. An expired lane whose tree is dirty still blocks those paths.

## Done when

Your lane file is on disk, its paths overlap no active lane and no open pull request you inspected, and every edit you make is inside `paths`.

## Stop if

- The path you need is held.
- The task asks one branch to carry two repos.
- Continuing would mean killing a process, taking a GPU, or restarting a server another lane is using.
