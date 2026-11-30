#!/usr/bin/env bash
set -euo pipefail

ROOT="$(cd "$(dirname "$0")" && pwd)"
SRC="$ROOT/skills"

for DEST in "$ROOT/.claude/skills" "$ROOT/.agents/skills"; do
  rm -rf "$DEST"
  mkdir -p "$DEST"
  cp -R "$SRC"/. "$DEST"/
  echo "[OK] Skills sincronizadas em: $DEST"
done
