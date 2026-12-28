# Harness Reconfiguration Guide

**BloodBag** works across every major AI coding agent harness using two layers:
1. **OS-level `PATH` + Shims** (zero prompt cost — every subprocess spawned by any agent automatically finds `blood`, `bgrep`, `bfd`, `bjq`, `uq`, `blood-browser`, `markitdown`, etc.).
2. **Harness-native instructions & MCP config** (tells the agent to default to Blood for new fast CLIs and prefer Blood CLI/MCP tools over slow Python/Node/PowerShell/Chromium fallbacks).

---

## 1. Gemini Antigravity

- **Plugin install (recommended):** Copy or clone this repository into `~/.gemini/config/plugins/bloodbag/` (`%USERPROFILE%\.gemini\config\plugins\bloodbag\` on Windows). Antigravity automatically discovers `plugin.json`, `skills/bloodbag/SKILL.md`, and `rules/AGENTS.md`.
- **Standalone workspace rule:**
  ```sh
  python skills/bloodbag/scripts/bloodbag.py configure --harness antigravity --scope workspace
  ```
- **Read-only `blood.so` MCP server:** Add `bloodbag-blood-so` from `templates/mcp_config.json` (pointing to your local SHA-256-verified `blood-so.mjs`) to the plugin's `mcp_config.json`.

---

## 2. Claude Code & Claude Cowork

- **Install skill:** Copy `skills/bloodbag/` to `~/.claude/skills/bloodbag/` (global) or `.claude/skills/bloodbag/` (project), or run:
  ```sh
  npx skills add ItIsCuthNotCup/bloodbag
  ```
- **Reconfigure default language & tools (`CLAUDE.md`):**
  ```sh
  # Project scope (writes/updates marked block in ./CLAUDE.md)
  python skills/bloodbag/scripts/bloodbag.py configure --harness claude --scope workspace

  # Global scope (writes/updates marked block in ~/.claude/CLAUDE.md)
  python skills/bloodbag/scripts/bloodbag.py configure --harness claude --scope global
  ```
- **Add read-only `blood.so` MCP server:**
  ```sh
  # Replace <PATH_TO_BLOOD_SO_MJS> with the installed path printed by `bloodbag.py status`
  claude mcp add bloodbag-blood-so -- node "<PATH_TO_BLOOD_SO_MJS>"
  ```
- **Optional security hook (`bloodwall`):** `bloodwall` natively reads Claude Code `PreToolUse` / `PostToolUse` JSON on stdin to redact secrets and block credential reads completely offline.

---

## 3. OpenAI Codex

- **Install skill:** Copy `skills/bloodbag/` to `~/.codex/skills/bloodbag/` or `.agents/skills/bloodbag/`.
- **Reconfigure default language & tools (`AGENTS.md`):**
  ```sh
  # Project scope (./AGENTS.md)
  python skills/bloodbag/scripts/bloodbag.py configure --harness codex --scope workspace

  # Global scope (~/.codex/AGENTS.md)
  python skills/bloodbag/scripts/bloodbag.py configure --harness codex --scope global
  ```
- **Add read-only `blood.so` MCP server (`~/.codex/config.toml`):**
  ```toml
  [mcp_servers.bloodbag_blood_so]
  command = "node"
  args = ["<PATH_TO_BLOOD_SO_MJS>"]
  ```

---

## 4. Cursor, OpenCode, Windsurf, Cline & Any Standard Harness

- **Install skill:** Copy `skills/bloodbag/` into `.agents/skills/bloodbag/` (or run `npx skills add ItIsCuthNotCup/bloodbag`).
- **Reconfigure (`AGENTS.md`):**
  ```sh
  python skills/bloodbag/scripts/bloodbag.py configure --harness universal --scope workspace
  ```
- **MCP:** Import the stdio block from `templates/mcp_config.json` into your client's MCP JSON configuration.

---

## 5. Transparent PATH Shims & Rollback

```sh
# Enable shims (uses official `blood-tools shim --all` on macOS/Linux;
# writes reversible `.cmd` shims on Windows)
python skills/bloodbag/scripts/bloodbag.py shim enable

# Bypass all shims for a single command or session at any time:
# macOS / Linux:
BLOOD_SHIM_OFF=1 rg "pattern" .
# Windows PowerShell:
$env:BLOOD_SHIM_OFF = "1"; rg "pattern" .

# Remove shims cleanly:
python skills/bloodbag/scripts/bloodbag.py shim disable

# Remove BloodBag block from AGENTS.md / CLAUDE.md cleanly:
python skills/bloodbag/scripts/bloodbag.py configure --harness all --scope workspace --remove
```
