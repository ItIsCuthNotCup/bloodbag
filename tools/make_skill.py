"""Builds bloodbag.skill, the one file that a Claude user can save as a skill.

    python3 tools/make_skill.py [FILE]      (without FILE: dist/bloodbag.skill)

Only files that git knows go in, so that a private file in a folder can never get into the package. The same files give
the same package, byte for byte.
"""
import subprocess
import sys
import zipfile
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
PLACES = {"skills/bloodbag/": "", "tests/": "tests/", "LICENSE": "LICENSE", "NOTICE": "NOTICE", "CHANGELOG.md": "CHANGELOG.md"}

out = Path(sys.argv[1]) if len(sys.argv) > 1 else ROOT / "dist" / "bloodbag.skill"
try:
    names = subprocess.run(["git", "-C", str(ROOT), "ls-files", "-z"], capture_output=True, check=True).stdout.decode().split("\0")
except (OSError, subprocess.CalledProcessError):  # a ZIP download of the repository has no git
    names = [p.relative_to(ROOT).as_posix() for p in ROOT.rglob("*") if p.is_file() and "__pycache__" not in p.parts]
files = {to + name[len(place):]: ROOT / name for name in names for place, to in PLACES.items() if name.startswith(place)}
if "SKILL.md" not in files:
    sys.exit("There is no skills/bloodbag/SKILL.md in " + str(ROOT))
out.parent.mkdir(parents=True, exist_ok=True)
with zipfile.ZipFile(out, "w", zipfile.ZIP_DEFLATED, compresslevel=9) as z:
    for name in sorted(files, key=lambda n: (n != "SKILL.md", n)):
        entry = zipfile.ZipInfo("bloodbag/" + name, (2026, 1, 1, 0, 0, 0))
        entry.compress_type, entry.create_system, entry.external_attr = zipfile.ZIP_DEFLATED, 3, 0o100644 << 16
        z.writestr(entry, files[name].read_bytes())
print(f"{out}: {len(files)} files, {out.stat().st_size:,} bytes")
