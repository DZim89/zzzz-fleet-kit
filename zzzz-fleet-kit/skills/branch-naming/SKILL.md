---
name: branch-naming
description: Name and create one git branch for this agent so it does not land on main or on another agent's branch. Use for "name the branch", "what branch should I use", "new branch", "feat/", "fix/", "design/", a cursor/<slug> cloud-agent branch, Zimmerman Realms, or the nvidia fleet, and before the first commit of a task.
---

# Branch naming

Every agent in a fleet gets its own branch before it edits. Sharing `main`, or checking out a branch another session already has, is how two agents overwrite each other.

## Not for

- Creating the worktree (`worktree-lease`) or deciding which paths you own (`parallel-coordination`). Name the branch first, then lease the tree.
- Renaming a branch that already has an open pull request. Leave that name alone.
- Pushing. Creating the local branch is the whole job unless the user also asked to push.

## Rules

1. **A name the user or the run already gave you wins.** Use it exactly, including a required `cursor/<slug>-<suffix>` form. Do not invent a second branch beside it.
2. **The target repo's own rule wins next.** Read `AGENTS.md`, `CONTRIBUTING.md`, or the fleet runbook that repo points at. If it names prefixes, use those.
3. **Otherwise use one prefix from this table.**

   | Change | Prefix |
   |---|---|
   | Player feature or add-on behavior | `feat/` |
   | Bug fix | `fix/` |
   | Design bible only (zones, jobs, lore structure), no runtime code | `design/` |
   | Docs that are not the design bible | `docs/` |
   | Tooling, CI, scripts, no player-facing change | `chore/` |
   | Cloud-agent run that requires the cursor template | `cursor/` |

4. **One topic.** A game-repo change and a fleet deploy are two branches in two repos. Two prefixes means two branches.
5. **Slug shape.** Lowercase letters, digits, hyphens. Three to forty characters. The full ref stays at or under 70 characters. The slug names the topic. It does not contain `wip`, `misc`, `updates`, `stuff`, an agent name, a date alone, a gamertag, a player name, a world seed, a hostname, or an address.
6. **Protected refs.** Never create a commit on `main`, `master`, or a branch you did not create. Never check out another agent's branch to "borrow" it.

## Procedure

### 1. See what this repo already does

```bash
git status --short
git branch --show-current
git fetch origin --prune
git branch -r | sed 's|origin/||' | awk -F/ 'NF>1 {print $1}' | sort | uniq -c | sort -nr | head
```

A dirty tree means another session may be using this checkout. Stop and use `worktree-lease` instead of `git checkout` here.

### 2. Build the name

Take the mandated name, else the repo's prefix, else the table. Example slugs: `feat/quest-hub-rest`, `fix/script-api-import`, `design/conquest-ranks`, `cursor/quest-hub-rest-b7ba`.

### 3. Prove the name is free

```bash
git show-ref --verify --quiet "refs/heads/$BRANCH" && echo "LOCAL EXISTS"
git show-ref --verify --quiet "refs/remotes/origin/$BRANCH" && echo "REMOTE EXISTS"
```

Either line means pick a different slug. Do not append a random tail onto someone else's branch, and do not check theirs out.

### 4. Create it only if this checkout is where you will work

If the next step is `worktree-lease`, stop here. The name is chosen and proven free. The lease creates it with `git worktree add -b`. Checking it out in this tree first makes that command fail, because one branch can be checked out only once.

From a clean tree, when this checkout is the one you will edit:

```bash
git checkout -b "$BRANCH"
```

Do not use `checkout -B` or `branch -f`. Those move a branch that may already exist.

## Done when

Both show-ref checks were empty, and either `git branch --show-current` prints the new name or you passed that exact name to `worktree-lease` to create.

## Stop if

- The tree is dirty or `index.lock` exists (`test -e "$(git rev-parse --git-dir)/index.lock"`).
- The only free name you can think of still collides after two tries. Report the collisions.
- The task needs a second repo. Name that branch in that clone, not here.
