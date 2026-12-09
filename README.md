# ICPC HUE Creative Skills

One plugin, six skills for the ICPC HUE creative team. Each skill is a step-by-step procedure with its own scripts, fonts and logos, so the agent follows it without guessing.

| Job | Skill | You get |
|---|---|---|
| Slides for a training session | [`icpc-session-deck`](skills/icpc-session-deck/SKILL.md) | Editable 16:9 PowerPoint, click reveals, answers in speaker notes |
| Blue frame on event photos | [`icpc-photo-frame`](skills/icpc-photo-frame/SKILL.md) | Framed photo or album, optional award badges |
| Certificates of appreciation | [`icpc-certificate`](skills/icpc-certificate/SKILL.md) | Print-ready A4 vector PDFs + 600 DPI PNGs + combined PDF |
| Edit a recorded session | [`icpc-lesson-video`](skills/icpc-lesson-video/SKILL.md) | Clean 1080p MP4 + YouTube chapter list |
| Event recap reel | [`icpc-event-reel`](skills/icpc-event-reel/SKILL.md) | 9:16 MP4 like the Orientation Day reel |
| First-time computer setup | [`icpc-setup`](skills/icpc-setup/SKILL.md) | Every tool above, Colab CLI, Audacity 3 + its MCP, ready to use |

## Install

**Windows:** the skills run inside WSL (Ubuntu). Read [docs/WINDOWS.md](docs/WINDOWS.md) first; the easiest way is to install and run Claude Code inside Ubuntu.

### Claude Code

In Claude Code, run:

```
/plugin marketplace add YUST777/icpchue-creative-skills
/plugin install icpchue-creative@icpchue-creative-skills
```

On Claude Code 2.1.275 or later, one line does both:

```
/plugin install icpchue-creative --marketplace YUST777/icpchue-creative-skills
```

Update later with `/plugin marketplace update icpchue-creative-skills`.

### Antigravity

CLI:

```bash
agy plugin install https://github.com/YUST777/icpchue-creative-skills
```

Antigravity app or IDE: clone the repo into the global plugins folder, then restart Antigravity.

```bash
git clone https://github.com/YUST777/icpchue-creative-skills ~/.gemini/config/plugins/icpchue-creative
```

For one project only, clone it into `<project>/.agents/plugins/icpchue-creative` instead.

### Skills only (any agent)

```bash
git clone https://github.com/YUST777/icpchue-creative-skills && cd icpchue-creative-skills
./install.sh --claude        # or --antigravity, --codex, --all, --workspace /path/to/project
```

## Tools each skill needs

After installing the plugin, tell the agent once:

> Use `icpc-setup` to set up this computer for all ICPC HUE creative skills. Do every step yourself and only stop for things that need me, like my password or a sign-in. Keep going until it says SETUP_DONE.

It installs everything below. Each skill's Step 1 also checks its own tools. In short:

| Skill | Needs |
|---|---|
| `icpc-session-deck` | Node.js 18+, LibreOffice, Poppler (`pdftoppm`), Python 3 + Pillow |
| `icpc-photo-frame` | Python 3 + Pillow + NumPy |
| `icpc-certificate` | Python 3 + Pillow + PyMuPDF, Google Chrome/Chromium, Poppler (`pdftoppm`) |
| `icpc-lesson-video` | FFmpeg (libx264, libvpx-vp9), Node.js 22+, Python 3 + Pillow, `faster-whisper`, `gdown`; Colab CLI (`google-colab-cli`) for the large-v3 transcript |
| `icpc-event-reel` | FFmpeg, Node.js 22+, Python 3 + Pillow |

## Use

Name the skill and point at the files. Copy-paste prompts are in the [coworker guide](docs/COWORKER-GUIDE.md). Brand colors and marks: [brand guide](brand/ICPC-HUE-Brand-Guide.md).
