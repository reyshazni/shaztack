#!/bin/sh
# usage: folder.sh   prints the .shaztack folder of the main checkout, also from a linked worktree, and makes it
set -u
main=$(git worktree list --porcelain | sed -n '1s/^worktree //p')
[ -n "$main" ] || exit 2
mkdir -p "$main/.shaztack" && echo '*' > "$main/.shaztack/.gitignore" && echo "$main/.shaztack"
