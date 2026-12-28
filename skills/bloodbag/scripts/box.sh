#!/bin/bash
# Runs one program in a locked box: no network, no environment variables, no home folder, no view of other programs.
# Usage: box.sh [-w FLAG]... [-f] [-p] [--] <program> [arguments ...]
#   The program can read the system libraries and fonts, and the files and folders that its arguments name. Nothing else.
#   -w FLAG  the argument after FLAG is an output file or folder: the program can write in that folder.
#   -f       show the whole folder of each named file, read-only (a web page needs the styles and pictures next to it).
#   -p       show the program's own folder, read-only (a program that comes with libraries and fonts).
# Exit 125: the box could not be made, and the program did not run.
set -eu
stop() { echo "box: $1. The program did not run." >&2; exit 125; }
flags=' ' folder='' own=''
while [ $# -gt 0 ]; do case $1 in -w) flags="$flags$2 "; shift 2;; -f) folder=1; shift;; -p) own=1; shift;; --) shift; break;; *) break;; esac; done
[ $# -gt 0 ] || { sed -n '2,8p' "$0" | cut -c3-; exit 2; }
prog=$(type -P -- "$1") || stop "there is no program '$1'"
prog=$(realpath -- "$prog"); shift

private() { case $1 in "$HOME"/.bloodbag/share|"$HOME"/.bloodbag/share/*) return 1;; /|"$HOME"|"$HOME"/.*|/root|/root/.*|/proc|/proc/*|/sys|/sys/*) return 0;; *) return 1;; esac; }
ins=() outs=()
see() { # an argument that names something on disk
  local p q
  if [ "$1" = . ]; then private "$(pwd -P)" || ins+=("$(pwd -P)"); return; fi   # "." can also be a query, so no error here
  p=$(realpath -s -- "$1"); case $p in /dev/*) return;; esac
  private "$p" && stop "'$p' is private. Copy the file to a work folder first"
  if [ -n "$folder" ] && [ -f "$p" ]; then p=${p%/*}; private "${p:-/}" && stop "the folder of '$1' is private. Copy the file to a work folder first"; fi
  for q in ${ins[@]+"${ins[@]}"}; do [ "$q" != "$p" ] || return 0; done
  ins+=("$p")
}
write() { # the value of an output flag
  local d=$1; [ -d "$d" ] || d=$(dirname -- "$1"); mkdir -p -- "$d"; d=$(realpath -s -- "$d")
  private "$d" && stop "the output folder '$d' is private. Use a work folder"
  outs+=("$d")
}
args=("$@") i=0
while [ $i -lt $# ]; do
  a=${args[$i]} v=
  case $flags in *" $a "*) i=$((i + 1)); v=${args[$i]:-};; *) case $a in -*=*) case $flags in *" ${a%%=*} "*) v=${a#*=};; esac;; esac;; esac
  i=$((i + 1))
  if [ -n "$v" ]; then [ "$v" = - ] || write "$v"; continue; fi
  u=${a#file://}; [ "$u" = "$a" ] || u=$(printf '%b' "${u//%/\\x}")
  for p in "$a" "$u" "${a#*=}"; do case $p in ''|..) ;; *) if [ -e "$p" ]; then see "$p"; break; fi;; esac; done
done
for d in ${outs[@]+"${outs[@]}"}; do for p in ${ins[@]+"${ins[@]}"}; do
  [ -d "$p" ] || continue
  case $d/ in "$p"/*) [ -z "$folder" ] || continue; stop "the output folder '$d' is inside the input folder '$p'. Write to another folder";; esac
done; done

# An empty folder to build the box on. Every run has its own private view of it, so runs do not disturb each other.
box=/tmp/.bloodbag-box; mkdir -p "$box"; [ ! -L "$box" ] && [ -z "$(ls -A "$box")" ] || stop "'$box' is not an empty folder"
for n in /proc/$$/fd/*; do n=${n##*/}; [ "$n" -le 2 ] || [ -p "/proc/$$/fd/$n" ] || eval "exec $n>&-"; done   # hand down no open folder
exec env -i B="$box" PROG="$prog" OWN="$own" HERE="$(pwd -P)" NO=${#outs[@]} NI=${#ins[@]} unshare -rnmpi --fork --kill-child /bin/bash -c '
  set -eE; PATH=/usr/sbin:/usr/bin:/sbin:/bin
  trap "echo \"box: setup failed at line \$LINENO. The program did not run.\" >&2; exit 125" ERR
  lock() { mount -o remount,bind,ro,nosuid,nodev "$1"; }
  show() { # path, ro or rw
    if [ -d "$1" ]; then mkdir -p "$B$1"; else mkdir -p "$B${1%/*}"; [ -e "$B$1" ] || : > "$B$1"; fi
    mount --bind "$1" "$B$1"; [ "$2" = rw ] || lock "$B$1"
  }
  mount --make-rprivate /; mount -t tmpfs -o mode=755 tmpfs "$B"
  show /usr ro
  for d in bin sbin lib lib32 lib64; do if [ -L /$d ]; then ln -s "$(readlink /$d)" "$B/$d"; elif [ -d /$d ]; then show /$d ro; fi; done
  for f in /etc/fonts /etc/ld.so.cache /etc/alternatives /etc/localtime; do [ ! -e $f ] || show "$(realpath $f)" ro; [ -e "$B$f" ] || [ ! -e $f ] || ln -s "$(realpath $f)" "$B$f"; done
  mkdir -p "$B/proc" "$B/dev" "$B/tmp"; mount -t proc proc "$B/proc"
  for n in null zero random urandom; do : > "$B/dev/$n"; mount --bind /dev/$n "$B/dev/$n"; done
  ln -s /proc/self/fd "$B/dev/fd"; for n in 0:stdin 1:stdout 2:stderr; do ln -s /proc/self/fd/${n%:*} "$B/dev/${n#*:}"; done
  # Input folders of a web page first, then the output folder, then the input files: a file that is only read stays read-only.
  outs=("${@:1:$NO}"); shift "$NO"; ins=("${@:1:$NI}"); shift "$NI"
  for p in ${ins[@]+"${ins[@]}"}; do [ ! -d "$p" ] || show "$p" ro; done
  for p in ${outs[@]+"${outs[@]}"}; do show "$p" rw; done
  for p in ${ins[@]+"${ins[@]}"}; do [ -d "$p" ] || show "$p" ro; done
  run=$PROG; case $PROG in /usr/*) ;; *) run=/box/${PROG##*/}; mkdir -p "$B/box"
    if [ -n "$OWN" ]; then mount --bind "${PROG%/*}" "$B/box"; lock "$B/box"; else : > "$B$run"; mount --bind "$PROG" "$B$run"; lock "$B$run"; fi;; esac
  mkdir -p "$B/scratch" "$B$HERE" "$B/.old"; mount -t tmpfs tmpfs "$B/scratch"
  mount -o remount,bind,ro "$B"
  # Last check: only the output folders and the scratch folder may be writable.
  while read -r _ _ _ _ m how _; do
    case $m in "$B"|"$B"/*) ;; *) continue;; esac
    case $how in rw|rw,*) ;; *) continue;; esac
    p=$(printf "%b" "${m#"$B"}"); case $p in /scratch|/proc|/dev/*) continue;; esac
    ok=; for o in ${outs[@]+"${outs[@]}"}; do [ "$p" != "$o" ] || ok=1; done
    [ -n "$ok" ] || { echo "box: ${p:-/} is still writable. The program did not run." >&2; exit 125; }
  done < /proc/self/mountinfo
  # Take the real disk away, then drop every right to change the box. After this, not even a hostile program can undo it.
  cd "$B"; pivot_root . .old; cd /; umount -l /.old; [ -z "$(ls -A /.old)" ]
  trap - ERR
  exec setpriv --no-new-privs --bounding-set=-all --inh-caps=-all --ambient-caps=-all \
    env -i PATH=/usr/bin:/bin HOME=/scratch TMPDIR=/scratch LANG=C.UTF-8 BLOOD_BROWSER_NO_UPDATE_NOTIFIER=1 \
    /bin/sh -c '"'"'cd "$1"; shift; exec "$@"'"'"' sh "$HERE" "$run" "$@"
' box ${outs[@]+"${outs[@]}"} ${ins[@]+"${ins[@]}"} "$@"
