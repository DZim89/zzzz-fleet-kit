# Fleet map — ZzzZDevelopment, AI agents, Minecraft ops

How this public plugin marketplace fits the rest of the stack. Skills here are
safe to copy into any checkout. Private company files, live worlds and host
secrets stay in their own repos.

## Three roles

```
ZzzZDevelopment          this kit                 Minecraft ops
(company / brand)   ->   (agent skills)     ->   (Bedrock world + host)
private material         public marketplace      world/add-on repo
                         install once            + fleet host repo
```

| Role | What agents should do | What never lives here |
|---|---|---|
| **ZzzZDevelopment** | Brand, formation, private product notes, company-only skills | Live Minecraft worlds, BDS units, pack binaries |
| **ZzzZ Fleet Kit (this repo)** | Multi-agent git hygiene + Minecraft ops *procedure* | Secrets, world saves, vendored packs, deploy keys |
| **Minecraft world / add-on** | Signature Bedrock packs, Script API, pack lock, server *templates*, design docs | Host systemd, backups, live `db/` / `level.dat` |
| **Fleet host** | BDS install, backup, pack loader, watchdog, network/firewall | Add-on source of truth, lore, pack-lock edits |

Install the kit once, then every agent in the fleet loads the same skills:

```bash
/plugin install zzzz-fleet-kit --marketplace DZim89/zzzz-fleet-kit
```

Confirm with `skill canary` → `SKILL-CANARY-OK <tool>`.

## Which skill, which side

| Ask | Skill | Repo side |
|---|---|---|
| Commit only these files while other sessions are dirty | `scoped-commit` | any |
| End the session with verified vs still-to-check | `session-close-out` | any |
| Unstick a PR (conflicts, red checks, review threads) | `pr-to-green` | any |
| Did this tool load the kit? | `skill-canary` | any |
| Bedrock pack, lock file, BDS, allowlist, backup, host units | `minecraft-ops` | world/add-on **or** fleet host, not both in one commit |

`minecraft-ops` is the bridge: it forces the agent to pick **world/add-on** or
**fleet host**, keep pack pins (version + license + SHA-256) out of git as
binaries, leave world saves and secrets out of the tree, and refuse Java-edition
or off-server player chat.

## Operator loop

1. Install this kit in Claude, Codex, Cursor and any other agent on the repo.
2. Point world/add-on work at the Minecraft world repo; point BDS/backup/loader
   work at the fleet host repo.
3. One topic per branch. Use `scoped-commit` so a pack-lock edit cannot sweep in
   another agent's add-on WIP.
4. Verify with the repo's own commands (`npm test` / `npm run validate` on the
   world repo; the host's backup and loader checks on the host repo). Do not
   boot BDS from the world checkout.
5. Drive the PR with `pr-to-green`. A human merges. Host deploy happens only
   after that merge, from the host repo, with a backup first.

## What this repo will not hold

- API keys, tokens, RCON, account logins, or `.env` files
- World saves, player data, or pack zip files
- Private company brand sheets or formation records (those stay in the
  ZzzZDevelopment repo)

If a change needs any of those, stop and tell the operator. The kit is
procedure only: no hooks, no MCP servers, no network of its own.
