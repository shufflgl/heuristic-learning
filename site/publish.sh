#!/usr/bin/env bash
# Run after pushing the source commit to main. No checkout or force push.
set -euo pipefail
cd "$(dirname "$0")/.."

fail() { echo "$*" >&2; exit 1; }
repo='^(https://github\.com/|git@github\.com:|ssh://git@github\.com/)shufflgl/heuristic-learning(\.git)?$'
[[ $(git remote get-url origin) =~ $repo && $(git remote get-url --push --all origin) =~ $repo ]] ||
    fail "Expected the shufflgl/heuristic-learning GitHub origin."
status=$(git status --porcelain --untracked-files=normal)
[[ -z $status ]] || fail "Commit all source changes before publishing."
source_commit=$(git rev-parse --verify HEAD)
git fetch --no-tags origin refs/heads/main
[[ $source_commit == "$(git rev-parse FETCH_HEAD)" ]] || fail "HEAD must match origin/main."

tmp=$(mktemp -d)
trap 'rm -rf -- "$tmp"' EXIT
mkdir "$tmp/src"
git archive "$source_commit" | tar -x -C "$tmp/src"
(cd "$tmp/src" && python3 site/build.py "$tmp/public")
[[ -s "$tmp/public/index.html" ]] || fail "Missing built homepage."

# Keep generated files and the deployment index outside the source checkout.
git_dir=$(git rev-parse --absolute-git-dir)
export GIT_INDEX_FILE="$tmp/index"
git -C "$tmp/public" --git-dir="$git_dir" --work-tree=. add --force --all
tree=$(git write-tree)
unset GIT_INDEX_FILE

parent=()
pages=$(git ls-remote --heads origin refs/heads/gh-pages)
if [[ -n $pages ]]; then
    git fetch --no-tags origin refs/heads/gh-pages
    tip=$(git rev-parse FETCH_HEAD)
    if [[ $tree == "$(git rev-parse "$tip^{tree}")" ]]; then
        echo "gh-pages is already up to date."
        exit 0
    fi
    parent=(-p "$tip")
fi
commit=$(git commit-tree "$tree" "${parent[@]}" -m "Publish site from $source_commit")
git push origin "$commit:refs/heads/gh-pages"
