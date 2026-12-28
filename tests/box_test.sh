#!/bin/bash
# Tests of scripts/box.sh: each line is one behaviour of the locked box. Run it from any folder.
HERE=$(cd "$(dirname "$0")" && pwd); W=$(mktemp -d /tmp/boxtest.XXXX); B=$W.sh; bad=0; n=0
cat "$HERE/../scripts/box.sh" > "$B" 2>/dev/null || cat "$HERE/../skills/bloodbag/scripts/box.sh" > "$B"; cd "$W" || exit 1   # the .skill package, or the repository
ok() { n=$((n+1)); if [ "$2" = "$3" ]; then echo "  ok    $1"; else bad=$((bad+1)); echo "  WRONG $1: expected '$2', got '$3'"; fi; }
mkdir -p in out "other place"; echo hello > in/a.txt; echo secret > in/secret.txt; echo uni > "other place/Q4 Deck (final) & notes – v2 \$x 'q' é.txt"; echo 'pct' > 'in/a b%20c.txt'
ok "reads a named file" hello "$(bash $B cat in/a.txt)"
ok "reads a file with a difficult name" uni "$(bash $B cat "other place/Q4 Deck (final) & notes – v2 \$x 'q' é.txt")"
ok "reads file://" hello "$(bash $B sh -c 'cat in/a.txt' x "file://$W/in/a.txt")"
ok "decodes %20 in file://" uni2 "$(echo uni2 > "in/sp ace.txt"; bash $B sh -c 'cat "in/sp ace.txt"' x "file://$W/in/sp%20ace.txt"; rm "in/sp ace.txt")"
ok "does not see a file that nobody named" 1 "$(bash $B sh -c 'cat in/secret.txt >/dev/null 2>&1; echo $?' x in/a.txt)"
ok "shows the folder with -f" 0 "$(bash $B -f sh -c 'cat in/secret.txt >/dev/null 2>&1; echo $?' x in/a.txt)"
ok "cannot change the input" "ran refused" "$(bash $B bash -c 'printf ran; echo x >> in/a.txt || echo " refused"' x in/a.txt 2>/dev/null)"
ok "input is unchanged" hello "$(cat in/a.txt)"
bash $B -w -o sh -c 'echo made > "$2"' x -o out/r.txt; ok "writes to the output folder" made "$(cat out/r.txt 2>/dev/null)"
bash $B -w -o sh -c 'echo made > "$2"' x -o "new dir/é r.txt"; ok "makes the output folder" made "$(cat "new dir/é r.txt" 2>/dev/null)"
bash $B -w --output sh -c 'echo made > out/eq.txt' x --output=out/eq.txt; ok "understands --flag=value" made "$(cat out/eq.txt 2>/dev/null)"
bash $B -w -o sh -c 'echo new > in/new.txt; echo bad > in/a.txt' x -o in/new.txt in/a.txt 2>/dev/null; ok "input in the output folder stays read-only" "hello new" "$(cat in/a.txt) $(cat in/new.txt)"; rm -f in/new.txt
ok "no -w, no output folder" "ran refused" "$(bash $B bash -c 'printf ran; echo x > out/none.txt || echo " refused"' 2>/dev/null)"
ok "refuses output inside an input folder" 125 "$(bash $B -w -o ls in -o in/x.txt >/dev/null 2>&1; echo $?)"
ok "exit code passes through" 7 "$(bash $B sh -c 'exit 7'; echo $?)"
ok "stdin works" piped "$(echo piped | bash $B cat)"
ok "/dev/stdin works" piped "$(echo piped | bash $B cat /dev/stdin)"
ok "process substitution works" sub "$(bash $B cat <(echo sub))"
exec 9<"$W"; ok "hands down no open folder" 2 "$(bash $B sh -c 'ls /proc/self/fd/9/ >/dev/null 2>&1; echo $?')"; exec 9<&-
ok "refuses the hidden folders of the home folder" 125 "$(bash $B cat ~/.bloodbag/box.sh >/dev/null 2>&1; echo $?)"
ok "refuses /proc" 125 "$(bash $B cat /proc/self/environ >/dev/null 2>&1; echo $?)"
mkdir -p prog/lib; printf '#!/bin/sh\ncat "${0%%/*}/lib/x.txt"\n' > prog/run; chmod +x prog/run; echo mine > prog/lib/x.txt; cp "$(type -P bash)" prog/bash
ok "a program does not see its own folder" 1 "$(bash $B prog/run >/dev/null 2>&1; echo $?)"
ok "-p shows the program's own folder" mine "$(bash $B -p prog/run)"
ok "-p shows it read-only" "ran refused" "$(bash $B -p prog/bash -c 'printf ran; echo x > /box/lib/x.txt || echo " refused"' 2>/dev/null)"
ok "no such program" 125 "$(bash $B nosuchprogram 2>/dev/null; echo $?)"
ok "no environment" "0 of 7" "$(SECRET_TOKEN=x bash $B env > env.txt; echo "$(grep -ciE 'token|proxy|secret' env.txt) of $(wc -l < env.txt)")"
ok "no network: only its own empty loopback" "lo:" "$(bash $B sh -c "sed 1,2d /proc/net/dev" | awk '{print $1}')"
ok "no name lookup" 2 "$(bash $B getent hosts github.com >/dev/null; echo $?)"
ok "no connection to this machine" 1 "$(bash $B bash -c 'exec 3<>/dev/tcp/127.0.0.1/28471' 2>/dev/null; echo $?)"
ok "only its own programs are visible" yes "$(bash $B sh -c '[ $(ls /proc | grep -c "^[0-9]") -lt 6 ] && echo yes')"
ok "a folder as input" "a b%20c.txt a.txt secret.txt" "$(bash $B ls in | LC_ALL=C sort | tr '\n' ' ' | sed 's/ $//')"
ok "'.' shows this folder" 6 "$(bash $B ls . | wc -l)"
ok "symlink as input" hello "$(ln -s in/a.txt l.txt; bash $B cat l.txt)"
for k in 1 2 3 4 5 6 7 8; do bash $B cat in/a.txt & done > par.txt; wait; ok "eight at the same time" 8 "$(grep -c hello par.txt)"
( timeout -s KILL 1 bash $B sleep 77 ) 2>/dev/null; sleep 0.3; ok "nothing is left after a kill of the script" 0 "$(pgrep -fc 'sleep 77')"
ok "no box folders are left" 0 "$(find /tmp/.bloodbag-box -mindepth 1 | wc -l)"
pkill -f 'sleep 77'
# The sandbox's user namespace may not be able to traverse the runner's checkout.
# Stage the helper with the other test inputs, after the directory listing checks.
cp "$HERE/box_escape.py" "$W/box_escape.py" || exit 1
out=$(bash "$B" python3 -I "$W/box_escape.py" in/a.txt); ok "nine attempts to break out all fail" "9 blocked, 0 out" "$(grep -c blocked <<<"$out") blocked, $(grep -c 'GOT OUT' <<<"$out") out"
echo "$((n-bad)) of $n tests of the box passed"; cd /; rm -rf "$W" "$B"; [ "$bad" = 0 ]
