# Pixel RPG MV Scene Templates (`storyboard.json`)

## Top-Level Fields
- `title`: Song/MV title.
- `fps`: Default `24` (matches classic pixel animation feel).
- `scale`: Integer nearest-neighbor scale from `320×180` (`4` = `1280×720`, `6` = `1920×1080`).
- `bpm`: Tempo for built-in 8-bit Y2K ballad synthesizer (ignored if `--audio` is supplied).
- `scenes`: Ordered array of timed scene entries.

## Per-Scene Common Fields
- `type`: One of the 7 templates below.
- `start_s`, `end_s`: Start and end timestamps in seconds.
- `speaker`: `"他"` (gold), `"她"` (pink), or `"合"` (lavender).
- `lyric`: Chinese/English lyric line rendered with karaoke wipe inside the bottom RPG dialogue bar.

## All 7 Templates
| Type | Visual Metaphor | Extra Fields |
| :--- | :--- | :--- |
| `classroom_2010` | Green chalkboard, top scoreboard, paper-ball toss arc into trash can, school-uniform duo | `date_label`, `duty_label`, `chalk_right`, `scoreboard` |
| `split_rooms` | Left late-night studio with DAW equalizer & guitar; right glowing vanity mirror room | `clock` |
| `life_divergence_graph` | Polaroid shared memory splitting into rising pink charm line vs falling yellow indie-music line | `split_word`, `top_label`, `bot_label` |
| `vanity_stat_bars` | Bulb-lit mirror, 5-step makeup checklist (+99), top-left `魅力` bar rising vs bottom-left `真心` bar draining | `items` (up to 5 strings) |
| `chat_window` | Retro phone chat bubbles + read receipt + bottom draft that types out and deletes itself unsent | `chat_title`, `messages`, `draft` |
| `rain_crosswalk` | Framed rainy night street, yellow umbrella, dotted eye-contact sightline | `whisper` |
| `save_slots_finale` | RPG `"- 读取存档 -"` bouncing cursor transitioning into starry twin portraits + pixel fireworks | `saves` (`[[title, sub], ...]`) |
