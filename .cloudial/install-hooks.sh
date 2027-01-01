#!/bin/sh
# Synced from SupportCloudial/cloudial-skills (.cloudial/). Edit it there; changes here are overwritten.
#
# Points git at this repo's committed hooks (.husky when it has .husky/pre-commit, else .githooks).
# Safe to re-run: it only sets core.hooksPath, uses no network and runs no repo code.
# Claude Code runs it at session start (.claude/settings.json). By hand: sh .cloudial/install-hooks.sh

root=$(git rev-parse --show-toplevel 2>/dev/null) || {
    echo "install-hooks: not a git checkout." >&2
    exit 1
}
cd "$root" || exit 1

if [ -f .husky/pre-commit ]; then
    dir=.husky
elif [ -d .githooks ]; then
    dir=.githooks
else
    echo "install-hooks: no .husky/pre-commit or .githooks in $root." >&2
    exit 1
fi

current=$(git config --local core.hooksPath 2>/dev/null)
case "$current" in
"$dir" | "$dir/") exit 0 ;;
esac
# husky's own install sets .husky/_, a generated wrapper that runs the same hooks. Keep it only where
# it exists: a new worktree has no .husky/_, so git would find no hook there and run nothing.
if [ "$dir" = .husky ] && [ "${current%/}" = .husky/_ ] && [ -f .husky/_/pre-commit ]; then
    exit 0
fi
git config --local core.hooksPath "$dir" || exit 1
echo "Git hooks enabled (core.hooksPath=$dir${current:+, was $current})." >&2
