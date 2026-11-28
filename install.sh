#!/usr/bin/env bash
# Install all 3 ICPC HUE creative skills into your AI coding agent.
#
# Usage:
#   ./install.sh                  # installs globally for Antigravity (~/.gemini/config/skills)
#   ./install.sh --antigravity    # ~/.gemini/config/skills
#   ./install.sh --claude         # ~/.claude/skills
#   ./install.sh --codex          # ~/.codex/skills
#   ./install.sh --workspace DIR  # <DIR>/.agents/skills
#   ./install.sh --all            # installs to Antigravity + Claude + Codex
set -euo pipefail

ROOT="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
SKILLS=(icpc-session-deck icpc-photo-frame icpc-lesson-video)

install_to() {
  local target="$1"
  mkdir -p "$target"
  for s in "${SKILLS[@]}"; do
    rm -rf "$target/$s"
    cp -r "$ROOT/skills/$s" "$target/$s"
    echo "  ✓ Installed $s -> $target/$s"
  done
}

case "${1:---antigravity}" in
  --antigravity)
    echo "Installing ICPC HUE Creative Skills for Antigravity..."
    install_to "$HOME/.gemini/config/skills"
    ;;
  --claude)
    echo "Installing ICPC HUE Creative Skills for Claude Code..."
    install_to "$HOME/.claude/skills"
    ;;
  --codex)
    echo "Installing ICPC HUE Creative Skills for Codex..."
    install_to "$HOME/.codex/skills"
    ;;
  --workspace)
    DIR="${2:?Usage: $0 --workspace /path/to/project}"
    echo "Installing ICPC HUE Creative Skills into workspace $DIR..."
    install_to "$DIR/.agents/skills"
    ;;
  --all)
    echo "Installing ICPC HUE Creative Skills for Antigravity, Claude Code & Codex..."
    install_to "$HOME/.gemini/config/skills"
    install_to "$HOME/.claude/skills"
    install_to "$HOME/.codex/skills"
    ;;
  *)
    echo "Usage: $0 [--antigravity | --claude | --codex | --workspace DIR | --all]"
    exit 1
    ;;
esac

echo ""
echo "Done! Next: install optional runtime dependencies:"
echo "  • PowerPoint decks : cd skills/icpc-session-deck/scripts && npm install"
echo "  • Photo frames     : pip install -r skills/icpc-photo-frame/scripts/requirements.txt"
echo "  • Lesson videos    : requires ffmpeg, ffprobe, Python Pillow, and Node 18+ (npx hyperframes)"
