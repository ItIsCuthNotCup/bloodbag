#!/bin/sh
# Prints the path of the Blood compiler. Installs it into ~/.blood first if it is not there (about 10 s, 140 MB).
# Safety: one fixed version from the official anomalyco/blood releases, and the file must match the checksum below.
# No script from the web runs here. BLOOD_ARCHIVE=<file> uses a copy that you already have; the same checksum applies.
set -eu
V=0.0.25
stop() { echo "get_blood: $1" >&2; exit 1; }
sum() { if command -v sha256sum >/dev/null; then sha256sum "$1"; else shasum -a 256 "$1"; fi | cut -c1-64; }
case $(uname -sm) in
  "Linux x86_64") for=linux-x86_64 ARCHIVE=0c5e90877eda2a174500dbe02f37b35b0c5e771a7e60919b3eb42cb517fd7e84;;
  "Linux aarch64") for=linux-arm64 ARCHIVE=68a0dd09f4386ee8a39c4120857e015fc94afa1830ca98341bb7a0fb294b2249;;
  "Darwin arm64") for=macos-arm64 ARCHIVE=d480f13c805a11a829297fd5dcc9cb0cef71fbcbbacae87725dd3edaabdbe566;;
  *) stop "there is no official compiler for $(uname -sm)";;
esac
dir="$HOME/.blood/toolchains/v$V"
if [ ! -x "$dir/blood" ]; then
  [ $for != linux-x86_64 ] || grep -qw avx2 /proc/cpuinfo || stop "this processor has no AVX2"
  mkdir -p "${dir%/*}"; tmp=$(mktemp -d "${dir%/*}/.new.XXXXXX"); trap 'rm -rf "$tmp"' EXIT
  file=${BLOOD_ARCHIVE:-$tmp/blood.tar.gz}
  [ -n "${BLOOD_ARCHIVE:-}" ] || curl -fsSL --proto '=https' --retry 2 --max-time 300 -o "$file" \
    "https://github.com/anomalyco/blood/releases/download/v$V/blood-$V-$for.tar.gz" || stop "the download failed"
  [ "$(sum "$file")" = $ARCHIVE ] || stop "the file does not match its checksum: do not use it"
  mkdir "$tmp/v$V" && tar -xzf "$file" -C "$tmp/v$V" && [ -x "$tmp/v$V/blood" ] || stop "the archive is not complete"
  echo $ARCHIVE > "$tmp/v$V/.archive-sha256"   # the official installer writes the same file
  mv "$tmp/v$V" "$dir" 2>/dev/null || [ -x "$dir/blood" ] || stop "cannot write $dir"
  [ -e "$HOME/.blood/default" ] || ln -s "toolchains/v$V" "$HOME/.blood/default"   # never change the version that somebody uses
fi
[ "$(cat "$dir/.archive-sha256" 2>/dev/null)" = $ARCHIVE ] || stop "$dir does not match its checksum: do not use it"
echo "$dir/blood"
