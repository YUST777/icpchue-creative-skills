# Windows

On Windows, every ICPC HUE skill runs inside **WSL** (Windows Subsystem for Linux: a real Ubuntu inside Windows). The tools (ffmpeg, Audacity 3, the Colab CLI, HyperFrames) run there exactly as on Linux. Your files on `C:` are visible inside Ubuntu under `/mnt/c`.

## 1. Install WSL (once, the user does this)

1. Open **PowerShell as administrator** (Start → type `PowerShell` → right-click → Run as administrator).
2. Run `wsl --install` and restart the computer.
3. Open **Ubuntu** from the Start menu. Choose a user name and password (this is the Ubuntu password `sudo` asks for later).
4. In PowerShell (normal): `wsl --update`. This also turns on WSLg, which shows Linux windows like Audacity on your desktop.

Needs Windows 10 21H2 or newer, or Windows 11.

## 2. Where the agent runs

**Best: run the agent inside Ubuntu.** Open Ubuntu, then install and start Claude Code there:

```bash
curl -fsSL https://claude.ai/install.sh | bash
claude
```

Then install the plugin inside that Claude Code (see the README). Every command in every skill works as written.

**Also works: the agent on Windows** (Claude Code for Windows, the Claude desktop app, Antigravity). Its shell is PowerShell, cmd or Git Bash, so it must send each command block to Ubuntu. The rule each skill follows:

1. Write the command block to a file, for example `C:\Users\<you>\icpc-run.sh`.
2. Run it in Ubuntu:
   - PowerShell or cmd: `wsl -e bash -lc "icpc-run /mnt/c/Users/<you>/icpc-run.sh"`
   - Git Bash: `MSYS_NO_PATHCONV=1 wsl -e bash -lc "icpc-run /mnt/c/Users/<you>/icpc-run.sh"`

`icpc-run` (installed by `icpc-setup`) removes Windows line endings, loads Node, and runs the file with bash. Before `icpc-setup` has run, start setup with:

```
wsl -e bash -l "/mnt/c/Users/<you>/path/to/skills/icpc-setup/scripts/setup.sh"
```

## Paths

| Windows | Inside Ubuntu |
|---|---|
| `C:\Users\Sara\Videos\session.mp4` | `/mnt/c/Users/Sara/Videos/session.mp4` |
| `D:\photos` | `/mnt/d/photos` |

Convert any path with `wsl wslpath -a 'C:\Users\Sara\Videos\session.mp4'`. `SKILL` and every file path in a command must be the Ubuntu form.

## Audacity and its MCP

`icpc-setup` installs Audacity 3 and AudacityMCP inside Ubuntu, and registers the MCP for:
- Claude Code inside Ubuntu (normal `audacity-mcp` command), and
- Claude Code for Windows and Antigravity for Windows, as `wsl.exe -e <path>/audacity-mcp`.

Start Audacity with `audacity3 &` in Ubuntu; its window opens on the Windows desktop through WSLg. The MCP finds it automatically.

## Troubleshooting

| Problem | Fix |
|---|---|
| `wsl: command not found` / `'wsl' is not recognized` | WSL is not installed: step 1 |
| `$'\r': command not found` | the file has Windows line endings: run it through `icpc-run` |
| Audacity window never opens | in PowerShell `wsl --update`, then `wsl --shutdown`, open Ubuntu again |
| Very slow on files in `/mnt/c` | normal for big videos; copying the recording into `~/` inside Ubuntu is faster |
