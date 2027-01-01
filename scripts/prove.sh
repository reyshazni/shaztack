#!/bin/sh
# usage: prove.sh <commit> '<check command>'   runs the check on this commit in a clean copy
# Only this result counts as proof. The report of a worker does not. A pass is kept in .shaztack/proof/<commit>.
set -u
[ $# -eq 2 ] && [ -n "$2" ] || { sed -n '2p' "$0" >&2; exit 2; }
commit=$(git rev-parse --verify --quiet "$1^{commit}") || { echo "no such commit: $1" >&2; exit 2; }
copy=$(mktemp -d) || exit 2
trap 'git worktree remove --force "$copy/tree" 2> /dev/null; rm -rf "$copy"' EXIT
trap 'exit 130' INT TERM HUP
git -c core.hooksPath=/dev/null worktree add -q --detach "$copy/tree" "$commit" || exit 2
notes=$(sh "$(dirname "$0")/notes/folder.sh") && mkdir -p "$notes/proof" || exit 2
proof=$notes/proof/$commit
# Taken back before the run, so that a check that passed once and fails now is no proof.
if [ -f "$proof" ]; then
  others=$(grep -vxF -e "$2" "$proof")
  if [ -n "$others" ]; then printf '%s\n' "$others" > "$proof"; else rm "$proof"; fi || exit 2
fi
if (cd "$copy/tree" && sh -c "$2"); then
  printf '%s\n' "$2" >> "$proof" || exit 2
  echo "PROVEN $commit: $2"
else
  code=$?
  echo "FAILED $commit: $2 (exit $code)"
  exit 1
fi
