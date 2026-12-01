---
name: minecraft-ops
description: Coordinate Bedrock Minecraft world, add-on, pack-lock and host-ops work across several AI coding agents without mixing repos, vendoring packs, committing worlds or secrets, or deploying from the wrong tree. Use for "Minecraft ops", "Bedrock server", "pack lock", "BDS", "behavior pack", "resource pack", "allowlist", "world backup", or when a session might touch a Minecraft world repo and a fleet host repo in the same ask.
---

# Minecraft ops

Splits Minecraft Bedrock work so a fleet of agents can change add-ons, pack pins and host
ops without stepping on a live world, a pack lock, or each other. Pair with `scoped-commit`
for the file list, `session-close-out` for the record, and `pr-to-green` for the PR.

## Not for

- Java, Forge, Fabric, Paper, Spigot, Geyser or hybrid Java/Bedrock stacks.
- Booting Bedrock Dedicated Server (BDS) from a world/add-on checkout.
- Publishing, signing in, or storing account logins, RCON, tokens or allowlist secrets.

## Which repo

Ask once if the checkout is unclear. One session owns one side.

| Side | Lives here | Never put here |
|---|---|---|
| World / add-on | Signature behavior + resource packs, Script API source, pack lock (version, license, SHA-256), server *templates*, design docs | Host units, live worlds, pack binaries, backups |
| Fleet host | BDS install, systemd/watchdog, backup job, pack loader, firewall/network monitor | Add-on source of truth, lore, pack lock edits |

If the user names both, finish the world/add-on change first and stop before host deploy unless
they explicitly asked to deploy.

## Rules

1. **Bedrock only.** Xbox and Windows clients load behavior packs, resource packs and
   `@minecraft/server` JavaScript. Do not add Java-mod advice, loaders or ports.
2. **Stable Script API by default.** Use `@minecraft/server` and `@minecraft/server-ui`.
   Anything `-beta` must be named in the PR, with the Microsoft Learn page you checked.
3. **Pin community packs; do not vendor them.** Record source, version, license and SHA-256 in
   the lock file. Pack zips stay on the operator's artifact store, not in git.
4. **World saves stay off git.** Do not add `level.dat`, region, db, or player data. Templates
   (`server.properties`, permissions) are fine; live copies are not.
5. **No secrets.** No passwords, tokens, keys, RCON, or account logins. Gamertags in an
   allowlist template are the only player identifiers that belong in a repo, and only when
   the operator already keeps them there.
6. **Kid-facing safety.** Age-appropriate content only. No player-to-AI chat that sends player
   text off the server. Add-on scripts must not grant operator from a tag, item or command.
   Runtime NPC text comes from screened pools, not free generation.
7. **Original IP.** Mechanics may follow well-known games; names, art, sound, quest text and
   code must be original. Do not copy Java mods whose license forbids a Bedrock port.
8. **Cite current docs.** Bedrock and Script API versions move often. Before version-specific
   code, check Microsoft Learn Minecraft Creator docs and the `bedrock_server_how_to.html`
   inside the BDS zip this host actually runs. Name those sources in the PR.
9. **Do not deploy from the world repo.** Host start, stop, backup, pack install and firewall
   changes belong in the fleet host tree, after the world/add-on PR is the one the operator
   wants live.
10. **One topic per branch.** Add-on code, lock-file pins, design docs and host units do not
    share a commit unless the user approved that set for `scoped-commit`.

## Procedure

1. **Name the side and the tree.** World/add-on or fleet host. Record the checkout path.
   If another agent holds `index.lock`, wait; never delete it (`scoped-commit`).
2. **Read the lock and the templates before editing packs or server files.**
   ```bash
   git status --short
   test -f packs/lock.yaml && echo "lock present"
   test -d addon && echo "addon present"
   test -d services/minecraft && echo "host ops present"
   ```
3. **Change only the approved paths.** Prefer:
   - `addon/` for signature pack source
   - `packs/lock.yaml` (or the repo's named lock) for pins
   - `server/` for templates
   - `docs/` for design that the same PR's code depends on
   - `services/minecraft/` on the host repo for units, backup, loader, watchdog
4. **Verify with the repo's own checks**, not a booted BDS, unless the user asked for a live
   server test on their host.
   ```bash
   # world/add-on repo examples — run only what exists
   npm test
   npm run build
   npm run validate
   ```
5. **Host ops (only when asked).** Use the host repo's scripts and units. Take a backup
   before touching a live world. Do not rewrite backup output, and do not skip the pack
   SHA-256 check the loader already performs.
6. **Commit with `scoped-commit`.** Push and open a PR only if asked. Drive an existing PR
   with `pr-to-green`. Close the session with `session-close-out`.

## Done when

- The diff stays on one side of the table, the lock (if packs changed) still has version,
  license and SHA-256 for every pin, and the repo's listed checks passed on the approved
  files.
- The PR or close-out names what was verified (and the exact command for anything that was
  not, including an in-game BDS test if one is still due).

## Stop if

- The ask requires Java-edition code, vendoring a pack zip, committing a world save, writing
  a secret, sending player chat off-box, or deploying host units from the world/add-on repo.
- `index.lock` is still present after two checks a minute apart.
- A host change would run against a live world with no backup step.
