# Pixel RPG MV Skill (`pixel-rpg-mv`)

> **100% Pure-Code 16-Bit Pixel RPG Storytelling Music Video Generator (`1280×720 @ 24fps`)** — Turns song lyrics into nostalgic retro game UI metaphors (diverging life graph, `魅力` vs `真心` vanity stat bars, classroom scoreboard, split late-night rooms, unsent mobile chat draft, rainy crosswalk, RPG save-slot menu) with crisp 1-bit pixel Chinese karaoke lyrics and built-in royalty-free 8-bit Y2K ballad or custom `--audio` MP3 support (inspired by Douyin's `@许愿池已打烊`).
>
> **纯代码本地生成复古像素 RPG 剧情歌词 MV Skill（`1280×720`）** — 零视频模型费用、零画师手绘成本，把每句歌词变成戳心游戏界面（人生分叉折线图、魅力涨满/真心掉空双血条化妆镜、教室黑板记分牌、双人分屏房间、打完又删的微信草稿箱、雨夜十字路口、RPG 读档菜单），自带免版权千禧年怀旧 8-bit 旋律，也支持直接传入任意外部歌曲 MP3 一键出片。

<p align="center">
  <img src="docs/demo_unsent_draft.gif" alt="Pixel RPG MV Demo" width="520" />
</p>

- **Full `1280×720` Demo MV (with Royalty-Free 8-Bit Y2K Ballad)**: [`docs/demo_unsent_draft.mp4`](docs/demo_unsent_draft.mp4) (`《未发出的草稿 · 2010年的夏末》`, `48.0s`, `24fps`, `H.264/AAC`)
- **Full 7-Scene Contact Sheet**: [`docs/preview_contact_sheet.jpg`](docs/preview_contact_sheet.jpg)

---

## Why This Skill Exists / 为什么做这个 Skill

Pixel RPG storytelling MVs (such as Douyin's `@许愿池已打烊` — only 37 posts, 2.54M likes, 477K likes on a single pixel MV) achieve insane engagement because every lyric is translated into a relatable retro-game UI punchline (`魅力 +99` while `真心` drains to zero, or `SAVE 01 2010 天台`). Using pure integer-scaled pixel code (`320×180 × 4`), an entire MV renders locally in ~10 seconds with zero AI flickering and zero video-API spend.

---

## Included Storyboard Presets / 内置 2 套完整像素分镜预设

| Preset | Config | Highlights / 看点 |
| :--- | :--- | :--- |
| **未发出的草稿** *(Flagship)* | [`examples/unsent_draft/storyboard.json`](examples/unsent_draft/storyboard.json) | Showcases all 7 RPG narrative templates (`48.0s`) synced to our original 88 BPM 8-bit Canon pop ballad. |
| **凌晨两点的末班车** | [`examples/late_night_rain/storyboard.json`](examples/late_night_rain/storyboard.json) | Compact 4-scene late-night nostalgia cut (`32.0s`) ready for custom song swaps. |

---

## Quick Start / 快速上手

### Option A: Use Directly as an Antigravity / Claude Code Skill

```text
Clone https://github.com/10291124jcjc-dotcom/pixel-rpg-mv-skill into .agents/skills/pixel-rpg-mv and use the pixel-rpg-mv skill to create a 7-scene pixel RPG MV storyboard for my song and render a 1280x720 MP4.
```

### Option B: Run Locally via CLI

```bash
pip install -r requirements.txt

# Render flagship demo with built-in royalty-free 8-bit ballad
python .agents/skills/pixel-rpg-mv/scripts/render_pixel_mv.py \
  --config examples/unsent_draft/storyboard.json \
  --output out/unsent_draft.mp4 \
  --contact-sheet out/unsent_draft_sheet.jpg

# Swap in ANY custom MP3 song + your own lyric timing JSON
python .agents/skills/pixel-rpg-mv/scripts/render_pixel_mv.py \
  --config examples/unsent_draft/storyboard.json \
  --audio path/to/your_song.mp3 \
  --output out/custom_pixel_mv.mp4

# Verify codec & loudness
python .agents/skills/pixel-rpg-mv/scripts/qa_verify.py out/unsent_draft.mp4
```

---

## Visual Preview (All 7 Pixel RPG Scenes)

![7-Scene Contact Sheet](docs/preview_contact_sheet.jpg)

---

## License

MIT License — free for personal and commercial use.
