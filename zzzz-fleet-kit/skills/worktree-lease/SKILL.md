---
name: worktree-lease
description: Give this agent its own git worktree and a local lease so it does not share a checkout, index, or branch with another agent. Use for "worktree", "lease a checkout", "don't share this tree", "index.lock", two agents on one clone, Zimmerman Realms, or the nvidia fleet.
---

# Worktree lease

`scoped-commit` can keep a commit small inside a shared tree. It cannot stop two agents from moving `HEAD` or taking the index lock. Each agent gets a worktree, a `git worktree lock`, and a lease file outside the committed tree.

## Not for

- Choosing the branch name (`branch-naming`) or the path list (`parallel-coordination`). Do those first.
- Deleting another agent's worktree, lock, or lease.
- Pushing, cleaning, or `git worktree remove --force`.

## Where the lease lives

Leases sit in the common git dir, so they are shared by every worktree of this clone and never committed:

```bash
COMMON=$(git rev-parse --git-common-dir)
case "$COMMON" in
  /*) ;;
  *) COMMON="$(git rev-parse --show-toplevel)/$COMMON" ;;
esac
SAFE=$(printf '%s' "$BRANCH" | tr '/' '__')
LEASE="$COMMON/fleet-leases/$SAFE"
```

The lease is local to this clone. A branch that already exists on `origin` is someone else's, even when no local lease file exists.

## Rules

1. **One branch, one worktree.** Never `git worktree add -B` and never `--force`. Git already refuses a second checkout of the same branch; do not work around it.
2. **Claim with `mkdir`.** Directory creation is the lock. If `mkdir` fails, the lease is held. Read `lease.json`, then stop.
3. **An empty lease directory is still held.** Do not delete it. Report "incomplete lease".
4. **Lock the worktree in git** so `worktree prune` cannot remove it.
5. **Release only your own clean tree.** `git status --short` empty, no `index.lock`, lease `agent` field is you.

## Procedure

### 1. Read current claims

Compute `COMMON`, `SAFE` and `LEASE` as in the block above, then:

```bash
git fetch origin --prune
git worktree list --porcelain
mkdir -p "$COMMON/fleet-leases"
find "$COMMON/fleet-leases" -name lease.json -print -exec cat {} \;
test -e "$(git rev-parse --git-dir)/index.lock" && echo "LOCK PRESENT" || echo "no lock"
```

Refuse when any live lease has the same `branch`, or its `paths` overlap the paths you are about to own. A lease whose `expires_at` is past may be removed only when its worktree is missing or `git -C <path> status --short` is empty and that tree has no `index.lock`. Record the previous agent and branch in the new lease. Unlock and `git worktree remove` that clean tree first (no `--force`). A dirty or locked-and-dirty tree stays. Do not unlock it.

### 2. Take the lease, then add the worktree

`ORIGIN_BASE` is `origin/main` or whatever `git symbolic-ref refs/remotes/origin/HEAD` points at.

```bash
if ! mkdir "$LEASE"; then
  echo "LEASE HELD"
  cat "$LEASE/lease.json"
  exit 1
fi
TOP=$(git rev-parse --show-toplevel)
REPO=$(basename "$TOP")
DEST="$(dirname "$TOP")/${REPO}.worktrees/${SAFE}"
if git show-ref --verify --quiet "refs/heads/$BRANCH"; then
  git worktree add "$DEST" "$BRANCH"
else
  git worktree add -b "$BRANCH" "$DEST" "$ORIGIN_BASE"
fi
git worktree lock --reason "$AGENT $BRANCH until $EXPIRES" "$DEST"
```

`worktree add` without `-b` is only for a branch that exists and is not checked out anywhere. If it is already checked out, stop. Do not move that checkout.

Write `$LEASE/lease.json` immediately after:

```json
{
  "agent": "<tool name>",
  "branch": "<branch>",
  "path": "<absolute DEST>",
  "paths": ["<owned paths>"],
  "task": "<one line>",
  "claimed_at": "<ISO-8601>",
  "expires_at": "<ISO-8601, default four hours>"
}
```

If `worktree add` fails, remove the lease directory you just created and report the git error. Do not leave an empty claim behind your own failed attempt.

Work only under `DEST`. Do not edit the original checkout.

### 3. Renew or release

Renew by updating `expires_at` in your own `lease.json` and refreshing `git worktree lock --reason`.

Release, only when the user is done or the session is closing, and only if the tree is clean:

```bash
git -C "$DEST" status --short
git worktree unlock "$DEST"
git worktree remove "$DEST"
rm -r "$LEASE"
```

If the tree is dirty, leave the lease and say so. Point the user at `scoped-commit`. Do not stash, reset, or force-remove.

## Done when

`git worktree list` shows `DEST` with a lock, `lease.json` matches that path and branch, and later commands use `git -C "$DEST"`.

## Stop if

- `mkdir` fails or an empty lease directory is already there.
- `index.lock` is present in the tree you would write.
- The destination path already exists on disk.
- Releasing would touch a lease whose `agent` is not you.
