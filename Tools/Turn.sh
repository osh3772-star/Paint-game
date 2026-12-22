#!/bin/bash
# Queue for heavy work. Turn.sh unity|blender|game <command...>  unity: editor builds and tests, one at a time; game: built player, one; blender: two.
kind=$1; shift; case $kind in unity) n=1;; blender) n=2;; game) n=1;; *) echo "unity, blender or game"; exit 2;; esac
dir="/c/Users/eric5/AppData/Local/Temp/jd-turn"; mkdir -p "$dir"
while :; do
  for i in $(seq $n); do
    s="$dir/$kind$i"
    if mkdir "$s" 2>/dev/null; then trap 'rm -rf "$s"' EXIT; echo "$*" > "$s/what"; echo "TURN $kind$i $(date +%T)"; "$@"; r=$?; echo "TURN done $(date +%T) exit $r"; exit $r; fi
    [ -n "$(find "$s" -maxdepth 0 -mmin +50 2>/dev/null)" ] && rm -rf "$s"
  done
  sleep 3
done
