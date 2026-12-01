---
name: session-close-out
description: End-of-session close-out for any AI coding session that changed a repository - audits every claim the session made against real evidence, writes one log entry that separates verified from unverified, updates the status file only when no other agent is writing it, and lists open follow-ups. Use for "wrap up", "close out the session", "write the session log", "end of session", or when a session that changed state is about to end without a record.
---

# Session close-out

When several AI agents work one project, the next session only knows what the last one wrote
down. A session that ends without a record makes the next one redo work or contradict it. This
skill turns the close-out into a short, honest ceremony.

## Not for

- Rewriting or tidying older log entries. The log is append-only.
- Committing or pushing. Pair it with `scoped-commit` if the user wants the record committed.

## Find the project's record files first

Look for the files the project already uses and use those, in this order: a session log
(`JOURNAL.md`, `LOG.md`, `docs/log/`, or a `CHANGELOG.md` "Unreleased" section), a status file
(`STATUS.md`, `PROGRESS.md`), and a notes or memory folder. If none exist, ask once whether to
create `JOURNAL.md` at the repository root; don't invent a structure without asking.

## Rules

1. **Unverified claims are recorded, never dropped.** A claim whose check didn't run in this
   session is listed as "to verify" with the exact command that would check it.
2. **The log is append-only, newest at top.** Re-read the live file right before you add your
   entry, because another agent may have written since you last looked. Check afterwards that
   the older content is intact.
3. **The status file has a concurrency gate.** If the log or status file changed in the last
   30 minutes from another session, or today's entries show another agent mid-task, leave the
   status file alone and say so in your entry. Status that is a little stale is cheaper than
   status that two writers corrupted. If `parallel-coordination` left a lane file, update the
   note in your own lane instead of the shared status file. Release your `worktree-lease` only
   when your tree is clean.
4. **Point at live sources instead of copying numbers.** Cite the file or command that owns a
   number so the entry doesn't freeze a value that will change.

## Procedure

1. **Gather evidence, read only.**
   ```bash
   git status --short
   git log --oneline --since="12 hours ago"
   git diff --stat
   ```
   Note when the log and status files were last changed, and by whom if git shows it.
2. **Audit the claims.** List what this session says it did. Mark each one verified (the check
   ran and its output is in this session) or to-verify (with the exact command).
3. **Write the entry.** Lead with the verdict in one line, then: the ask, what was done, what
   was verified, what is still to verify, and the next step. Aim for about 250 words; longer
   detail belongs in a separate note the entry links to.
4. **Status file.** Apply the gate in rule 3. If the gate is open, make the smallest edit that
   makes the status true, re-reading each section right before you change it.
5. **Durable notes.** For any lesson or decision that will matter beyond this week, add a note
   in the project's notes folder and its index line, if the project keeps an index.
6. **Verify your own close-out.** Re-read the log's top entry and confirm the older content is
   unchanged below it.

## Done when

- Every claim is either verified or listed with its check.
- One entry sits at the top of the log, and the older content is intact.
- The status decision was made by the gate and recorded either way.

## Stop if

- The tree is mid-merge or mid-rebase, or the log file won't parse. Report it instead of
  writing on top of broken state.
- You are about to edit an older entry.
