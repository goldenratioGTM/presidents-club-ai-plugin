#!/bin/bash
# Commit explicit paths to the vault and push them, rebasing and retrying if another run pushed first.
#
#   bash scripts/vault_commit.sh "ingest: message YYYY-MM-DD" path1 path2 ...
#
# Never uses `git add -A`: several routines write to this repo, so a run commits only what it changed.
set -euo pipefail

MSG="$1"; shift
if [ $# -eq 0 ]; then echo "no paths given" >&2; exit 2; fi

cd "$(git rev-parse --show-toplevel)"
BRANCH="$(git rev-parse --abbrev-ref HEAD)"
NAME="${GIT_AUTHOR_NAME:-GTM vault agent}"
EMAIL="${GIT_AUTHOR_EMAIL:-vault-agent@example.com}"   # installer: set to your own work address or a no-reply address

git -c user.name="$NAME" -c user.email="$EMAIL" add -A -- "$@"
if git diff --cached --quiet; then
  echo "no changes in the given paths; nothing committed"
  echo "HEAD=$(git rev-parse HEAD)"
  exit 0
fi
git -c user.name="$NAME" -c user.email="$EMAIL" commit -q -m "$MSG"

DEPTH_ARGS=()
if [ "$(git rev-parse --is-shallow-repository)" = "true" ]; then DEPTH_ARGS=(--depth=50); fi

ERR="$(mktemp)"
for attempt in 1 2 3 4 5; do
  if git -c push.negotiate=true push -q origin "HEAD:$BRANCH" 2>"$ERR"; then
    echo "committed and pushed $(git rev-parse HEAD) on $BRANCH"
    exit 0
  fi
  echo "push attempt $attempt rejected; rebasing on origin/$BRANCH" >&2
  sleep $((attempt * 3))
  git fetch -q ${DEPTH_ARGS[@]+"${DEPTH_ARGS[@]}"} origin "$BRANCH"
  git -c user.name="$NAME" -c user.email="$EMAIL" rebase -q "origin/$BRANCH" \
    || { echo "rebase conflict; resolve by hand" >&2; cat "$ERR" >&2; exit 1; }
done
echo "push failed after 5 attempts" >&2
cat "$ERR" >&2
exit 1
