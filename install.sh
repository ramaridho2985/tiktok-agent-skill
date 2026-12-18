#!/usr/bin/env bash
# install.sh - macOS/Linux/WSL
set -e; here="$(cd "$(dirname "$0")" && pwd)"
mkdir -p ~/.claude/skills ~/.claude/tiktok
for d in "$here"/skills/*/; do n=$(basename "$d"); rm -rf ~/.claude/skills/"$n"; cp -r "$d" ~/.claude/skills/"$n"; echo "  skill terpasang: $n"; done
for t in voice.md niche.md; do [ -f ~/.claude/tiktok/$t ] || cp "$here/templates/$t" ~/.claude/tiktok/$t; done
echo "Selesai. Buka ulang Claude Code lalu coba /tt-script"
