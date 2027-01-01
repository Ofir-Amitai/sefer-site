#!/usr/bin/env bash
# Commit working-tree changes onto a NEW branch cut from origin/main (or origin/$ONTO), without checking
# anything out: the checked-out branch, the index and the working tree stay as they are.
#
#   commit-on-branch.sh <new-branch> <message-file> <path>...
#   ONTO=<pr-branch> commit-on-branch.sh ...   # then: git push origin <new-branch>:<pr-branch>
#
# Each <path> is a file whose working-tree content goes into the commit (a deleted file is
# removed from it). The commit's parent is that remote branch (fetched first), so the branch is a
# clean base for a pull request. Afterwards the script says which paths differ from the
# checked-out branch's own version; restore them with `git checkout -- <path>` once the
# commit is on its branch, so the change lives only there.
#
# Run it in bash (zsh does not split "$@" the same way inside other scripts).
set -euo pipefail

[[ $# -ge 3 ]] || { echo "usage: $0 <new-branch> <message-file> <path>..." >&2; exit 2; }
branch="$1"; msg="$2"; shift 2
[[ -f "$msg" ]] || { echo "commit-on-branch: no message file $msg" >&2; exit 2; }
git show-ref --verify --quiet "refs/heads/$branch" && { echo "commit-on-branch: branch $branch already exists" >&2; exit 1; }

cd "$(git rev-parse --show-toplevel)"
git fetch -q origin
onto="origin/${ONTO:-main}"
base="$(git rev-parse --verify "$onto^{commit}")"

export GIT_INDEX_FILE="$(mktemp -t commit-on-branch)"
trap 'rm -f "$GIT_INDEX_FILE"' EXIT
git read-tree "$base"
mb="$(git merge-base HEAD "$base")"

for path in "$@"; do
  # The file's whole working-tree content goes in. If $onto changed it since the checked-out
  # branch began, that content lacks that change and would undo it: stop (FORCE=1 overrides);
  # build that commit from a patch instead (`git diff HEAD -- <path>`, then `git apply --cached -3`).
  if [[ -z "${FORCE:-}" ]] && git cat-file -e "$base:$path" 2>/dev/null \
     && [[ "$(git rev-parse "$mb:$path" 2>/dev/null || true)" != "$(git rev-parse "$base:$path")" ]]; then
    echo "commit-on-branch: $onto changed $path since this branch began; use a patch (see script header)" >&2
    exit 1
  fi
  if [[ -e "$path" ]]; then
    mode="$(git ls-tree "$base" -- "$path" | cut -d' ' -f1)"
    [[ -n "$mode" ]] || { [[ -x "$path" ]] && mode=100755 || mode=100644; }
    git update-index --add --cacheinfo "$mode,$(git hash-object -w -- "$path"),$path"
  else
    git update-index --force-remove -- "$path"
  fi
done

git diff --cached --quiet "$base" && { echo "commit-on-branch: no change against $onto" >&2; exit 1; }
git diff --cached --stat "$base"
commit="$(git commit-tree "$(git write-tree)" -p "$base" -F "$msg")"
git update-ref "refs/heads/$branch" "$commit" ""
echo "commit-on-branch: $branch = $(git log -1 --format='%h %s' "$commit")"
echo "commit-on-branch: restore with: git checkout -- $*"
