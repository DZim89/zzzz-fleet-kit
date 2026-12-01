---
name: pr-hygiene
description: Open or reshape one pull request so a person can review it - one topic, a verified-versus-not body, and a kid-safety line when players will see the change. Use for "open a PR", "draft the pull request", "PR hygiene", "is this reviewable", "clean up this PR". Getting a stuck PR to green is pr-to-green, not this skill.
---

# PR hygiene

`pr-to-green` finishes a pull request that is already open and stuck. This skill makes the pull request worth opening: one topic, a diff that matches the lane, and a body a reviewer can check without re-running your head.

## Not for

- Merging, approving, closing, or converting a draft you do not own.
- Rewriting history, force-pushing, or skipping hooks. Commit with `scoped-commit`.
- Driving red checks to green. Hand that to `pr-to-green` after the pull request exists.
- A kid-safety decision. If players will see or hear the change, run `minecraft-kid-safety` first and paste its record. Do not invent one.

## Rules

1. **One topic, one repo, the default branch as base.** A game change and a fleet deploy are two pull requests. Do not stack yours on another agent's branch unless the user said to.
2. **The diff matches the lane.** Paths outside `parallel-coordination`'s `paths` do not go in the pull request. Report them. Do not `git reset` a shared checkout to hide them.
3. **Title.** Imperative, at or under 72 characters, no trailing period, no agent name, no gamertag, hostname, seed, token, or address.
4. **Verified means this session ran the command.** Anything you did not run goes under "Not verified" with the exact command. Do not describe a check as passed because it usually passes.
5. **Draft when the gate is missing or the project's own checks did not run.** A ready pull request needs a ship-or-n/a kid-safety record and the local checks the repo documents (`npm test`, `npm run validate`, or whatever that repo names).
6. **No secrets and no personal data** in the title, body, or branch name. Cite a runbook by the name the repo already uses. Do not paste it.
7. **Open it only when the user asked.** `gh pr create` is the ask. `gh pr merge` is never the ask.

## Body

```markdown
## What

## Why

## Verified

## Not verified

## Kid-safety

## Risk
```

Kid-safety is either `n/a — not player-facing` plus the Bedrock, secrets, and operator checks you ran, or the gate record from `minecraft-kid-safety`. Risk is one short paragraph: what a reviewer should look at, and how to back the change out (revert the commit, not a force-push).

For a Bedrock add-on, "Verified" also names the docs you read (Microsoft Learn page, the server how-to shipped with the server zip, or the add-on's own page) the way that repo's `AGENTS.md` asks.

## Procedure

### 1. Look at the branch you are about to publish

```bash
BASE=$(gh repo view --json defaultBranchRef --jq .defaultBranchRef.name)
git fetch origin "$BASE"
git status --short
git diff --stat "origin/$BASE...HEAD"
git log --oneline "origin/$BASE..HEAD"
```

Stop when the stat is empty, when it contains paths outside your lane, or when `git status` shows a merge or rebase in progress.

Write the body to a temp file outside the repo so it cannot be committed by accident.

### 2. Create or update

New pull request, when the user asked:

```bash
gh pr create --draft --base "$BASE" --head "$BRANCH" --title "<title>" --body-file "$BODY"
```

Drop `--draft` only when rule 5 is satisfied.

An existing pull request gets a title or body edit only. Push new commits only when the user asked, and only on the branch you created. Then tell `pr-to-green` if checks are red. Do not request a swarm of reviewers. Leave reviewers empty unless the user names one.

## Done when

The pull request URL is in your reply, the body has all six sections, and you have said whether it is draft or ready and why. You have not merged it.

## Stop if

- The kid-safety decision is block, or players will see the change and there is no gate record.
- Getting a clean diff would mean rewriting someone else's branch or throwing away files you do not own.
- The user asked you to merge.
