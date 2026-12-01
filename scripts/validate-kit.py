#!/usr/bin/env python3
"""Validate ZzzZ Fleet Kit marketplace, plugin manifests, and skill frontmatter.

No network. No secrets. Exit 0 when the kit is internally consistent.
"""
from __future__ import annotations

import json
import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
PLUGIN = ROOT / "zzzz-fleet-kit"
SKILLS = PLUGIN / "skills"

SECRET_RE = re.compile(
    r"""(?ix)
    (
      (api[_-]?key|secret|token|password|rcon[_-]?password)
      \s*[:=]\s*['\"]?[A-Za-z0-9/+=_-]{12,}
    )
    |
    (ghp_[A-Za-z0-9]{20,})
    |
    (github_pat_[A-Za-z0-9_]{20,})
    |
    (sk-[A-Za-z0-9]{20,})
    """
)

PLACEHOLDER_HINT = re.compile(r"[<>]|your-|example|changeme|placeholder|TODO", re.I)


def fail(msg: str) -> None:
    print(f"FAIL: {msg}", file=sys.stderr)


def load_json(path: Path) -> dict:
    try:
        data = json.loads(path.read_text(encoding="utf-8"))
    except FileNotFoundError:
        fail(f"missing {path.relative_to(ROOT)}")
        raise SystemExit(1)
    except json.JSONDecodeError as exc:
        fail(f"invalid JSON in {path.relative_to(ROOT)}: {exc}")
        raise SystemExit(1)
    if not isinstance(data, dict):
        fail(f"{path.relative_to(ROOT)} is not a JSON object")
        raise SystemExit(1)
    return data


def parse_frontmatter(path: Path) -> dict[str, str]:
    text = path.read_text(encoding="utf-8")
    if not text.startswith("---\n"):
        fail(f"{path.relative_to(ROOT)} is missing YAML frontmatter")
        raise SystemExit(1)
    end = text.find("\n---\n", 4)
    if end < 0:
        fail(f"{path.relative_to(ROOT)} frontmatter is not closed")
        raise SystemExit(1)
    body = text[4:end]
    fields: dict[str, str] = {}
    key: str | None = None
    for raw in body.splitlines():
        if not raw.strip():
            continue
        if raw.startswith(" ") and key:
            fields[key] = fields[key] + " " + raw.strip()
            continue
        if ":" not in raw:
            fail(f"{path.relative_to(ROOT)} frontmatter line has no key: {raw!r}")
            raise SystemExit(1)
        key, value = raw.split(":", 1)
        key = key.strip()
        fields[key] = value.strip()
    return fields


def skill_dirs() -> list[Path]:
    if not SKILLS.is_dir():
        fail("zzzz-fleet-kit/skills/ is missing")
        raise SystemExit(1)
    return sorted(p for p in SKILLS.iterdir() if p.is_dir() and not p.name.startswith("."))


def scan_secrets(path: Path) -> list[str]:
    hits: list[str] = []
    text = path.read_text(encoding="utf-8", errors="replace")
    for match in SECRET_RE.finditer(text):
        snippet = match.group(0)
        if PLACEHOLDER_HINT.search(snippet):
            continue
        hits.append(f"{path.relative_to(ROOT)}: {snippet[:48]}")
    return hits


def main() -> int:
    errors = 0
    plugin = load_json(PLUGIN / ".claude-plugin" / "plugin.json")
    codex = load_json(PLUGIN / ".codex-plugin" / "plugin.json")
    claude_market = load_json(ROOT / ".claude-plugin" / "marketplace.json")
    agents_market = load_json(ROOT / ".agents" / "plugins" / "marketplace.json")

    name = plugin.get("name")
    version = plugin.get("version")
    if name != "zzzz-fleet-kit":
        fail(f"plugin name is {name!r}, expected 'zzzz-fleet-kit'")
        errors += 1
    if not isinstance(version, str) or not re.fullmatch(r"\d+\.\d+\.\d+", version):
        fail(f"plugin version is {version!r}, expected semver X.Y.Z")
        errors += 1
    if codex.get("name") != name:
        fail("Codex plugin name does not match Claude plugin name")
        errors += 1
    if codex.get("version") != version:
        fail("Codex plugin version does not match Claude plugin version")
        errors += 1
    if codex.get("skills") != "./skills/":
        fail("Codex plugin skills path must be ./skills/")
        errors += 1

    claude_plugins = claude_market.get("plugins") or []
    if not claude_plugins or claude_plugins[0].get("source") != "./zzzz-fleet-kit":
        fail("Claude marketplace source must be ./zzzz-fleet-kit")
        errors += 1
    if claude_plugins and claude_plugins[0].get("version") != version:
        fail("Claude marketplace version does not match plugin version")
        errors += 1
    if claude_plugins and claude_plugins[0].get("name") != name:
        fail("Claude marketplace plugin name does not match")
        errors += 1

    agents_plugins = agents_market.get("plugins") or []
    source = (agents_plugins[0].get("source") or {}) if agents_plugins else {}
    if source.get("path") != "./zzzz-fleet-kit":
        fail("Agents marketplace path must be ./zzzz-fleet-kit")
        errors += 1

    skills = skill_dirs()
    if len(skills) < 4:
        fail(f"expected at least 4 skills, found {len(skills)}")
        errors += 1

    names: list[str] = []
    required = {
        "scoped-commit",
        "session-close-out",
        "pr-to-green",
        "skill-canary",
        "minecraft-ops",
    }
    for skill in skills:
        skill_md = skill / "SKILL.md"
        if not skill_md.is_file():
            fail(f"{skill.relative_to(ROOT)} is missing SKILL.md")
            errors += 1
            continue
        meta = parse_frontmatter(skill_md)
        skill_name = meta.get("name", "")
        desc = meta.get("description", "")
        names.append(skill_name)
        if skill_name != skill.name:
            fail(f"{skill.name}/SKILL.md name {skill_name!r} != directory name")
            errors += 1
        if len(desc) < 40:
            fail(f"{skill.name} description is too short for agent routing")
            errors += 1
        body = skill_md.read_text(encoding="utf-8")
        for heading in ("## Not for", "## Stop if"):
            if heading not in body:
                fail(f"{skill.name} is missing {heading}")
                errors += 1

    missing = required - set(names)
    if missing:
        fail(f"missing required skills: {', '.join(sorted(missing))}")
        errors += 1

    readme = (PLUGIN / "README.md").read_text(encoding="utf-8")
    for skill_name in names:
        if f"`{skill_name}`" not in readme:
            fail(f"plugin README does not list `{skill_name}`")
            errors += 1

    root_readme = (ROOT / "README.md").read_text(encoding="utf-8")
    if "zzzz-fleet-kit" not in root_readme:
        fail("root README does not mention zzzz-fleet-kit")
        errors += 1
    if "docs/fleet-map.md" not in root_readme:
        fail("root README does not link docs/fleet-map.md")
        errors += 1

    secret_hits: list[str] = []
    scan_roots = [
        ROOT / "README.md",
        ROOT / "docs",
        ROOT / "scripts",
        ROOT / ".github",
        PLUGIN,
    ]
    for scan_root in scan_roots:
        if scan_root.is_file():
            secret_hits.extend(scan_secrets(scan_root))
            continue
        if not scan_root.exists():
            continue
        for path in scan_root.rglob("*"):
            if not path.is_file():
                continue
            if path.suffix.lower() in {".svg", ".png", ".jpg", ".ico", ".webp"}:
                continue
            secret_hits.extend(scan_secrets(path))
    if secret_hits:
        for hit in secret_hits:
            fail(f"possible secret {hit}")
        errors += 1

    if errors:
        print(f"{errors} check(s) failed", file=sys.stderr)
        return 1

    print(f"OK  plugin={name} version={version} skills={len(skills)}")
    for skill_name in names:
        print(f"OK  skill {skill_name}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
