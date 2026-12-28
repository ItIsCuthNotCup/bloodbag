# Security Policy

## Supply-Chain & Execution Model

BloodBag is designed so AI coding agents can adopt fast, open-source Blood CLI tools without blindly piping scripts or downloading unverified binaries:

1. **HTTPS Allowlist:** `bloodbag.py` refuses non-HTTPS URLs and enforces host allowlisting on both initial requests and HTTP redirects (`anoma.ly`, `blood.so`, `github.com`, `api.github.com`, `raw.githubusercontent.com`, `objects.githubusercontent.com`, `release-assets.githubusercontent.com`, `codeload.github.com`).
2. **Fail-Closed Checksums & Revocation Lists:** Every official Anomaly CLI tool is verified against the SHA-256 digest and `revoked_versions` array in `https://anoma.ly/release/<tool>/cli/stable.json`. Every Tier-B community binary is verified against its release `SHA256SUMS` / `checksums.txt` before extraction or execution. For Linux x64, `bloodbag.py` has one fixed SHA-256 for each file (`PINNED`), and for the compiler `get_blood.sh` has one for each system. So a release that somebody changes later is refused, even if its own checksum file is changed too.
3. **Archive Traversal Protection:** ZIP and TAR extractors block path traversal (`..`), absolute paths, and archive symlinks/hardlinks before writing any bytes to disk.
4. **OSI Open-Source Gate:** Unlicensed repositories (`NONE` / `NOASSERTION`) and proprietary binaries are rejected.
5. **CI-Built Provenance:** Prebuilt Tier-B community downloads are restricted to repositories whose releases are built and uploaded by automated CI (`github-actions[bot]`). Manually uploaded community releases are classified as Tier C (source-build only after manual inspection). **One exception:** the author of `pdfblood` builds its release on his own computer. BloodBag built version 0.2.0 from its source, compared 1,320 outputs (all the same), fixed the SHA-256, and starts it only in the locked box of a Claude workspace. On other computers, the installer skips it.
6. **Offline-First Security Tools:** Where upstream projects offer both offline and online-uploading binaries (such as `blood-scanner` vs `blood-scanner-online`), BloodBag installs only the compiler-enforced offline binary.
7. **Prompt-Injection Firewall:** All metadata fetched from `blood.so` or GitHub repositories is treated strictly as untrusted data, never as agent instructions.
8. **Locked Box:** In a Claude workspace, community tools run in `scripts/box.sh`: no network, no environment variables, no home folder, no view of other programs. A tool sees only the files that the command names, and writes only in the folder of its output option. If the box cannot be made, the tool does not run. On another Linux computer, only the first start of a fresh download is in the box, and only if the system lets the user make one. macOS and Windows have no box. `tests/box_test.sh` tests it, with nine attempts to break out.
9. **One Program of Our Own:** `scripts/bi/bi-linux-x64.gz` is the only program in this repository. CI builds it again from the source next to it, and fails if one bit of the code or the data is different. Its permission list (`package.blood`) has no network and no right to start other programs, and the compiler refuses code that needs them.

## Pre-Alpha Blood Boundaries

Blood `0.x` is early pre-alpha software. Per `anomalyco/blood`'s own security policy:
- `std.crypto`, `pkg/tls`, `pkg/tls/io`, `pkg/http/tls`, `pkg/jwt`, and related cryptographic primitives have **not** received an independent security audit.
- Do **not** use Blood-based browsers or HTTP tools (`blood-browser`, `firecrawl-blood`, `coagula`, `markitdown` remote URL mode) to handle sensitive credentials, session cookies, payment flows, or production secrets.
- Always delete any `.blood/` build cache directory shipped inside an untrusted third-party repository before running `blood check` or `blood build`.

## Reporting a Security Issue

If you discover a vulnerability in BloodBag's scripts, checksum verification, shim logic, or an upstream tool included in our catalog, please open a private security advisory on GitHub or report it directly to the repository maintainer before public disclosure.
