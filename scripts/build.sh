#!/bin/bash
# Builds the upload zip and the second-brain starter zip into dist/, from this repo.
set -euo pipefail
ROOT="$(cd "$(dirname "$0")/.." && pwd)"
NAME=presidents-club-ai-plugin
DIST="$ROOT/dist"
VERSION="$(python3 -c "import json,sys;print(json.load(open(sys.argv[1]))['version'])" "$ROOT/.claude-plugin/plugin.json")"
rm -rf "$DIST"; mkdir -p "$DIST"
STAGE="$(mktemp -d)"
rsync -a --exclude .git --exclude dist --exclude scripts --exclude .gitignore --exclude .DS_Store \
  --exclude .claude-plugin/marketplace.json "$ROOT/" "$STAGE/$NAME/"
(cd "$STAGE" && zip -qrX "$DIST/$NAME.zip" "$NAME")
S="$STAGE/second-brain-starter"; mkdir -p "$S/claude"
cp -R "$ROOT/skills" "$S/claude/skills"
find "$S" -name .DS_Store -delete
printf '%s\n' "$VERSION" > "$S/claude/skills/VERSION"
cat > "$S/START HERE.md" <<MD
# Second brain starter ($NAME $VERSION)

Drag everything in this folder into your new private GitHub repo: on the repo's page, open
Add file, choose Upload files, drop it in, commit directly to main and select the green commit button.

Then open claude.ai/code, pick the repo and send:

Read claude/skills/second-brain-setup/SKILL.md and set up my second brain.
MD
(cd "$STAGE" && zip -qrX "$DIST/$NAME-second-brain-starter.zip" second-brain-starter)
rm -rf "$STAGE"
echo "$NAME $VERSION"
ls -la "$DIST"
