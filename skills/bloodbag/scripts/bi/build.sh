#!/bin/bash
# Checks, tests and builds `bi` from the source in this folder, with no network. For Linux x64.
#   build.sh            proves that bi-linux-x64.gz comes from this source: a new build must be the same, bit for bit
#   build.sh --keep     after a change of the source: keeps the new program and writes its checksum in ../claude_workspace.py
#   build.sh --to FILE  writes a new program to FILE
# Other systems: `bloodbag.py install --tools bi` builds it from the same source.
set -eu
here=$(cd "$(dirname "$0")" && pwd); blood=$(sh "$here/../get_blood.sh"); tmp=$(mktemp -d); trap 'rm -rf "$tmp"' EXIT
cp "$here"/*.blood "$tmp"; cd "$tmp"; export BLOOD_TOOLCHAIN=local BLOOD_OFFLINE=1 BLOOD_CPU=generic   # generic: for every x86-64 processor
"$blood" check >&2 && "$blood" test 2>&1 | tail -1 >&2 && "$blood" build bi.main -o "$tmp/bi" >&2
sum() { sha256sum "$1" | cut -c1-64; }
fixed=$(sed -n 's/^BI_SHA256 = "\(.*\)"/\1/p' "$here/../claude_workspace.py")
case ${1:-} in
  --to) cat "$tmp/bi" > "$2";;
  --keep) gzip -9nc "$tmp/bi" > "$here/bi-linux-x64.gz"; sed -i "s/^BI_SHA256 = .*/BI_SHA256 = \"$(sum "$tmp/bi")\"/" "$here/../claude_workspace.py"; echo "kept: $(sum "$tmp/bi")";;
  *) gzip -dc "$here/bi-linux-x64.gz" > "$tmp/stored"
    [ "$(sum "$tmp/stored")" = "$fixed" ] || { echo "WRONG: bi-linux-x64.gz does not have the checksum in claude_workspace.py" >&2; exit 1; }
    ! cmp -s "$tmp/bi" "$tmp/stored" || { echo "the same file: $fixed"; exit 0; }
    # The linker writes the versions of the system packages in a comment, and that can move the table at the end. So
    # compare everything that the system loads and runs: the code and the data, at the same addresses.
    python3 -I - "$tmp/bi" "$tmp/stored" <<'P' || { echo "WRONG: this source does not give the program in bi-linux-x64.gz: $(sum "$tmp/bi")" >&2; exit 1; }
import struct, sys
def loaded(path):
    b = bytearray(open(path, "rb").read())
    at, n = struct.unpack_from("<Q", b, 32)[0], struct.unpack_from("<H", b, 56)[0]
    b[40:48] = bytes(8)  # the place of the table at the end
    parts = [struct.unpack_from("<IIQQQQQQ", b, at + 56 * i) for i in range(n)]
    return [(p, bytes(b[p[2] : p[2] + p[5]])) for p in parts if p[0] == 1]
a, b = loaded(sys.argv[1]), loaded(sys.argv[2])
sys.exit(not a or a != b)
P
    echo "the same program: only the comment of the linker is different. $fixed";;
esac
