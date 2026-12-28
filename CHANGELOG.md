# Changes

## 2.1.0 (December 28, 2026)

Versions 1.1.0 and 2.0.0 were skill files for a Claude workspace only. This version brings them into the repository, and makes the new parts work with every agent and system.

**For every agent**

- New: `bi`, a table tool of our own, in Blood (`skills/bloodbag/scripts/bi`). It has the commands `check`, `group`, `top`, `filter`, `join`, `stack`, `latest`, `compare`, `match` and `pull` for CSV files. `install` adds it: a ready program on Linux x64, a build from the source on other systems.
- New: `install --tools blood` installs the compiler 0.0.25 on Linux and Mac, with one fixed SHA-256 for each system.
- New: `bloodbag read` (text of many documents and web pages at the same time), `bloodbag sheet` (one tab of an Excel file as CSV) and `bloodbag new` (a small Blood program that builds and has tests).
- New: `bplot`, for charts from a CSV.
- `SKILL.md` says for each job if Blood, Python, SQL or a C library is the best choice. `references/catalog.md` has the measurements, also where Blood is slower.
- `install`: one fixed SHA-256 for each Linux x64 file. The first start of a download is in a locked box on Linux. A name that is not known stops it, and the exit code is 1 if a tool that you named is not installed.
- `audit` reads the source itself when the GitHub API is not there. `discover` and the installer give one short line for each error.
- `status` and `bench` no longer take the Python program `markitdown` for the Blood one. `bench` compares with the real usual tool where it is installed.

**For a Claude workspace (claude.ai, the Claude app, Cowork in the cloud)**

- New: the profile `claude`. It makes 32 tools ready in 5 s, and it is the default there.
- New: `scripts/box.sh`, the locked box: no network, no home folder, only the files that you name.
- New: `pdfblood` (tables from PDF files) and `bloodmotion` (HTML animation to video, on request), only in the box.
- New: `tools/make_skill.py` builds `bloodbag.skill`.

**Tests**

- The unit tests run on Python 3.9 and 3.12. New tests: the box, the answers of `bi` against simple Python code, and a proof that the program in `scripts/bi` comes from its source.

## 1.0.0

The first version: the installer, the shims, the configuration of agents, `discover`, `audit` and `bench`.
