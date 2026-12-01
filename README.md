# ZzzZDevelopment plugins

This repository is a plugin marketplace from ZzzZDevelopment. It holds one plugin today:
**[ZzzZ Fleet Kit](zzzz-fleet-kit/)**, a set of skills for running several AI coding agents
(Claude, Codex, Antigravity, Cursor and others) on one repository without them stepping on
each other — including Bedrock Minecraft ops that must stay split from company and host
trees. See the plugin's README for what each skill does, what it runs, and how to install
it in each tool.

How the company repo, this kit, and Minecraft world/host repos fit together:
**[docs/fleet-map.md](docs/fleet-map.md)**.

```bash
/plugin install zzzz-fleet-kit --marketplace DZim89/zzzz-fleet-kit
```

Validate the marketplace and skills locally (also the GitHub Actions check):

```bash
python3 scripts/validate-kit.py
```

Licensed under MIT; see `zzzz-fleet-kit/LICENSE`.
