#!/bin/sh
# usage: kb.sh <keel command...>   runs keel in the one knowledge base of this repo
# Exit 3: this repo has no knowledge base, or keel is missing. The work goes on without it.
set -u
command -v keel > /dev/null || { echo "keel is not installed: https://github.com/reyshazni/keel-kb" >&2; exit 3; }
kb=$(git config --get --type=path shaztack.kb)
[ -n "$kb" ] || { echo "No knowledge base for this repo. Set it: git config shaztack.kb <folder with keel.yaml>" >&2; exit 3; }
[ -f "$kb/keel.yaml" ] || { echo "shaztack.kb points to $kb, and there is no keel.yaml" >&2; exit 1; }
exec keel -C "$kb" "$@"
