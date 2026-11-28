#!/usr/bin/env bash
# One-time setup for every ICPC HUE creative skill on Linux, WSL or macOS.
# Safe to rerun: each part checks first and skips what is already done.
# Ends with a SUMMARY block: OK lines, and NEEDS YOU lines for the user.
# usage: bash setup.sh            (no arguments)
set -uo pipefail

SKILLS_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")/../.." && pwd)"   # .../skills
APPS="$HOME/Applications"
AUD_VER="3.7.9"                       # AudacityMCP needs Audacity 3.x; Audacity 4 has no mod-script-pipe
AUD_DIR="$APPS/audacity-$AUD_VER"
MCP_DIR="$APPS/audacity-mcp"
MCP_REPO="https://github.com/xDarkzx/Audacity-MCP.git"
MCP_COMMIT="2835f96"                  # tested version
VENV="$HOME/.icpc-venv"
export PATH="$HOME/.local/bin:$HOME/.cargo/bin:$PATH"

OKS=(); NEEDS=()
ok()   { echo "  OK   $*"; OKS+=("$*"); }
need() { echo "  NEED $*"; NEEDS+=("$*"); }
step() { echo; echo "== $* =="; }

case "$(uname -s)" in
  Linux)  OS=linux ;;
  Darwin) OS=mac ;;
  *) echo "Unsupported system $(uname -s). On Windows, run this inside WSL (Ubuntu)."; exit 1 ;;
esac
echo "System: $OS   Skills folder: $SKILLS_DIR"

# ---------------------------------------------------------------- 1. system tools
step "1/7 System tools"
missing=()
command -v git >/dev/null      || missing+=(git)
command -v curl >/dev/null     || missing+=(curl)
command -v ffmpeg >/dev/null   || missing+=(ffmpeg)
command -v pdftoppm >/dev/null || missing+=(poppler)
{ command -v libreoffice || command -v soffice || [ -d "/Applications/LibreOffice.app" ]; } >/dev/null 2>&1 || missing+=(libreoffice)
python3 -c "import sys; sys.exit(sys.version_info < (3, 10))" 2>/dev/null || missing+=(python3)
python3 -c "import venv, ensurepip" 2>/dev/null || missing+=(python3-venv)

if [ ${#missing[@]} -eq 0 ]; then
  ok "git, curl, ffmpeg, poppler, LibreOffice, Python 3.10+"
elif [ "$OS" = mac ]; then
  if command -v brew >/dev/null; then
    pk=(); for m in "${missing[@]}"; do case $m in python3|python3-venv) pk+=(python@3.12);; libreoffice) ;; *) pk+=("$m");; esac; done
    [ ${#pk[@]} -gt 0 ] && brew install "${pk[@]}"
    [[ " ${missing[*]} " == *" libreoffice "* ]] && brew install --cask libreoffice
    ok "installed with Homebrew: ${missing[*]}"
  else
    need "Install Homebrew from https://brew.sh, then run this setup again."
  fi
else
  pk=(); for m in "${missing[@]}"; do case $m in poppler) pk+=(poppler-utils);; libreoffice) pk+=(libreoffice-impress);; python3-venv) pk+=(python3-venv python3-pip);; *) pk+=("$m");; esac; done
  if sudo -n true 2>/dev/null; then
    sudo apt-get update -qq && sudo DEBIAN_FRONTEND=noninteractive apt-get install -y -qq "${pk[@]}" && ok "installed with apt: ${pk[*]}"
  else
    need "Open a terminal and run: sudo apt update && sudo apt install -y ${pk[*]}   (it asks for your computer password). Then run this setup again."
  fi
fi
if command -v ffmpeg >/dev/null; then
  enc=$(ffmpeg -hide_banner -encoders 2>/dev/null)   # captured first: grep -q + pipefail misreports
  grep -q libx264 <<<"$enc" && grep -q libvpx-vp9 <<<"$enc" \
    && ok "ffmpeg has libx264 and libvpx-vp9" || need "Your ffmpeg lacks libx264 or libvpx-vp9. Install the full ffmpeg from your package manager."
fi

# ---------------------------------------------------------------- 2. Node 22
step "2/7 Node.js 22+"
node_major() { node --version 2>/dev/null | sed -E 's/^v([0-9]+).*/\1/'; }
if [ "$(node_major || echo 0)" -ge 22 ] 2>/dev/null; then
  ok "Node $(node --version)"
else
  export NVM_DIR="$HOME/.nvm"
  [ -s "$NVM_DIR/nvm.sh" ] || curl -fsSL https://raw.githubusercontent.com/nvm-sh/nvm/v0.40.3/install.sh | bash >/dev/null
  # shellcheck disable=SC1091
  . "$NVM_DIR/nvm.sh" && nvm install 22 >/dev/null && nvm alias default 22 >/dev/null
  [ "$(node_major || echo 0)" -ge 22 ] 2>/dev/null && ok "Node $(node --version) (nvm; new terminals pick it up)" \
    || need "Node 22 did not install. Install it from https://nodejs.org (LTS 22 or newer)."
fi

# ---------------------------------------------------------------- 3. Python venv
step "3/7 Python packages (~/.icpc-venv)"
[ -x "$VENV/bin/python" ] || python3 -m venv "$VENV"
if "$VENV/bin/pip" install -q --upgrade pip && "$VENV/bin/pip" install -q pillow numpy faster-whisper 'gdown>=6.5'; then
  ok "pillow, numpy, faster-whisper, gdown in $VENV"
else
  need "pip install into $VENV failed; send the error above to whoever set up the skills."
fi

# ---------------------------------------------------------------- 4. skill files (deck npm + fonts)
step "4/7 Deck tools and fonts"
if [ -f "$SKILLS_DIR/icpc-session-deck/scripts/package.json" ] && command -v npm >/dev/null; then
  npm --prefix "$SKILLS_DIR/icpc-session-deck/scripts" install --silent >/dev/null 2>&1 && ok "deck npm packages" || need "npm install for the deck failed."
fi
if [ "$OS" = mac ]; then FONTS="$HOME/Library/Fonts"; else FONTS="$HOME/.local/share/fonts"; fi
mkdir -p "$FONTS"
for f in "$SKILLS_DIR"/icpc-session-deck/assets/fonts/*.ttf "$SKILLS_DIR"/icpc-photo-frame/assets/fonts/*.ttf; do
  [ -f "$f" ] && cp -n "$f" "$FONTS/" 2>/dev/null
done
[ "$OS" = linux ] && command -v fc-cache >/dev/null && fc-cache -f "$FONTS" >/dev/null 2>&1
ok "fonts copied to $FONTS"

# ---------------------------------------------------------------- 5. Colab CLI
step "5/7 Google Colab CLI"
if ! command -v colab >/dev/null; then
  command -v uv >/dev/null || curl -LsSf https://astral.sh/uv/install.sh | sh >/dev/null 2>&1
  export PATH="$HOME/.local/bin:$PATH"
  uv tool install -q google-colab-cli >/dev/null 2>&1 || "$VENV/bin/pip" install -q google-colab-cli
  [ -x "$VENV/bin/colab" ] && ! command -v colab >/dev/null && ln -sf "$VENV/bin/colab" "$HOME/.local/bin/colab"
fi
if command -v colab >/dev/null; then
  ok "colab CLI $(colab version 2>/dev/null | grep -Eo '[0-9]+\.[0-9]+\.[0-9]+' | head -1) at $(command -v colab)"
  if out=$(timeout 60 colab sessions </dev/null 2>&1) && ! grep -qiE "error|401|403|unauth|credential" <<<"$out"; then
    ok "colab signed in"
  else
    need "Sign in to Google Colab once: open a terminal and run   colab sessions   then follow the browser sign-in with the Google account the team uses for Colab. Run 'colab readme' (section Authentication) if it asks for more."
  fi
else
  need "colab CLI did not install. Run: curl -LsSf https://astral.sh/uv/install.sh | sh && ~/.local/bin/uv tool install google-colab-cli"
fi

# ---------------------------------------------------------------- 6. Audacity 3.x
step "6/7 Audacity $AUD_VER"
mkdir -p "$APPS" "$HOME/.local/bin"
if [ "$OS" = linux ]; then
  if [ ! -x "$AUD_DIR/AppRun" ]; then
    glibc=$(ldd --version 2>/dev/null | head -1 | grep -Eo '[0-9]+\.[0-9]+$')
    base="22.04"; python3 -c "import sys; sys.exit(not (float('${glibc:-0}') < 2.35))" && base="20.04"
    img="$APPS/audacity-$AUD_VER.AppImage"
    [ -s "$img" ] || curl -fL --progress-bar -o "$img" \
      "https://github.com/audacity/audacity/releases/download/Audacity-$AUD_VER/audacity-linux-$AUD_VER-x64-$base.AppImage"
    chmod +x "$img"
    tmp=$(mktemp -d) && (cd "$tmp" && "$img" --appimage-extract >/dev/null) && mv "$tmp/squashfs-root" "$AUD_DIR" && rmdir "$tmp"
  fi
  if [ -x "$AUD_DIR/AppRun" ]; then
    printf '#!/usr/bin/env bash\nexec "%s/AppRun" "$@"\n' "$AUD_DIR" > "$HOME/.local/bin/audacity3" && chmod +x "$HOME/.local/bin/audacity3"
    mkdir -p "$HOME/.local/share/applications"
    printf '[Desktop Entry]\nType=Application\nName=Audacity 3 (ICPC)\nExec=%s %%F\nIcon=%s/audacity.png\nCategories=AudioVideo;Audio;\n' \
      "$HOME/.local/bin/audacity3" "$AUD_DIR" > "$HOME/.local/share/applications/audacity3-icpc.desktop"
    ok "Audacity $AUD_VER in $AUD_DIR (start it with: audacity3)"
    MODULE="$AUD_DIR/lib/audacity/modules/mod-script-pipe.so"
    CFG_DIR="$HOME/.config/audacity"
  else
    need "Audacity $AUD_VER did not install. Download audacity-linux-$AUD_VER AppImage from https://github.com/audacity/audacity/releases/tag/Audacity-$AUD_VER"
  fi
else
  if [ ! -d "/Applications/Audacity.app" ] || ! defaults read /Applications/Audacity.app/Contents/Info CFBundleShortVersionString 2>/dev/null | grep -q '^3\.'; then
    [ -d "/Applications/Audacity.app" ] && need "Your Audacity is version 4; AudacityMCP only works with Audacity 3. Audacity 3 is installed as /Applications/Audacity3.app."
    dmg="$APPS/audacity-$AUD_VER.dmg"
    [ -s "$dmg" ] || curl -fL --progress-bar -o "$dmg" \
      "https://github.com/audacity/audacity/releases/download/Audacity-$AUD_VER/audacity-macOS-$AUD_VER-universal.dmg"
    mnt=$(hdiutil attach -nobrowse -readonly "$dmg" | grep -Eo '/Volumes/.*' | head -1)
    dest="/Applications/Audacity.app"; [ -d "$dest" ] && dest="/Applications/Audacity3.app"
    cp -R "$mnt/Audacity.app" "$dest" && hdiutil detach -quiet "$mnt"
  fi
  ok "Audacity 3 in /Applications"
  CFG_DIR="$HOME/Library/Application Support/audacity"
  MODULE=$(ls /Applications/Audacity*.app/Contents/modules/mod-script-pipe.so 2>/dev/null | head -1)
fi

# Turn on mod-script-pipe (the bridge AudacityMCP drives). Audacity must be closed while this runs.
if [ -n "${CFG_DIR:-}" ]; then
  pgrep -xi audacity >/dev/null 2>&1 && need "Close Audacity, then run this setup again (it changes Audacity's settings)." || {
    mkdir -p "$CFG_DIR"; CFG="$CFG_DIR/audacity.cfg"; [ -f "$CFG" ] && cp "$CFG" "$CFG.bak-icpc"
    "$VENV/bin/python" - "$CFG" "${MODULE:-}" <<'EOF'
import os, sys, time, re
cfg, module = sys.argv[1], sys.argv[2]
text = open(cfg, encoding="utf-8").read() if os.path.exists(cfg) else ""
def put(text, section, key, value):
    lines = text.splitlines()
    try:
        i = lines.index(f"[{section}]")
    except ValueError:
        return text.rstrip("\n") + f"\n[{section}]\n{key}={value}\n"
    j = i + 1
    while j < len(lines) and not lines[j].startswith("["):
        if lines[j].startswith(key + "="):
            lines[j] = f"{key}={value}"
            return "\n".join(lines) + "\n"
        j += 1
    lines.insert(j, f"{key}={value}")
    return "\n".join(lines) + "\n"
text = put(text, "Module", "mod-script-pipe", "1")
if module and os.path.exists(module):
    text = put(text, "ModulePath", "mod-script-pipe", module)
    text = put(text, "ModuleDateTime", "mod-script-pipe",
               time.strftime("%Y-%m-%dT%H:%M:%S", time.localtime(os.path.getmtime(module))))
open(cfg, "w", encoding="utf-8").write(text)
EOF
    grep -q '^mod-script-pipe=1$' "$CFG" && ok "mod-script-pipe turned on in $CFG" || need "Turn on mod-script-pipe by hand: Audacity > Edit > Preferences > Modules > mod-script-pipe > Enabled, then restart Audacity."
  }
fi

# ---------------------------------------------------------------- 7. AudacityMCP + register it
step "7/7 AudacityMCP server"
if [ ! -d "$MCP_DIR/.git" ]; then git clone -q "$MCP_REPO" "$MCP_DIR"; fi
git -C "$MCP_DIR" fetch -q origin 2>/dev/null; git -C "$MCP_DIR" checkout -q "$MCP_COMMIT" 2>/dev/null
[ -x "$MCP_DIR/.venv/bin/python" ] || python3 -m venv "$MCP_DIR/.venv"
if "$MCP_DIR/.venv/bin/pip" install -q "$MCP_DIR" && [ -x "$MCP_DIR/.venv/bin/audacity-mcp" ]; then
  ok "audacity-mcp installed in $MCP_DIR/.venv"
  MCP_BIN="$MCP_DIR/.venv/bin/audacity-mcp"
  # Claude Code (CLI, desktop Code tab, IDE extensions)
  if command -v claude >/dev/null; then
    claude mcp remove --scope user audacity >/dev/null 2>&1
    claude mcp add --scope user audacity -- "$MCP_BIN" >/dev/null 2>&1 && ok "Claude Code: MCP server 'audacity' added" \
      || need "Claude Code: run   claude mcp add --scope user audacity -- $MCP_BIN"
  fi
  # Antigravity (app/IDE and CLI)
  if [ -d "$HOME/.gemini" ] || command -v agy >/dev/null || command -v antigravity >/dev/null; then
    for f in "$HOME/.gemini/antigravity/mcp_config.json" "$HOME/.gemini/config/mcp_config.json"; do
      "$VENV/bin/python" - "$f" "$MCP_BIN" <<'EOF'
import json, os, shutil, sys
path, binp = sys.argv[1], sys.argv[2]
os.makedirs(os.path.dirname(path), exist_ok=True)
data = {}
if os.path.exists(path):
    shutil.copy(path, path + ".bak-icpc")
    data = json.load(open(path)) or {}
data.setdefault("mcpServers", {})["audacity"] = {"command": binp, "args": []}
json.dump(data, open(path, "w"), indent=2)
EOF
    done
    ok "Antigravity: MCP server 'audacity' added to ~/.gemini/antigravity and ~/.gemini/config mcp_config.json"
  fi
  command -v claude >/dev/null || [ -d "$HOME/.gemini" ] || need "No Claude Code or Antigravity found. Add an MCP server named audacity with command: $MCP_BIN"
else
  need "audacity-mcp did not install (needs Python 3.10+). See $MCP_DIR/README.md."
fi

# ---------------------------------------------------------------- summary
echo; echo "================ SUMMARY ================"
for o in "${OKS[@]}"; do echo "OK         $o"; done
for n in "${NEEDS[@]}"; do echo "NEEDS YOU  $n"; done
if [ ${#NEEDS[@]} -eq 0 ]; then echo "SETUP_DONE"; else echo "SETUP_INCOMPLETE (${#NEEDS[@]} item(s) need the user)"; fi
