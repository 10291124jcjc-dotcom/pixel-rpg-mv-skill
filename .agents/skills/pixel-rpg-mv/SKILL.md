---
name: pixel-rpg-mv
description: Pure-code 16-bit Pixel RPG Storytelling Music Video generator (1280x720 @ 24fps, @许愿池已打烊 style). Translates song lyrics into interactive retro game UI metaphors (diverging life graph, Charm vs Sincerity vanity stat bars, classroom chalkboard, split late-night rooms, unsent mobile chat draft, rainy crosswalk, RPG save-slot menu) with crisp 1-bit pixel Chinese karaoke lyrics and built-in royalty-free 8-bit Y2K ballad or custom MP3 audio.
---

# Pixel RPG MV Skill (`pixel-rpg-mv`)

Produce viral retro 16-bit pixel-art RPG storytelling Music Videos (`1280×720 @ 24fps`, `@许愿池已打烊` style) using 100% pure local code — zero video-API spend, zero hand-drawn animation frames, razor-sharp integer-scaled pixel art (`320×180 × 4`).

## When to Use This Skill
- Turning nostalgic pop songs (or original tracks) into deeply emotional pixel-art RPG narrative MVs where every lyric becomes a clever retro game UI metaphor.
- Batch-generating pixel MVs for fan song requests simply by supplying a custom `--audio song.mp3` and a timed `storyboard.json`.

## Core Architecture
1. **Pixel RPG Scene Engine** (`scripts/pixel_rpg_engine.py`):
   - Native `320×180` pixel-locked canvas upscaled `4×` via `NEAREST` to `1280×720` (zero blur).
   - Crisp 1-bit un-antialiased Chinese pixel bitmap typography (`simsun` embedded pixel glyphs).
   - Persistent bottom RPG dialogue lyric bar (`他` gold / `她` pink / `合` lavender) with progressive karaoke character wipe.
   - 7 reusable storytelling templates: `classroom_2010`, `split_rooms`, `life_divergence_graph`, `vanity_stat_bars`, `chat_window`, `rain_crosswalk`, `save_slots_finale`.
2. **Audio Engine** (`scripts/pixel_mv_audio.py`):
   - Built-in royalty-free 8-bit Y2K Mandopop-style Canon ballad synthesizer (electric piano, chiptune lead with ping-pong delay, warm strings, lo-fi groove) for copyright-safe demos.
   - Seamless `--audio path/to/song.mp3` ingestion to render MVs for any real song.
3. **Fast CLI Renderer & QA Validator** (`scripts/render_pixel_mv.py`, `scripts/qa_verify.py`):
   - Renders 1,200+ crisp pixel frames in ~10 seconds on CPU, exports H.264/AAC MP4, contact sheet, and README GIF, and validates loudness & codec compliance.

## Production SOP

### Step 1: Author a `storyboard.json`
See [references/scene_templates.md](references/scene_templates.md) for all 7 RPG scene schemas. Map each lyric phrase (`start_s` → `end_s`, `speaker`: `"他"` / `"她"` / `"合"`) to a contrasting game-UI visual metaphor.

### Step 2: Render with Built-In 8-Bit Ballad or Your Own Song
```bash
# Built-in royalty-free 8-bit Y2K ballad demo
python .agents/skills/pixel-rpg-mv/scripts/render_pixel_mv.py \
  --config examples/unsent_draft/storyboard.json \
  --output out/unsent_draft.mp4 \
  --contact-sheet out/unsent_draft_sheet.jpg

# Using your own MP3 song
python .agents/skills/pixel-rpg-mv/scripts/render_pixel_mv.py \
  --config my_song/storyboard.json \
  --audio my_song/track.mp3 \
  --output out/my_pixel_mv.mp4
```

### Step 3: Run Automated & Visual/Audio QA
```bash
python .agents/skills/pixel-rpg-mv/scripts/qa_verify.py out/unsent_draft.mp4
```
Inspect the contact sheet to confirm razor-sharp 1-bit pixel Chinese text, clean `他/她/合` lyric contrast, and zero UI overlap.
