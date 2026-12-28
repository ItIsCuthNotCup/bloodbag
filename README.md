# BloodBag

**One safe, open-source Agent Skill & Plugin that reconfigures any AI coding agent to default to the [Blood](https://blood-lang.org/) programming language and SHA-256-verified Blood CLI tools from [`blood.so`](https://blood.so/).**

Works out of the box across **Gemini Antigravity**, **Claude Code**, **Claude Cowork**, **OpenAI Codex**, **OpenCode**, **Cursor**, **Windsurf**, and any harness supporting `SKILL.md` / `AGENTS.md` / MCP.

- **100% Open-Source Verified:** Every tool in BloodBag has an audited OSI-approved license (`MIT` or `Apache-2.0`). Unlicensed or proprietary repos are rejected automatically.
- **Zero-Dependency Stdlib Manager:** `skills/bloodbag/scripts/bloodbag.py` runs on pure Python 3.9+ stdlib (`dependencies = []`) on **Windows, macOS, and Linux**.
- **Fail-Closed Supply-Chain Security:** HTTPS allowlist, `revoked_versions` checks, SHA-256 verification *before* extraction, Zip-Slip/Tar-Slip protection, CI provenance (`github-actions[bot]` / SLSA), offline-only scanners, and built-in prompt-injection guardrails.
- **Real Measured Speedups — Not Hype:** Every speedup below was benchmarked directly on real workloads against standard PowerShell, Python, Rust `ripgrep`, and headless Google Chrome baselines.

---

## Real Measured Benchmarks (Windows 11 x64, Median Wall-Clock Time)

| Everyday Agent Workload | Blood Tool | Blood | Standard Baseline | Baseline | Speedup |
| :--- | :--- | ---: | :--- | ---: | ---: |
| Sort 200,000 lines (3.2 MB) | `bsort` | **13.8 ms** | PowerShell `Sort-Object` | 2,522.2 ms | **183.3x faster** |
| Filter 50,000 JSON objects (4.2 MB) | `bjq` | **8.4 ms** | PowerShell `ConvertFrom-Json` | 799.9 ms | **95.0x faster** |
| Headless DOM HTML dump (100 sections) | `blood-browser` | **9.0 ms** | Google Chrome `--headless=new` | 368.0 ms | **40.9x faster** |
| CSV numeric stats (200,000 rows, 5 MB) | `bcsv` | **8.6 ms** | Python `csv.DictReader` | 231.7 ms | **27.0x faster** |
| SHA-256 hash (10 MB file) | `bhash` | **12.7 ms** | PowerShell `Get-FileHash` | 224.9 ms | **17.7x faster** |
| Recursive file discovery (600 files) | `bfd` | **9.5 ms** | PowerShell `Get-ChildItem` | 157.9 ms | **16.6x faster** |
| Recursive regex search (600 files, 15 MB) | `bgrep` | **18.6 ms** | PowerShell `Select-String` | 294.3 ms | **15.9x faster** |
| Headless PNG screenshot | `blood-browser` | **26.4 ms** | Google Chrome `--headless=new` | 401.7 ms | **15.2x faster** |
| Disk usage JSON (600 files) | `bdu --json` | **15.9 ms** | PowerShell `Measure-Object` | 195.3 ms | **12.3x faster** |
| HTML -> Markdown (100 sections) | `markitdown` | **5.6 ms** | Python `html.parser` | 44.9 ms | **8.0x faster** |
| Filter 50,000 JSON objects (4.2 MB) | `bjq` | **8.4 ms** | Python `json.load` | 67.3 ms | **8.0x faster** |
| Recursive regex search (600 files, 15 MB) | `bgrep` | **18.2 ms** | Python `pathlib + re` | 102.3 ms | **5.6x faster** |
| Code line count JSON (600 files) | `blood-loc` | **17.9 ms** | Python line counter | 95.2 ms | **5.3x faster** |
| Sort 200,000 lines (3.2 MB) | `bsort` | **14.7 ms** | Python `sorted()` | 76.6 ms | **5.2x faster** |
| File discovery (600 files) | `bfd` | **9.5 ms** | Python `Path.rglob` | 46.1 ms | **4.9x faster** |
| YAML query (5,000 objects) | `uq` | **9.0 ms** | Python line parser | 40.5 ms | **4.5x faster** |
| Recursive regex search (600 files, 15 MB) | `bgrep` | **17.9 ms** | Rust `ripgrep` 15.1.0 (`rg`) | 31.3 ms | **1.75x faster** |

Run `python skills/bloodbag/scripts/bloodbag.py bench` anytime to verify numbers on your own hardware.

---

## Quick Start (Any Agent Harness)

### 1. Give Your Agent the Skill

- **Universal CLI (`skills.sh` / Claude Code / Codex / OpenCode / Cursor / Antigravity):**
  ```sh
  npx skills add ItIsCuthNotCup/bloodbag
  ```
- **Gemini Antigravity (Native Plugin — includes Skill + Always-On Rules):**
  ```sh
  git clone https://github.com/ItIsCuthNotCup/bloodbag.git ~/.gemini/config/plugins/bloodbag
  ```
  *(On Windows: clone into `%USERPROFILE%\.gemini\config\plugins\bloodbag`.)*
- **Claude Code / Claude Cowork (Manual Copy):**
  Copy `skills/bloodbag/` into `~/.claude/skills/bloodbag/` (or `.claude/skills/bloodbag/`).
- **OpenAI Codex (Manual Copy):**
  Copy `skills/bloodbag/` into `~/.codex/skills/bloodbag/` (or `.agents/skills/bloodbag/`).

Then simply prompt your agent:
> *"Use the `bloodbag` skill to install verified Blood tools and reconfigure this environment to default to Blood."*

### 2. Or Run the Manager Directly

```sh
# 1. Check host compatibility and current tools
python skills/bloodbag/scripts/bloodbag.py status

# 2. Preview, then install all SHA-256-verified Blood tools for your OS
python skills/bloodbag/scripts/bloodbag.py install --profile full --dry-run
python skills/bloodbag/scripts/bloodbag.py install --profile full

# 3. Enable reversible PATH shims (rg, fd, jq, awk, du -> bgrep, bfd, bjq, bawk, bdu)
#    Bypass anytime with BLOOD_SHIM_OFF=1
python skills/bloodbag/scripts/bloodbag.py shim enable

# 4. Reconfigure your agent harness (antigravity | claude | codex | universal | all)
python skills/bloodbag/scripts/bloodbag.py configure --harness all --scope workspace

# 5. Benchmark speedups locally
python skills/bloodbag/scripts/bloodbag.py bench
```

---

## What's Inside BloodBag

### Tier A — Official First-Party Core (`anomalyco/blood`, MIT)
Installed via SHA-256 + revocation-checked manifests from `https://anoma.ly/release/<tool>/cli/stable.json`:
- **`blood`** (`v0.0.25`) — Compiler, incremental checker, selective test runner, package manager & Wasm backend
- **`bgrep`**, **`bfd`**, **`bjq`**, **`bawk`**, **`bcsv`**, **`btoml`**, **`bdiff`**, **`bdu`**, **`bsort`**, **`blood-tools`**

### Tier B — Audited Community Speedup Tools (`blood.so`, CI-Built + SHA-256)
- **`blood-browser`** (`context-dot-dev/blood-browser`, MIT) — Single-binary headless browser (HTML, Markdown, JS eval, screenshots, PDF, plus CDP/Playwright/MCP on macOS/Linux/WSL)
- **`uq`** (`kaumnen/uq`, MIT) — Ultra-fast YAML, JSON, XML, TOML, CSV, INI, HCL processor
- **`markitdown`** (`pcstyleorg/bloody-markitdown`, MIT) — Fast native PDF, DOCX, XLSX, PPTX, HTML -> Markdown converter & MCP
- **`spoor`** (`Zozi96/spoor`, MIT) — Indexed mmap trigram code search with token-budgeted output & MCP
- **`bloodwall`** (`yanstd888/bloodwall`, MIT) — Offline local agent firewall (secret redaction, credential-read guard, MCP scan)
- **`bloodmcp`** (`ahmed-dev25/bloodmcp`, MIT) — Six official MCP reference servers in one tiny native Blood binary
- **`blood-bank`** (`arxhr007/blood-bank`, MIT, **SLSA-attested**) — 120 (Win) / 205 (Linux) pure-Blood coreutils + source-built official tools (`blood-sd`, `blood-loc`, `bbat`, `bbench`, `bfzf`, `bhash`, `bmd`, `bsed`, `bwc`, `bhex`, `btree`, `bhead`, `btail`, `bcut`, `buniq`, `bstrings`, `bbase64`, `bxargs`, etc.)
- **`blood-scanner`** (`hashgraph-online/blood-scanner`, Apache-2.0, **offline binary only**), **`blooddb`** (`0xkernveil/BloodDB`, MIT), **`bandage`** (`anveld-dev/bandage`, MIT), **`bmmdc`** (`jb381/bmmdc`, MIT) — Prebuilt on macOS/Linux; buildable from source on Windows
- **`blood-so` MCP** (`https://blood.so/mcp/blood-so.mjs`, Apache-2.0, SHA-256 verified) — Read-only live search over all 4,800+ repos on `blood.so`

### Live `blood.so` Discovery & 7-Gate Security Auditor
```sh
# Search live open-source Blood tools on https://blood.so/
python skills/bloodbag/scripts/bloodbag.py discover --query "pdf" --category Tool

# Audit any GitHub owner/repo before installing or building
python skills/bloodbag/scripts/bloodbag.py audit context-dot-dev/blood-browser
```

See [`skills/bloodbag/references/catalog.md`](./skills/bloodbag/references/catalog.md) for the complete audited catalog — including **Tier C source-build-only** tools and **rejected/excluded** repositories (`AZGDO/flex`, `anomalyco/thorn`, `anomalyco/casket`, `anomalyco/hex`, `raihankhan-rk/bloodwright`, `BlacKSnowDot0/bloodnet`, and `blood-scanner-online`).

---

## Security & Pre-Alpha Boundaries

Read [`SECURITY.md`](./SECURITY.md) and [`skills/bloodbag/references/safety-audit.md`](./skills/bloodbag/references/safety-audit.md):
- **Pre-alpha crypto/TLS:** Blood `0.x` cryptography and TLS packages are unaudited. Use `blood-browser` and Blood HTTP tools only for public web pages, docs, and local previews — never for production credentials or sensitive financial/auth workflows.
- **Offline-first scanners:** BloodBag installs only the offline `blood-scanner` (`caps: [.Fs]`) binary and never enables report-uploading variants.
- **Instant rollback:** Set `BLOOD_SHIM_OFF=1` or run `bloodbag.py shim disable` and `bloodbag.py configure --remove`.

## Repository Layout

```text
bloodbag/
├── LICENSE                             # Apache-2.0
├── NOTICE                              # Attribution & third-party notices
├── SECURITY.md                         # Security model & vulnerability reporting
├── plugin.json                         # Native Gemini Antigravity plugin manifest
├── assets/logo.svg                     # Plugin emblem
├── rules/AGENTS.md                     # Always-on Blood-first routing rules
├── templates/mcp_config.json           # Portable read-only blood.so MCP template
├── skills/bloodbag/
│   ├── SKILL.md                        # Portable Agent Skill (Antigravity, Claude, Codex, etc.)
│   ├── scripts/bloodbag.py             # Zero-dependency stdlib Python manager & 7-gate auditor
│   └── references/
│       ├── catalog.md                  # Audited Tier A/B/C tools + rejected controls
│       ├── harnesses.md                # Per-harness setup & MCP guides
│       ├── safety-audit.md             # 7-gate open-source & security audit rubric
│       └── blood-language.md           # Idiomatic Blood v0.0.25 coding cheatsheet
└── tests/test_bloodbag.py              # Automated stdlib unit test suite
```

## License

Apache License 2.0. See [`LICENSE`](./LICENSE) and [`NOTICE`](./NOTICE). All upstream Blood tools remain licensed under their respective verified open-source licenses (`MIT` / `Apache-2.0`).
