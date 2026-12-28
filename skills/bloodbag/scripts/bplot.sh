#!/bin/bash
# BloodBag: bplot in the locked box. `light` (the usual theme) and `dark` are BloodBag's own colors: no blue, and dark
# is a dark grey. A theme that a spec or --theme names wins.
bag=$HOME/.bloodbag; args=("$@") theme='' file='' out=''
if [ "${1:-}" = draw ]; then
  for ((i = 1; i < $#; i++)); do
    case ${args[i]} in
      --theme) theme=${args[i + 1]:-}; case $theme in light | dark) args[i + 1]=$bag/share/$theme.json;; esac;;
      --theme=*) theme=${args[i]#*=}; case $theme in light | dark) args[i]=--theme=$bag/share/$theme.json;; esac;;
      *.json) [ -n "$file" ] || file=${args[i]};;
      -o | --output | -o* | --output=*) out=yes;;
      --spec | --help | -h) theme=no out=no;;
    esac
  done
  [ -n "$theme" ] || { [ -f "$file" ] && grep -q '"theme"' "$file"; } || args+=(--theme "$bag/share/light.json")
  [ -n "$out" ] || args+=(-o plot.png)
fi
exec bash "$bag/box.sh" -f -w -o -w --output -w --save-spec -- "$bag/lib/bplot" ${args[@]+"${args[@]}"}
