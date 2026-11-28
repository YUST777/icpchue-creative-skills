# ICPC HUE Creative Skills

Three skills for the ICPC HUE creative team. Each includes the brand references and tools needed to produce the work. The agent adapts the approach to the instructor's material, the photos, or the recording.

| Job | Skill | Deliverable |
|---|---|---|
| Present a training session | [`icpc-session-deck`](skills/icpc-session-deck/SKILL.md) | Editable 16:9 PowerPoint, with click reveals where they help teach |
| Brand event photos | [`icpc-photo-frame`](skills/icpc-photo-frame/SKILL.md) | Blue-framed photo or album, with optional badges from confirmed labels |
| Edit a full recorded session | [`icpc-lesson-video`](skills/icpc-lesson-video/SKILL.md) | Clean 1080p MP4 with ICPC HUE graphics and a YouTube chapter list |

## Install

```bash
npx skills add YUST777/icpchue-creative-skills
```

To install from a clone, run `./install.sh --codex`, `./install.sh --claude`, or `./install.sh --antigravity`. Use `./install.sh --workspace /path/to/project` for a workspace install. The script replaces existing copies of these skill folders. Dependencies for the packaged tools are documented in each skill.

Tell your agent which job you need and point it to the actual files. The [coworker guide](docs/COWORKER-GUIDE.md) has prompts to start with. See the [Season 2026/2027 brand guide](brand/ICPC-HUE-Brand-Guide.md) for the shared colors, marks, and typography.
