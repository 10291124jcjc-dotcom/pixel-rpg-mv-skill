"""
Fast CLI Renderer for Pixel RPG Storytelling Music Videos (1280x720 @ 24fps).

Supports both:
  - Built-in royalty-free 8-bit Y2K pop ballad synthesis (zero copyright risk)
  - Custom user song audio via `--audio path/to/song.mp3`
"""

from __future__ import annotations

import argparse
import json
import math
import subprocess
import sys
import tempfile
import time
from pathlib import Path

from PIL import Image

SCRIPT_DIR = Path(__file__).resolve().parent
if str(SCRIPT_DIR) not in sys.path:
    sys.path.insert(0, str(SCRIPT_DIR))

from pixel_mv_audio import prepare_external_audio, synthesize_y2k_ballad
from pixel_rpg_engine import LH, LW, render_pixel_mv_frame


def save_contact_sheet(cfg: dict, fps: int, scale: int, out_path: str) -> None:
    picks = []
    for sc in cfg["scenes"]:
        s0, s1 = float(sc["start_s"]), float(sc["end_s"])
        if sc.get("type") == "save_slots_finale":
            # Show BOTH the RPG save menu AND the starry firework finale!
            for frac in (0.30, 0.80):
                fi = int(round((s0 + (s1 - s0) * frac) * fps))
                picks.append(Image.fromarray(render_pixel_mv_frame(cfg, fi, fps=fps, scale=scale)).resize((480, 270), Image.NEAREST))
        else:
            fi = int(round((s0 + (s1 - s0) * 0.65) * fps))
            picks.append(Image.fromarray(render_pixel_mv_frame(cfg, fi, fps=fps, scale=scale)).resize((480, 270), Image.NEAREST))

    cols = 4
    rows = (len(picks) + cols - 1) // cols
    canvas = Image.new("RGB", (cols * 480, rows * 270), (16, 15, 22))
    for i, im in enumerate(picks):
        canvas.paste(im, ((i % cols) * 480, (i // cols) * 270))
    Path(out_path).parent.mkdir(parents=True, exist_ok=True)
    canvas.save(out_path, quality=92)


def export_gif(mp4_path: str, gif_path: str, start_s: float = 12.0, dur_s: float = 6.5) -> None:
    Path(gif_path).parent.mkdir(parents=True, exist_ok=True)
    vf = (
        f"trim={start_s:.2f}:{start_s + dur_s:.2f},setpts=PTS-STARTPTS,fps=12,scale=480:-1:flags=neighbor,"
        "split[s0][s1];[s0]palettegen=max_colors=128:stats_mode=diff[p];"
        "[s1][p]paletteuse=dither=none"
    )
    subprocess.run(["ffmpeg", "-y", "-v", "error", "-i", mp4_path, "-vf", vf, "-loop", "0", gif_path], check=True)


def main() -> None:
    parser = argparse.ArgumentParser(description="Render Pixel RPG Storytelling MV (1280x720 @ 24fps)")
    parser.add_argument("--config", required=True, help="Path to MV storyboard JSON")
    parser.add_argument("--output", required=True, help="Output MP4 path")
    parser.add_argument("--audio", default="", help="Optional custom MP3/WAV song path (uses built-in 8-bit ballad if omitted)")
    parser.add_argument("--contact-sheet", default="", help="Optional contact sheet JPG path")
    parser.add_argument("--gif", default="", help="Optional README preview GIF path")
    parser.add_argument("--audio-preview", default="", help="Optional MP3 copy of audio for QA")
    args = parser.parse_args()

    t0 = time.time()
    cfg = json.loads(Path(args.config).read_text(encoding="utf-8"))
    fps = int(cfg.get("fps", 24))
    scale = int(cfg.get("scale", 4))
    w, h = LW * scale, LH * scale
    total_dur = max(float(sc["end_s"]) for sc in cfg["scenes"])
    n_frames = int(math.ceil(total_dur * fps))

    print(f"[pixel-rpg-mv] {cfg.get('title','MV')} | {w}x{h}@{fps}fps | {len(cfg['scenes'])} scenes | {total_dur:.2f}s ({n_frames} frames)", flush=True)

    Path(args.output).parent.mkdir(parents=True, exist_ok=True)
    with tempfile.TemporaryDirectory() as tmpdir:
        wav_path = str(Path(tmpdir) / "song.wav")
        ffmpeg_log = str(Path(tmpdir) / "ffmpeg.log")

        if args.audio:
            a_stats = prepare_external_audio(args.audio, total_dur, wav_path)
            print(f"  External audio prepared: RMS={a_stats['rms_db']} dBFS | Peak={a_stats['peak_db']} dBFS", flush=True)
        else:
            a_stats = synthesize_y2k_ballad(total_dur, wav_path, bpm=float(cfg.get("bpm", 88.0)))
            print(f"  8-bit Y2K ballad synthesized: RMS={a_stats['rms_db']} dBFS | Peak={a_stats['peak_db']} dBFS", flush=True)

        if args.audio_preview:
            Path(args.audio_preview).parent.mkdir(parents=True, exist_ok=True)
            subprocess.run(["ffmpeg", "-y", "-v", "error", "-i", wav_path, "-c:a", "libmp3lame", "-b:a", "192k", args.audio_preview], check=True)

        cmd = [
            "ffmpeg", "-y", "-loglevel", "error",
            "-f", "rawvideo", "-vcodec", "rawvideo", "-s", f"{w}x{h}", "-pix_fmt", "rgb24", "-r", str(fps), "-i", "-",
            "-i", wav_path,
            "-c:v", "libx264", "-profile:v", "high", "-level:v", "4.1", "-pix_fmt", "yuv420p",
            "-crf", "16", "-preset", "medium",
            "-c:a", "aac", "-b:a", "192k", "-shortest", "-movflags", "+faststart",
            args.output,
        ]
        with open(ffmpeg_log, "wb") as logf:
            proc = subprocess.Popen(cmd, stdin=subprocess.PIPE, stderr=logf)
            assert proc.stdin is not None
            for fi in range(n_frames):
                rgb = render_pixel_mv_frame(cfg, fi, fps=fps, scale=scale)
                proc.stdin.write(rgb.tobytes())
                if (fi + 1) % 240 == 0 or (fi + 1) == n_frames:
                    print(f"  Rendered {fi+1}/{n_frames} frames ({time.time()-t0:.1f}s)", flush=True)
            proc.stdin.close()
            rc = proc.wait()
            if rc != 0:
                raise RuntimeError(f"FFmpeg error (rc={rc}): {Path(ffmpeg_log).read_text(errors='ignore')}")

    size_mb = Path(args.output).stat().st_size / (1024 * 1024)
    print(f"  MP4 encoded: {args.output} ({size_mb:.2f} MB)", flush=True)

    if args.contact_sheet:
        save_contact_sheet(cfg, fps, scale, args.contact_sheet)
        print(f"  Contact sheet saved: {args.contact_sheet}", flush=True)

    if args.gif:
        export_gif(args.output, args.gif, start_s=13.5, dur_s=7.0)
        gif_mb = Path(args.gif).stat().st_size / (1024 * 1024)
        print(f"  GIF saved: {args.gif} ({gif_mb:.2f} MB)", flush=True)

    print(f"[pixel-rpg-mv] Done in {time.time()-t0:.1f}s", flush=True)


if __name__ == "__main__":
    main()
