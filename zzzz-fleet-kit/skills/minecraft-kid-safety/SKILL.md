---
name: minecraft-kid-safety
description: Gate Minecraft changes before they are committed or opened as a pull request, so kid-facing content stays family-friendly and on Bedrock. Use for Zimmerman Realms, player-facing text, names, dialogue, lore, quests, UI, voice, art, music, chat scripts, "content screen", "is this safe for kids", or any repo whose AGENTS.md sets kid-safety rules. The repo's live rules win over this skill.
---

# Minecraft kid-safety gate

Players of this world include children. A change they can see or hear does not ship on the author's word. This skill is the gate in front of `scoped-commit` and `pr-hygiene`. It does not create content, and it does not waive a rule.

## Not for

- Deploying the server, restarting it, or editing firewall, allowlist, or secrets. Those stay a separate fleet lane, and only when the user asked.
- Rating your own work. The author runs the hard-rules check. A different agent or model rates the content.
- Java edition, Forge, Fabric, or a proxy that lets Java clients in. Bedrock behavior packs, resource packs, and Script API only, unless the repo's `AGENTS.md` states a narrower exception. Do not widen that exception. Do not add one.

## Which files are the rules

Read them in this session, before you judge:

- The game repo's `AGENTS.md`.
- The content-review doc it names.

If those files and this skill disagree, the files win. Record the path and the commit you read (`git log -1 --format=%h -- <file>`). If this checkout is the fleet repo rather than the game repo, do not author player-facing lines here. Point at the game repo and stop.

## Hard rules

Fail closed. Any miss is a block.

| Rule | Pass looks like |
|---|---|
| Audience | Family-friendly. No gore. |
| Relationships | NPC friendships are platonic. No dating, romance, or marriage. |
| Original IP | Mechanics may take inspiration. Names, characters, creatures, places, items, quest text, UI, textures, models, and audio are original. Apply a naming exception only when `AGENTS.md` already states it, and only as written. |
| No live model in front of players | Scripts do not run a free-text chat with players. Runtime lines come from screened pools. An exception in `AGENTS.md` is followed as written, including its classifier and its ban on keeping player data. Do not invent a new chat, voice, or screenshot feature. |
| Data stays on the server | Player chat, screenshots, and voice are not sent off the machine. |
| Voice | Pre-rendered from screened text. Not a live model. Not a clone or impression of a real person. An accent is not a caricature. |
| One operator | No admin or operator grant by tag, item, command, or scoreboard. A claim permission stays inside that claim. Open build land stays open. |
| Packs | Community packs are pinned with version, license, and hash in the repo's lock file. Pack bytes are not vendored into the repo. |
| Secrets | No tokens, seeds, hostnames, or personal data in the diff. |

Content that would fail this table is not drafted "to see what the reviewer says." The gate is a backstop, not a reason to write it.

## Procedure

### 1. Classify the diff

```bash
BASE=$(git rev-parse --abbrev-ref origin/HEAD 2>/dev/null | sed 's|^origin/||')
git diff --name-only "origin/${BASE:-main}...HEAD"
git diff --name-only
```

Player-facing means text, names, dialogue, lore, quests, UI strings, signs, books, voice, art, music, sound, or a script that shows a message or form to a player. Everything else is infra.

### 2. Hard-rules check

Walk the table against the live `AGENTS.md` and the diff. Quote the rule you used. A hard-rule miss stops the procedure: decision `block`. Name the rule. Offer one PG alternative that does not repeat the disallowed material. Do not commit.

### 3. Independent rating, player-facing only

A different agent or model than the author rates each player-facing item G, PG, PG-13, or R, and checks original IP.

| Rating | Decision |
|---|---|
| G or PG, hard rules passed | `ship` |
| PG-13 | `tone-down`. The author rewrites to PG and this step runs again. Do not escalate a PG-13. |
| R, or the reviewer is unsure whether it could be R | `block`. The operator named in `AGENTS.md` reviews. List the path, the reason, and a PG alternative. Do not paste the blocked text into the pull request, the journal, or any file that will be committed. |

No second reviewer in this session means `block`, not `ship`. The author does not fill in the rating.

On `ship`, record `approved_by: agent-screen:<reviewer>`, the date, and a hash per player-facing file:

```bash
git hash-object -- <path>
```

### 4. Infra-only

Skip the rating. Record `Kid-safety: n/a — not player-facing` and the Bedrock, secrets, and operator checks you actually ran.

## Gate record

Put this in the reply and in the pull request's Kid-safety section:

```text
Kid-safety gate
- Surface: player-facing | infra
- Rules read: <path> @ <sha>
- Hard rules: pass | fail (<rule>)
- Rating: G | PG | PG-13 | R | unsure | n/a
- Reviewer: <other agent, or none>
- Decision: ship | tone-down | block
- Record: approved_by: agent-screen:<reviewer> <date> <hash>
```

## Done when

The record is in the reply, the decision is one of the three, and a `block` has not been committed or opened as a ready pull request.

## Stop if

- You are asked to waive a hard rule, to self-rate, or to ship with no second reviewer.
- You are asked to add Java edition code, a romance or marriage system, gore, a live voice, a cloned voice, or a path that sends player text off the server.
- The live rule files are missing in a repo the user called kid-facing. Report that. Do not apply a guessed exception.
