#!/bin/bash
# Builds the upload zip and the second-brain starter zip into dist/, from this repo.
set -euo pipefail
ROOT="$(cd "$(dirname "$0")/.." && pwd)"
NAME=presidents-club-ai-plugin
DIST="$ROOT/dist"
VERSION="$(python3 -c "import json,sys;print(json.load(open(sys.argv[1]))['version'])" "$ROOT/.claude-plugin/plugin.json")"
(cd "$ROOT/skills/daily-todo-digest/scripts" && python3 -B -m unittest -q test_todo_ledger)
rm -rf "$DIST"; mkdir -p "$DIST"
STAGE="$(mktemp -d)"
# Leading slashes anchor these to the repo root. An unanchored "scripts" also dropped every
# skill's own scripts/ folder (second-brain-setup's vault_commit.sh, the to-do digest's ledger).
rsync -a --exclude /.git --exclude /dist --exclude /scripts --exclude /.gitignore --exclude .DS_Store \
  --exclude __pycache__ --exclude /.claude-plugin/marketplace.json "$ROOT/" "$STAGE/$NAME/"
(cd "$STAGE" && zip -qrX "$DIST/$NAME.zip" "$NAME")
# Every skill file must be in the upload zip.
python3 - "$ROOT" "$NAME" "$DIST/$NAME.zip" <<'PY'
import os, sys, zipfile
root, name, z = sys.argv[1:4]
want = {f"{name}/{os.path.relpath(os.path.join(d, f), root)}"
        for d, _, fs in os.walk(os.path.join(root, "skills")) for f in fs
        if f != ".DS_Store" and "__pycache__" not in d}
missing = sorted(want - set(zipfile.ZipFile(z).namelist()))
if missing:
    sys.exit("build: skill files missing from the zip:\n  " + "\n  ".join(missing))
print(f"build: all {len(want)} skill files are in {os.path.basename(z)}")
PY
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
