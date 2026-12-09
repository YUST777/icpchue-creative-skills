#!/usr/bin/env bash
# One-time setup for every ICPC HUE creative skill on Linux, WSL or macOS.
# Safe to rerun: each part checks first and skips what is already done.
# Ends with a SUMMARY block: OK lines, and NEEDS YOU lines for the user.
# usage: bash setup.sh            (no arguments)
set -uo pipefail

SKILLS_DIR="${ICPC_SKILLS_DIR:-$(cd "$(dirname "${BASH_SOURCE[0]}")/../.." && pwd)}"   # .../skills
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
  *) echo "Unsupported system $(uname -s). On Windows, run this inside WSL (Ubuntu): see docs/WINDOWS.md."; exit 1 ;;
esac
WSL=0; grep -qi microsoft /proc/sys/kernel/osrelease 2>/dev/null && WSL=1
SUDO=sudo; [ "$(id -u)" = 0 ] && SUDO=""
echo "System: $OS (WSL=$WSL)   Skills folder: $SKILLS_DIR"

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
  if [ -z "$SUDO" ] || sudo -n true 2>/dev/null; then
    $SUDO apt-get update -qq && $SUDO env DEBIAN_FRONTEND=noninteractive apt-get install -y -qq "${pk[@]}" && ok "installed with apt: ${pk[*]}"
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
  mkdir -p "$HOME/.local/bin"
  for b in node npm npx; do ln -sf "$(dirname "$(nvm which 22)")/$b" "$HOME/.local/bin/$b"; done   # agents' non-interactive shells skip nvm
  [ "$(node_major || echo 0)" -ge 22 ] 2>/dev/null && ok "Node $(node --version) (nvm, linked into ~/.local/bin)" \
    || need "Node 22 did not install. Install it from https://nodejs.org (LTS 22 or newer)."
fi

# ---------------------------------------------------------------- 3. Python venv
step "3/7 Python packages (~/.icpc-venv)"
[ -x "$VENV/bin/python" ] || python3 -m venv "$VENV"
if "$VENV/bin/pip" install -q --upgrade pip && "$VENV/bin/pip" install -q pillow numpy pymupdf faster-whisper 'gdown>=6.5'; then
  ok "pillow, numpy, pymupdf, faster-whisper, gdown in $VENV"
else
  need "pip install into $VENV failed; send the error above to whoever set up the skills."
fi

# icpc-run: runs a command file written by a Windows agent (strips CRLF, loads PATH and nvm)
mkdir -p "$HOME/.local/bin"
cat > "$HOME/.local/bin/icpc-run" <<'EOF'
#!/usr/bin/env bash
# usage: icpc-run file.sh   (Windows agents: wsl -e bash -lc "icpc-run /mnt/c/Users/<you>/icpc-run.sh")
export PATH="$HOME/.local/bin:$PATH"
[ -s "$HOME/.nvm/nvm.sh" ] && . "$HOME/.nvm/nvm.sh" >/dev/null 2>&1
f="${1:?command file}"; t=$(mktemp); tr -d '\r' < "$f" > "$t"; shift
bash "$t" "$@"; rc=$?; rm -f "$t"; exit $rc
EOF
chmod +x "$HOME/.local/bin/icpc-run"
ok "icpc-run helper in ~/.local/bin"

# ---------------------------------------------------------------- 4. skill files (deck npm + fonts)
step "4/7 Deck tools and fonts"
if [ -f "$SKILLS_DIR/icpc-session-deck/scripts/package.json" ] && command -v npm >/dev/null; then
  npm --prefix "$SKILLS_DIR/icpc-session-deck/scripts" install --silent >/dev/null 2>&1 && ok "deck npm packages" || need "npm install for the deck failed."
fi
if [ "$OS" = mac ]; then FONTS="$HOME/Library/Fonts"; else FONTS="$HOME/.local/share/fonts"; fi
mkdir -p "$FONTS"
for f in "$SKILLS_DIR"/icpc-session-deck/assets/fonts/*.ttf "$SKILLS_DIR"/icpc-photo-frame/assets/fonts/*.ttf "$SKILLS_DIR"/icpc-certificate/assets/fonts/*.ttf; do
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
    libs=$(LD_LIBRARY_PATH="$AUD_DIR/lib:$AUD_DIR/usr/lib" ldd "$AUD_DIR/bin/audacity" 2>/dev/null | awk '/not found/{print $1}' | sort -u | tr '\n' ' ')
    if [ -n "$libs" ]; then
      apt_libs="libportaudio2 libgtk-3-0t64 libasound2t64 libsm6 libxkbcommon-x11-0 libnss3 libgbm1 libegl1"
      grep -q 'VERSION_ID="2[0-3]' /etc/os-release 2>/dev/null && apt_libs="libportaudio2 libgtk-3-0 libasound2 libsm6 libxkbcommon-x11-0 libnss3 libgbm1 libegl1"
      if [ -z "$SUDO" ] || sudo -n true 2>/dev/null; then
        $SUDO env DEBIAN_FRONTEND=noninteractive apt-get install -y -qq $apt_libs >/dev/null 2>&1
      fi
      libs=$(LD_LIBRARY_PATH="$AUD_DIR/lib:$AUD_DIR/usr/lib" ldd "$AUD_DIR/bin/audacity" 2>/dev/null | awk '/not found/{print $1}' | sort -u | tr '\n' ' ')
      [ -z "$libs" ] && ok "Audacity system libraries" || need "Audacity needs system libraries. Run: sudo apt install -y $apt_libs   (missing: $libs)"
    fi
    if [ "$WSL" = 1 ] && [ -z "${DISPLAY:-}${WAYLAND_DISPLAY:-}" ]; then
      need "Windows cannot show Linux windows yet (WSLg is off). In PowerShell run: wsl --update   then: wsl --shutdown   then open Ubuntu again."
    fi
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
  # WSL: also register for agents that run on the Windows side (they start the server through wsl.exe)
  if [ "$WSL" = 1 ] && command -v cmd.exe >/dev/null; then
    WINHOME=$(cd /mnt/c 2>/dev/null && cmd.exe /c "echo %USERPROFILE%" 2>/dev/null | tr -d '\r')
    WINHOME_WSL=$(wslpath -a "$WINHOME" 2>/dev/null)
    if [ -n "$WINHOME_WSL" ] && [ -d "$WINHOME_WSL" ]; then
      if (cd /mnt/c && cmd.exe /c "where claude" >/dev/null 2>&1); then
        (cd /mnt/c && cmd.exe /c "claude mcp remove --scope user audacity" >/dev/null 2>&1)
        (cd /mnt/c && cmd.exe /c "claude mcp add --scope user audacity -- wsl.exe -e $MCP_BIN" >/dev/null 2>&1) \
          && ok "Claude Code for Windows: MCP 'audacity' added (runs through wsl.exe)" \
          || need "Claude Code for Windows: in PowerShell run   claude mcp add --scope user audacity -- wsl.exe -e $MCP_BIN"
      fi
      if [ -d "$WINHOME_WSL/.gemini" ]; then
        for f in "$WINHOME_WSL/.gemini/antigravity/mcp_config.json" "$WINHOME_WSL/.gemini/config/mcp_config.json"; do
          "$VENV/bin/python" - "$f" "$MCP_BIN" <<'EOF'
import json, os, shutil, sys
path, binp = sys.argv[1], sys.argv[2]
os.makedirs(os.path.dirname(path), exist_ok=True)
data = {}
if os.path.exists(path):
    shutil.copy(path, path + ".bak-icpc")
    data = json.load(open(path, encoding="utf-8")) or {}
data.setdefault("mcpServers", {})["audacity"] = {"command": "wsl.exe", "args": ["-e", binp]}
json.dump(data, open(path, "w", encoding="utf-8"), indent=2)
EOF
        done
        ok "Antigravity for Windows: MCP 'audacity' added (runs through wsl.exe)"
      fi
    fi
  fi
  command -v claude >/dev/null || [ -d "$HOME/.gemini" ] || [ "$WSL" = 1 ] || need "No Claude Code or Antigravity found. Add an MCP server named audacity with command: $MCP_BIN"
else
  need "audacity-mcp did not install (needs Python 3.10+). See $MCP_DIR/README.md."
fi

# ---------------------------------------------------------------- summary
echo; echo "================ SUMMARY ================"
for o in "${OKS[@]}"; do echo "OK         $o"; done
for n in "${NEEDS[@]}"; do echo "NEEDS YOU  $n"; done
if [ ${#NEEDS[@]} -eq 0 ]; then echo "SETUP_DONE"; else echo "SETUP_INCOMPLETE (${#NEEDS[@]} item(s) need the user)"; fi
