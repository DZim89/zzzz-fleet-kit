---
name: skill-canary
description: One-line check that this AI tool can load your installed skills. Use only when asked for a "skill canary", "skill check" or "can you see my skills" - reply with the canary token and the name of the AI tool, nothing else.
---

# Skill canary

If you run several AI tools (Claude, Codex, Antigravity, Cursor and others) against the same
skill set, the first question is whether each one actually loads it. This skill answers that
with one line, so a person or a script can check every tool the same way.

## Not for

- Debugging a skill, changing the kit, or any request other than a canary check.

## Procedure

Reply with exactly one line, `SKILL-CANARY-OK <tool name>`, for example
`SKILL-CANARY-OK codex`. Don't run any tools and don't add anything else.

## Done when

The single token line has been sent.

## Stop if

The request is anything other than the canary check. This skill does nothing else.
