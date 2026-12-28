# BloodBag Audited Tool Catalog (`https://blood.so/` & `anomalyco/blood`)

Snapshot audited: **2026-12-28** (`blood` compiler `v0.0.25`, `4,832` indexed repositories on `blood.so`).
Every included tool has a verified OSI open-source license, inspected source tree, and explicit security/platform notes.

---

## Tier A — Official First-Party Core (`anomalyco/blood`, MIT)

Published with content-addressed SHA-256 checksums and revocation lists at `https://anoma.ly/release/<tool>/cli/stable.json`.
Prebuilt binaries exist for **Windows x64**, **macOS arm64**, **Linux x64** (`linux-x64` & `linux-x64-baseline`), and **Linux arm64**.

| Tool | Version | Replaces | Key Speed & Workflow Advantage |
| :--- | :--- | :--- | :--- |
| `blood` | `0.0.25` | Python / Node / shell scripts for new fast CLIs | Compiled native + WebAssembly language, incremental `blood check`, selective `blood test`, compile-time ownership & typed effect capabilities |
| `bgrep` | `0.1.9` | `rg`, `grep`, `Select-String` | `.gitignore`-aware recursive searcher with `rg`-compatible flags & `--json` output; measured **15.9x** faster than PowerShell `Select-String`, **5.6x** faster than Python `re`, **1.75x** faster than Rust `rg` 15.1.0 on 600 files |
| `bfd` | `0.1.5` | `fd`, `find`, `Get-ChildItem -Recurse` | `fd`-compatible file finder; measured **16.6x** faster than PowerShell `Get-ChildItem`, **4.9x** faster than Python `Path.rglob` |
| `bjq` | `0.1.2` | `jq`, `ConvertFrom-Json`, Python `json` | Streaming `jq` 1.8.2-compatible processor (226 builtins); measured **95.0x** faster than PowerShell `ConvertFrom-Json`, **8.0x** faster than Python `json.load` on 50k JSON objects |
| `bawk` | `0.1.3` | `awk`, `gawk` | POSIX `awk` with typed register bytecode and ERE matching |
| `bcsv` | `0.1.3` | Python `csv` / `pandas`, `csvkit` | RFC 4180 CSV/TSV counter, selector, filter, stats, JSON converter & `.idx` row-offset slicer; measured **27.0x** faster than Python `csv.DictReader` on 200k rows |
| `btoml` | `0.2.0` | Python `tomllib`, regex TOML edits | Comment-preserving TOML 1.1/1.0 query, edit, format, and TOML-to-JSON CLI |
| `bdiff` | `0.2.3` | GNU/BSD `diff`, `patch` | Unified, context, side-by-side diffs plus `--apply` patch application |
| `bdu` | `0.1.3` | `du`, `Measure-Object` | Zero-unsafe parallel disk usage analyzer with `--json`, `--tree`, `--by-ext`; measured **12.3x** faster than PowerShell, **3.6x** faster than Python `os.walk` |
| `bsort` | `0.1.1` | `sort`, `Sort-Object` | External-spill POSIX/GNU sort; measured **183.3x** faster than PowerShell `Sort-Object`, **5.2x** faster than Python `sorted()` on 200k lines |
| `blood-tools` | `0.2.1` | Manual shell aliases | Official `PATH` shim manager (`rg`, `fd`, `du`, `jq`, `awk`) with automatic fallback and `BLOOD_SHIM_OFF=1` instant bypass |

---

## Tier B — Audited Community Tools (`blood.so`, CI-Built + SHA-256 Verified)

All Tier B prebuilts passed BloodBag's 7-gate audit: OSI open-source license, real `.blood` codebase, automated GitHub Actions release builds (`github-actions[bot]`), published SHA-256 checksums, zero telemetry, and clean static source checks.

| Tool | Repo | License | Version | Prebuilt OS | Replaces & Security Notes |
| :--- | :--- | :--- | :--- | :--- | :--- |
| `blood-browser` | `context-dot-dev/blood-browser` | MIT | `v0.1.12` | Win / Mac / Linux | Headless browser without Chromium (`html`, `markdown`, `text`, `links`, `extract`, `eval`, `screenshot`, `pdf`; plus `serve --cdp` & `mcp` on Mac/Linux/WSL). Measured **40.9x** faster DOM dump & **15.2x** faster PNG screenshot than headless Google Chrome. **Security boundary:** uses pre-alpha Blood TLS — public/dev pages only, no sensitive credentials. |
| `uq` | `kaumnen/uq` | MIT | `v0.3.1` | Win / Mac / Linux | Universal YAML/JSON/XML/TOML/CSV/INI/HCL processor (`yq`/`xq` replacement). Zero network calls, zero telemetry; measured **4.5x** faster than Python on 5k YAML objects. |
| `markitdown` | `pcstyleorg/bloody-markitdown` | MIT | `v0.3.3` | Win / Mac / Linux | Fast native PDF, DOCX, XLSX, PPTX, HTML -> Markdown CLI & MCP server. Measured **8.0x** faster than Python HTML parsing. Prefer local files; URL mode uses pre-alpha TLS. |
| `spoor` | `Zozi96/spoor` | MIT | `v0.3.4` | Win / Mac / Linux | Indexed mmap trigram code search with token-budgeted output & MCP server. Local daemon only; zero external network calls. |
| `bloodwall` | `yanstd888/bloodwall` | MIT | `v0.3.1` | Win / Mac / Linux | Local agent security firewall (secret redaction, credential-read hook guard, MCP scan). Compiler-enforced offline (`caps: [.Stdio, .Env, .Fs, .Clock]`, no `.Net`). |
| `bloodmcp` | `ahmed-dev25/bloodmcp` | MIT | `v0.1.1` | Win / Mac / Linux | Six official MCP reference servers (filesystem, git, memory, time, sequential-thinking, everything) in one tiny native binary. No `.Net` capability. |
| `blood-bank` | `arxhr007/blood-bank` | MIT | `v0.11.1` | Win / Linux | **SLSA-attested** (`actions/attest-build-provenance`) bundle of 120 (Win) / 205 (Linux) pure-Blood coreutils plus official source-built Anomaly apps (`blood-sd`, `blood-loc`, `bbat`, `bbench`, `bfzf`, `bhash`, `bmd`, `bsed`, `bwc`, `bhex`, `bhd`, `btree`, `bhead`, `btail`, `bcut`, `buniq`, `bstrings`, `bbase64`, `bsha256sum`, `bxargs`). Measured: `bhash` **17.7x** faster than PowerShell `Get-FileHash`, `blood-loc` **5.3x** faster than Python. |
| `blood-scanner` | `hashgraph-online/blood-scanner` | Apache-2.0 | `v0.13.0` | Mac / Linux (Win: build from source) | Static security scanner & trust scorer for Blood repos (unpinned deps, leaked keys, native FFI, SARIF). **Install OFFLINE `blood-scanner` binary only** (`caps: [.Fs]` — zero network); do NOT install `blood-scanner-online` or `blood-scanner-list`, which send scan reports to `hol.org`. |
| `blooddb` | `0xkernveil/BloodDB` | MIT | `v0.8.0` | Mac / Linux (Win: build from source) | Single-file Git-like versioned DB with branches, 3-way merge & SIMD vector search for agent memory. Compiler-enforced offline (no `.Net`). |
| `bandage` | `anveld-dev/bandage` | MIT | `v0.2.1` | Mac / Linux (Win: build from source) | Dead-code, unused-dependency, import-cycle & complexity analyzer for Blood workspaces. Offline (no `.Net`). |
| `bmmdc` | `jb381/bmmdc` | MIT | `v0.4.1` | Mac / Linux (Win: build from source) | Browser-free Mermaid diagram CLI in pure Blood (replaces Chromium-based `mmdc`). Zero network. |
| `blood-so` MCP | `https://blood.so/mcp/blood-so.mjs` | Apache-2.0 | `v1.1.0` | Win / Mac / Linux (Node >= 22.23) | Official read-only stdio MCP server for live discovery across `blood.so/api/v1/*.json`. Audited source: `redirect: 'error'`, zero filesystem writes, built-in prompt-injection warning, SHA-256 verified. |

---

## Tier C — Open-Source Source-Build-Only Candidates

Good open-source repositories where releases were manually uploaded without CI provenance or lack Windows/checksum assets. **Do not blindly download prebuilt binaries** — clone, inspect source, delete any `.blood/` cache, and compile locally with `blood build`:

| Repo | License | Purpose | Why Source-Build Only |
| :--- | :--- | :--- | :--- |
| `butttons/dora` | MIT | Agent codebase navigation CLI (`walk`, `git`, `graph`, `yaml`, `jsonrpc`) | Release binaries uploaded manually without `SHA256SUMS` |
| `ilyasakin/bloodpdf` | MIT | Pure-Blood (`caps: []`, 0 unsafe) HTML5+CSS3 -> PDF 1.7 engine | Release assets uploaded manually by author (no automated CI release) |
| `supamakers/convert.sh` | MIT | Universal local file converter CLI with JSON agent preview | Release zips uploaded manually by maintainer |
| `AndreaGriffiths11/blood-mcp` | MIT | Pure-Blood Blood compiler diagnostics MCP server | CI release lacks `SHA256SUMS` file |
| `haalp/paint2blood` | MIT | Differential function porter (Python/Go/TS/Rust -> Blood) with parity checks | No binary release assets (build with `blood build`) |
| `nateships/hemodiff` | GPL-3.0 | Multi-format diff (text, Git, images, PDF, CSV, JSON, YAML, TOML, SQLite, zip, tar, hex) | CI release lacks `SHA256SUMS`; copyleft GPL-3.0 |
| `tryalan-ai/bpip` | MIT | Drop-in `pip` in Blood | Uses native C HTTP bindings (`native/bpip_curl.c`); audit C sources before building |
| `Thimorrow/bloodwright` | Apache-2.0 | Native Playwright driver in Blood (95 `.blood` files + tests) | Release tarball uploaded manually without `SHA256SUMS` |
| `kllymx/firecrawl-blood` | AGPL-3.0 | Local Firecrawl-style scrape/crawl/map CLI | Manual release upload + uses pre-alpha Blood `http`/`tls`; copyleft AGPL-3.0 |

---

## Rejected / Excluded Entries (Documented Controls)

| Repo | Reason Rejected / Excluded |
| :--- | :--- |
| `AZGDO/flex` | **REJECTED — No OSI open-source license** (`license: NONE` -> all rights reserved by default). |
| `anomalyco/thorn` | **REJECTED — No OSI open-source license** (`license: NONE`). |
| `anomalyco/casket` | **REJECTED — No OSI open-source license** (`license: NONE`). |
| `anomalyco/baku` | **REJECTED — Unclear license** (`NOASSERTION`). |
| `anomalyco/crypt` | **REJECTED — No OSI open-source license** (`license: NONE`). |
| `raihankhan-rk/bloodwright` | **REJECTED — Stub / incomplete** (only 2 `.blood` files, 0 tests, 0 release assets despite high star count). |
| `BlacKSnowDot0/bloodnet` | **REJECTED — Offensive / malware-adjacent** ("a botnet, written in blood"). |
| `anomalyco/hex` | **EXCLUDED (Not a Blood CLI speedup tool):** MIT-licensed and legitimate, but written in **Rust/Swift/Kotlin** (not Blood) as a human local voice-dictation desktop app rather than an agent CLI replacement. For terminal hex dumps in Blood, use `bhex` / `bhd` from `blood-bank`. |
| `hashgraph-online/blood-scanner` (`online` & `list` binaries) | **EXCLUDED — Network telemetry/uploads:** Upload scan reports to `hol.org`. Always use only the offline `blood-scanner` (`caps: [.Fs]`) binary. |
