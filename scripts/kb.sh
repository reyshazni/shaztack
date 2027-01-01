#!/bin/sh
# usage: kb.sh [<keel command...>]   runs keel in the knowledge base of this repo, or prints its folder
# Exit 3: no knowledge base, or keel is missing. The work goes on without it.
# It is the one in `git config shaztack.kb` ("none" turns it off), else the one that keel set up around this repo.
set -u
none() { echo "$1" >&2; exit 3; }

find_kb() {
  main=$(git worktree list --porcelain 2> /dev/null | sed -n '1s/^worktree //p')
  dir=${main:-$PWD}
  while [ "$dir" != / ]; do
    [ -f "$dir/keel.yaml" ] && kb=$dir && return
    # `keel workspace` writes this file in the folder that holds the KB and the repos. A KB nearby without it is not ours.
    if [ -f "$dir/.claude/settings.json" ] && grep -qs 'keel search' "$dir/.claude/settings.json"; then
      set -- "$dir"/*/keel.yaml
      [ $# -eq 1 ] || none "Several knowledge bases in $dir. Ask the user which one, then: git config shaztack.kb <folder>"
      [ -f "$1" ] && kb=${1%/*} && return
    fi
    dir=${dir%/*}
    dir=${dir:-/}
  done
  none "No knowledge base around this repo."
}

command -v keel > /dev/null || none "keel is not installed: https://github.com/reyshazni/keel-kb"
kb=$(git config --get --type=path shaztack.kb)
[ "$kb" != none ] || none "The knowledge base is turned off for this repo."
[ -n "$kb" ] || find_kb
[ -f "$kb/keel.yaml" ] || { echo "shaztack.kb points to $kb, and there is no keel.yaml" >&2; exit 1; }
[ $# -gt 0 ] || { echo "$kb"; exit; }
exec keel -C "$kb" "$@"
