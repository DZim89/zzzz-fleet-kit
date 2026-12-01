---
name: config-resolve
description: Resolve the one development config this session may read before editing env files, compose overrides, or environment settings in a checkout other agents share. Use for "which config", "development config", "failed resolving development", "don't overwrite .env", "config is missing", or before changing environment-specific settings.
---

# Config resolve

Several agents on one repository will each try to "fix" configuration. The usual wreck is an invented `development` file, a committed secret, or a local `.env` overwritten while another session still needs it. This skill names exactly one config from evidence already in the tree, or stops and lists the candidates.

## Not for

- Creating a config the project does not already have. A missing name is a finding, not a blank to fill.
- Committing. If the user wants the resolved file committed, use `scoped-commit`, and never include a gitignored path.
- Choosing a branch, a worktree, or which source files to edit.

## What counts as a config

Environment files and environment-named settings, not application source. Typical names:

- `.env`, `.env.development`, `.env.local`, `.env.example`
- `config/development.*`, `config/environments/development.*`
- `appsettings.Development.json`, `settings/development.py`
- `compose.override.yml`, `docker-compose.override.yml`
- whatever path the project's README, `AGENTS.md`, or `CLAUDE.md` calls the development config

Templates (`.example`, `.sample`, `.template`) are not the development config. They are the safe file to edit when the task is "add a key".

## Procedure

### 1. Read the tree, do not write

```bash
git status --short
# Ignored overrides are invisible to plain status. Include them explicitly.
git status --short --ignored --untracked-files=all -- .env .env.local .env.development \
  compose.override.yml docker-compose.override.yml 2>/dev/null || true
git ls-files -- '*.env*' '*development*' '*Development*' 'appsettings*.json' 'compose*.yml' 'compose*.yaml' 'config/*'
git check-ignore -v -- .env .env.local .env.development compose.override.yml docker-compose.override.yml 2>/dev/null || true
# Existence without ownership: an ignored file that already exists belongs to someone.
for f in .env .env.local .env.development compose.override.yml docker-compose.override.yml; do
  [ -e "$f" ] && echo "EXISTS $f"
done
```

Search README, `AGENTS.md`, and `CLAUDE.md` for the words `development` and `.env`. Note every dirty, untracked, **or ignored** path from `git status` (including `--ignored`) that matches the list above. Those lines belong to whoever edited them. Leave them.

Do not print file contents. If you must confirm a key exists, print the key name only.

### 2. Resolve one path

Apply the first rule that matches:

1. The user named a path and that path exists. Use it.
2. The project docs name one development config and that path exists. Use it.
3. Exactly one conventional development file exists (`.env.development`, `config/development.*`, `config/environments/development.*`, `appsettings.Development.json`, `settings/development.py`). Use it.

Zero matches, or more than one match at the winning rule: stop. List every candidate with one line of evidence each (documented name, conventional name, or dirty/ignored in the worktree). Do not create a file to make the name resolve. Do not pick the one that looks newest.

### 3. Classify it before any edit

| Class | How you know | What you may do |
|---|---|---|
| Template | name ends in `.example`, `.sample`, or `.template`, and it is tracked | Edit key names the task asked for. Never write real secret values. |
| Tracked defaults | tracked, and `git check-ignore` does not ignore it | Edit only when this task is that file and step 1 shows it clean. |
| Local override | untracked or ignored (`.env`, `*.local`, an ignored compose override) | Read key names if the task needs them. Do not commit it. **Treat an existing ignored/untracked override as already owned.** Absence from plain `git status` is not "clean" — ignored files are omitted there by design. Overwrite only when this session created the file in this turn, or the user explicitly approved overwriting that path. |

A tracked file that already holds secret-looking values (keys, tokens, passwords) is a finding. Report the path and stop. Do not copy those values into another file, the chat, or a commit.

### 4. Edit only the resolved file, and only the asked keys

Change the one path from step 2, and only when step 3 allows the edit. Do not also update a template, a local override, and a production file "to keep them in sync" unless the user named each path.

After an allowed edit, re-check with both:

```bash
git status --short -- path/you/edited
git status --short --ignored --untracked-files=all -- path/you/edited
```

Confirm the only new or changed config line is the one you edited. If the path is ignored, the second command is the one that can see it; the first must not be treated as proof of a clean tree.

## Done when

The reply names one path, why that path won, whether it is tracked or ignored, whether the file already existed on disk, and whether the worktree (including ignored status) already showed it dirty or owned. Or the reply stops with the candidate list and no file was created or overwritten.

## Stop if

- The name `development` matches nothing, or matches more than one plausible file.
- The only copy is already dirty / ignored-and-existing and those edits are not yours, and the user did not approve an overwrite.
- Resolving it would mean inventing a file, printing or copying a secret, or staging a gitignored path.
