#!/usr/bin/env bash
# Install all ICPC HUE creative skills into your AI coding agent.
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
SKILLS=(icpc-session-deck icpc-photo-frame icpc-certificate icpc-lesson-video icpc-event-reel icpc-setup)

install_to() {
  local target="$1"
  mkdir -p "$target"
  for s in "${SKILLS[@]}"; do
    rm -rf "$target/$s"
    cp -r "$ROOT/skills/$s" "$target/$s"
    echo "  ✓ Installed $s -> $target/$s"
  done
  if command -v npm >/dev/null; then
    npm --prefix "$target/icpc-session-deck/scripts" install --silent && echo "  ✓ Deck dependencies installed"
  fi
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
echo "Done. Each skill's Step 1 lists the system tools it needs (LibreOffice, FFmpeg, Node, Python packages)."
