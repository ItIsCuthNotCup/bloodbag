#!/bin/bash
# Makes a small Blood program that builds, passes its tests and cannot use the network.
# Usage: new_program.sh <folder> <name> [numbers|table]
#   numbers  one number on each line in, one result out, a heavy step on every CPU
#   table    a rule of yours for each row of a CSV, on every CPU
# Then edit main.blood and its tests, and run:  bash <folder>/run.sh   (checks, tests, builds ./<name>)
set -eu
here=$(cd "$(dirname "$0")" && pwd); [ $# -ge 2 ] || { sed -n '2,6p' "$0" | cut -c3-; exit 2; }
dir=$1 name=$2; case ${3:-numbers} in numbers) from=template;; table) from=template_table;; *) echo "kind: numbers or table" >&2; exit 2;; esac
case $name in *[!a-z0-9_]*|[0-9]*) echo "name: small letters, digits and _ only" >&2; exit 2;; esac
[ ! -e "$dir/main.blood" ] || { echo "$dir already has a program" >&2; exit 2; }
blood=$(sh "$here/get_blood.sh"); mkdir -p "$dir"
for f in package.blood main.blood main_tests.blood; do sed "s/APPNAME/$name/g" "$here/$from/$f" > "$dir/$f"; done
[ $from = template ] || for f in csv.blood num.blood; do sed "s/^namespace bi\$/namespace $name/" "$here/bi/$f" > "$dir/$f"; done
cat > "$dir/run.sh" <<R
#!/bin/bash
# Checks, tests and builds. Offline, with the fixed compiler only.
set -eu
cd "\$(dirname "\$0")"; export BLOOD_TOOLCHAIN=local BLOOD_OFFLINE=1
"$blood" check && "$blood" test && "$blood" build $name.main -o ./$name
R
cd "$dir"; export BLOOD_TOOLCHAIN=local BLOOD_OFFLINE=1
"$blood" check > .why 2>&1 || {
  echo "'$name' does not work. If it is a word that Blood uses itself, such as match, choose another name. The compiler says:" >&2
  head -3 .why >&2; rm -f {package,main,main_tests,csv,num}.blood run.sh .why; exit 2; }
rm -f .why
echo "$dir is ready: bash $dir/run.sh"
