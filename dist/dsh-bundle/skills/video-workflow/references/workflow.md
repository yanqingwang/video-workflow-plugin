# Build workflow

## Inputs
- `assetsRoot`: photo/clip directory (required)
- travel note path or inline facts
- `outputRoot`, `fonts`, `ffmpeg`, `python`, `bgm`

## Steps
1. **Inventory**: gather file names + timestamps; group by date and location; flag 0-byte / corrupt media (`ffprobe`); note HEIC files.
2. **Fact check**: cross-check every place name against the note, visible signs, plaques, or user confirmation. Mark uncertain items and drop them rather than guess.
3. **Outline**: choose a structure — item-by-item, real-footage-first, or logic-opening + dynamic-middle + summary. Write shot order, caption per shot, cover candidates, BGM candidates.
4. **Build**: generate cards/overlays with PIL; per shot use ffmpeg zoompan for stills or crop/scale for clips; normalize to `1080x1920 / 30fps / yuv420p / setsar=1`; crossfade; add BGM with loudness normalization; burn captions.
5. **Verify**: extract one frame per shot and compare caption vs picture; fix mismatches. Verify cover readability; ensure no clear faces.
6. **Visitor iteration**: ask 2–3 visitor-perspective questions; revise outline/captions/cover twice.
7. **Publish pack**: title, description, hashtags, platform fields; prepare or publish per user instruction.
8. **Ledger**: follow `ledger.target` — `local` writes the Markdown ledger; `feishu` uses lark-mcp-bridge after authorization and appends to the configured document.

## BGM
- If `bgm.libraryDir` is set, choose from that library and record the chosen track in the shot manifest.
- If not set, select a popular royalty-free track, note the source/license, and set `bgm.selectedTrack`.
- Never embed a paid or unlicensed track without confirmation.

## Portability
No absolute paths belong in this skill's standard content. All machine-specific paths come from the config file. Engine checks: `scripts/validate_config.py`.
