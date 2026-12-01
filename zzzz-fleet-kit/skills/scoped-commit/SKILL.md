---
name: scoped-commit
description: Commit exactly the files the user approved in a git checkout that other AI agents or people are also changing, and leave every other change where it was. Use for "commit just these files", "commit only <path>", "land this without touching the other session's work", or whenever unrelated staged or unstaged changes sit in the same tree.
---

# Scoped commit

When two or more AI agents share one repository, the commonest accident is a commit that sweeps
in someone else's half-finished work. This skill commits only the approved file set, proves the
staged set equals that set, and shows that everything else in the tree is untouched.

## Not for

- Pushing, opening a pull request, merging, cleaning, resetting or stashing a tree.
- End-of-session records (use `session-close-out`) or PR review work (use `pr-to-green`).

## Inputs

1. The exact path list and the exact commit message. If the user says "proceed" after an
   interrupted commit, keep the earlier scope unless they change it.
2. Which checkout or worktree to commit in.

## Procedure

### 1. Read the tree once

```bash
git status --short
git diff --cached --name-only
test -e "$(git rev-parse --git-dir)/index.lock" && echo "LOCK PRESENT" || echo "no lock"
```

Anything already staged that is not on the approved list belongs to someone else: leave it and
use step 4. An `index.lock` means another writer is live. Wait and check again; never delete it.

### 2. Stage only the approved paths

Never run `git add -A`, `git add .`, `git clean`, `git restore`, `git reset --hard` or a broad
`git stash`. If an approved file sits inside a dirty folder, stage the file, not the folder.

```bash
git add -- <approved paths...>
git diff --cached --name-only
```

### 3. Run the hooks on exactly those files, then commit

If the project uses pre-commit, run it on the approved files first:

```bash
pre-commit run --files <approved paths...>
git commit -m "<approved message>"
```

If a hook reformats a file, re-stage that file and run the hooks again. Use `--no-verify` only
when the hooks inside `git commit` race the index lock on your filesystem, and only after the
standalone `pre-commit run` passed on the same files.

### 4. Exact isolation (only when someone else has staged work)

When another session's staged entries must survive untouched, commit from a temporary index:

```bash
export GIT_INDEX_FILE="$(mktemp)"
git read-tree HEAD
git add -- <approved paths...>
git commit -m "<approved message>"
unset GIT_INDEX_FILE
git reset -q -- <approved paths...>   # refresh only the committed paths in the real index
```

Check `HEAD` and the lock before and after. Stop if either changed while you worked.

### 5. Verify

```bash
git show --stat --oneline HEAD
git status --short
```

The commit's file list equals the approved list, and the remaining status lines match what
step 1 showed.

## Pitfalls

- A file you edited "reverts" while you work: another agent's commit ran a hook that stashed
  unstaged changes. Stage early and verify through the index.
- Two branches checked out through one worktree cause lock failures. Lease a checkout with
  `worktree-lease` instead of adding a second branch to this tree.
- Don't report a commit you can't see in `git show`. Report the hash, the file count and the
  hook result, nothing more.

## Stop if

- The staged list holds a path the user didn't approve, and it can't be unstaged without
  touching someone else's work.
- `index.lock` is still there after two checks a minute apart.
- A hook fails twice on the approved files. Report the output word for word; don't bypass it.
