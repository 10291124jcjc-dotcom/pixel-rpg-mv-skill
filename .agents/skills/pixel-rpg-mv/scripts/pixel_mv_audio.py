"""
8-Bit Nostalgic Y2K Pop Ballad Synthesizer for Pixel RPG Music Videos.

Produces a warm, bittersweet, royalty-free 2010s Mandopop-inspired Canon progression
(C -> G -> Am -> Em -> F -> C -> F -> G at 88 BPM) with:
  - Warm electric-piano / 8-bit bell chords
  - Expressive nostalgic chiptune lead melody with subtle vibrato & stereo ping-pong delay
  - Soft lo-fi retro kick/snare/hi-hat pulse lifting the chorus
  - Clean mastering to ~-15.5 dBFS RMS, Peak <= -1.5 dBFS

Also supports loading and cleanly trimming/normalizing any user-supplied external song MP3/WAV.
"""

from __future__ import annotations

import math
import subprocess
import wave
from pathlib import Path
from typing import Dict

import numpy as np
from scipy.signal import butter, sosfiltfilt

SR = 44100


def midi_to_hz(m: float) -> float:
    return 440.0 * (2.0 ** ((m - 69.0) / 12.0))


def synthesize_y2k_ballad(duration_s: float, out_wav: str, bpm: float = 88.0) -> Dict[str, float]:
    """Synthesize a bittersweet nostalgic 8-bit Y2K pop ballad in F major (Canon progression)."""
    n = int(round(duration_s * SR))
    beat_s = 60.0 / bpm
    bar_s = beat_s * 4.0
    buf = np.zeros((n, 2), dtype=np.float64)

    # Classic nostalgic Mandopop Canon progression in F major (8-bar loop):
    # F -> C/E -> Dm -> Am -> Bb -> F -> Bb -> C
    prog = [
        (53, [65, 69, 72]),  # F
        (52, [64, 67, 72]),  # C/E
        (50, [62, 65, 69]),  # Dm
        (45, [60, 64, 69]),  # Am
        (46, [62, 65, 70]),  # Bb
        (41, [60, 65, 69]),  # F
        (46, [62, 65, 70]),  # Bb
        (48, [64, 67, 72]),  # C
    ]

    # Catchy nostalgic 8-bar melody (MIDI notes per half-beat; 0 = rest/sustain)
    # 8 notes per bar x 8 bars = 64 eighth-note steps
    melody_steps = [
        # Bar 0 (F): A4 - G4 F4 - C5 - A4 -
        69, 0, 67, 65, 72, 0, 69, 0,
        # Bar 1 (C/E): G4 - - E4 G4 - C5 -
        67, 0, 0, 64, 67, 0, 72, 0,
        # Bar 2 (Dm): F4 - E4 D4 - A4 - F4 -
        65, 0, 64, 62, 69, 0, 65, 0,
        # Bar 3 (Am): E4 - - C4 E4 - A4 -
        64, 0, 0, 60, 64, 0, 69, 0,
        # Bar 4 (Bb): D5 - C5 Bb4 - A4 G4 F4
        74, 0, 72, 70, 69, 0, 67, 65,
        # Bar 5 (F): A4 - - F4 A4 - C5 -
        69, 0, 0, 65, 69, 0, 72, 0,
        # Bar 6 (Bb): D5 - C5 Bb4 - C5 D5 -
        74, 0, 72, 70, 72, 0, 74, 0,
        # Bar 7 (C): C5 - - - G4 - A4 -
        72, 0, 0, 0, 67, 0, 69, 0,
    ]

    n_bars = int(math.ceil(duration_s / bar_s))
    rng = np.random.default_rng(2010)

    # 1. Warm 8-bit Electric Piano / Music-Box Chords + Triangle Sub-Bass
    note_len = int(round(bar_s * 1.15 * SR))
    tn = np.arange(note_len, dtype=np.float64) / SR
    for bi in range(n_bars):
        bass_m, triad = prog[bi % len(prog)]
        t_bar = bi * bar_s
        idx = int(round(t_bar * SR))
        if idx >= n:
            break

        # Warm triangle bass (2 half-notes per bar)
        fb = midi_to_hz(bass_m - 12)
        for sub_i in (0, 2):
            i0 = int(round((t_bar + sub_i * beat_s) * SR))
            if i0 >= n:
                break
            blen = min(n - i0, int(round(beat_s * 1.9 * SR)))
            tb = np.arange(blen, dtype=np.float64) / SR
            b_env = np.minimum(1.0, tb / 0.015) * np.exp(-tb / 0.95)
            b_sig = (2.0 / math.pi) * np.arcsin(np.sin(2.0 * math.pi * fb * tb)) * b_env * 0.22
            buf[i0 : i0 + blen, 0] += b_sig
            buf[i0 : i0 + blen, 1] += b_sig

        # Arpeggiated electric piano / music-box chord across 4 beats
        arp_order = [triad[0], triad[1], triad[2], triad[1], triad[0] + 12, triad[2], triad[1], triad[2]]
        for step in range(8):
            i0 = int(round((t_bar + step * beat_s * 0.5) * SR))
            if i0 >= n:
                break
            alen = min(n - i0, int(round(1.1 * SR)))
            ta = np.arange(alen, dtype=np.float64) / SR
            fa = midi_to_hz(arp_order[step])
            env = np.minimum(1.0, ta / 0.008) * np.exp(-ta / 0.42)
            ep = env * (0.70 * np.sin(2.0 * math.pi * fa * ta) + 0.22 * np.sin(4.0 * math.pi * fa * ta) * np.exp(-ta / 0.14))
            vel = 0.095 if step % 2 == 0 else 0.065
            pan = 0.30 + 0.40 * ((step % 4) / 3.0)
            buf[i0 : i0 + alen, 0] += ep * vel * (1.0 - pan)
            buf[i0 : i0 + alen, 1] += ep * vel * pan

        # Lush warm string pad entering from bar 4 onwards for emotional swell
        if bi >= 4:
            elen = min(n - idx, note_len)
            te = tn[:elen]
            s_env = np.minimum(1.0, te / 0.45) * np.exp(-np.maximum(0.0, te - bar_s * 0.75) / 0.45)
            for ni, cm in enumerate(triad):
                fc = midi_to_hz(cm)
                pad_v = 0.045 * s_env * (np.sin(2.0 * math.pi * fc * te) + 0.25 * np.sin(4.0 * math.pi * fc * te + 0.5))
                buf[idx : idx + elen, 0] += pad_v * (0.85 if ni % 2 == 0 else 1.10)
                buf[idx : idx + elen, 1] += pad_v * (1.10 if ni % 2 == 0 else 0.85)

    # 2. Expressive Chiptune Square/Triangle Lead Melody (starts at bar 0, lifts octave on 2nd chorus!)
    step_s = beat_s * 0.5
    n_steps = int(math.ceil(duration_s / step_s))
    lead = np.zeros((n, 2), dtype=np.float64)

    for si in range(n_steps):
        m_note = melody_steps[si % len(melody_steps)]
        if m_note == 0:
            continue
        i0 = int(round(si * step_s * SR))
        if i0 >= n:
            break
        # Second 8-bar cycle shifts up +12st bell shimmer subtly on selected phrases
        cycle = si // len(melody_steps)
        oct_up = 12 if (cycle == 1 and (si % 16) >= 8) else 0
        f = midi_to_hz(m_note + oct_up)
        mlen = min(n - i0, int(round(step_s * 2.1 * SR)))
        tm = np.arange(mlen, dtype=np.float64) / SR
        vib = 1.0 + 0.004 * np.sin(2.0 * math.pi * 5.2 * tm) * np.minimum(1.0, tm / 0.18)
        ph = 2.0 * math.pi * f * np.cumsum(vib) / SR
        # Warm soft-clipped 8-bit pulse + triangle blend (nostalgic GameBoy/NES warmth, never harsh)
        sq = np.tanh(2.2 * np.sin(ph)) * 0.45 + np.sin(ph) * 0.55
        env = np.minimum(1.0, tm / 0.012) * np.exp(-tm / 0.58)
        sig = sq * env * (0.115 if oct_up == 0 else 0.085)
        pan = 0.45 + 0.14 * math.sin(si * 0.5)
        lead[i0 : i0 + mlen, 0] += sig * (1.0 - pan)
        lead[i0 : i0 + mlen, 1] += sig * pan

    # Stereo ping-pong delay on chiptune lead
    d1 = int(round(beat_s * 0.75 * SR))
    d2 = int(round(beat_s * 1.50 * SR))
    lead_fx = lead.copy()
    if d1 < n:
        lead_fx[d1:, 0] += lead[:-d1, 1] * 0.32
        lead_fx[d1:, 1] += lead[:-d1, 0] * 0.32
    if d2 < n:
        lead_fx[d2:, 0] += lead[:-d2, 0] * 0.16
        lead_fx[d2:, 1] += lead[:-d2, 1] * 0.16
    buf += lead_fx

    # 3. Gentle Lo-Fi 8-Bit Drum Groove (enters cleanly at bar 2!)
    k_len = int(0.18 * SR)
    tk = np.arange(k_len, dtype=np.float64) / SR
    kick = np.sin(2.0 * math.pi * np.cumsum(46.0 + 115.0 * np.exp(-tk / 0.028)) / SR) * np.exp(-tk / 0.075) * 0.24

    s_len = int(0.14 * SR)
    ts = np.arange(s_len, dtype=np.float64) / SR
    snare = (rng.standard_normal(s_len) * 0.55 + np.sin(2.0 * math.pi * 195.0 * ts) * 0.45) * np.exp(-ts / 0.042) * 0.12

    h_len = int(0.045 * SR)
    th = np.arange(h_len, dtype=np.float64) / SR
    hat = rng.standard_normal(h_len) * np.exp(-th / 0.012) * 0.045

    for bi in range(2, n_bars):
        t_bar = bi * bar_s
        for sub in range(8):
            i0 = int(round((t_bar + sub * beat_s * 0.5) * SR))
            if i0 >= n:
                break
            # Kick on 0, 5; Snare on 2, 6; Soft hat on every eighth
            if sub in (0, 5):
                e = min(n, i0 + k_len)
                buf[i0:e, 0] += kick[: e - i0]
                buf[i0:e, 1] += kick[: e - i0]
            if sub in (2, 6):
                e = min(n, i0 + s_len)
                buf[i0:e, 0] += snare[: e - i0]
                buf[i0:e, 1] += snare[: e - i0]
            e_h = min(n, i0 + h_len)
            buf[i0:e_h, 0] += hat[: e_h - i0] * 0.85
            buf[i0:e_h, 1] += hat[: e_h - i0] * 1.15

    # Warm studio reverb + gentle low-pass polish
    rev = np.zeros_like(buf)
    for dt_r, g in ((0.067, 0.18), (0.149, 0.13), (0.293, 0.09)):
        sh = int(round(dt_r * SR))
        if sh < n:
            rev[sh:, 0] += buf[:-sh, 1] * g
            rev[sh:, 1] += buf[:-sh, 0] * g
    mix = buf * 0.84 + rev * 0.36

    sos_hp = butter(2, 30.0 / (0.5 * SR), btype="high", output="sos")
    sos_lp = butter(2, 9500.0 / (0.5 * SR), btype="low", output="sos")
    for ch in (0, 1):
        mix[:, ch] = sosfiltfilt(sos_lp, sosfiltfilt(sos_hp, mix[:, ch]))

    # Smooth fade-in/out
    fi = min(n, int(0.4 * SR))
    fo = min(n, int(2.2 * SR))
    mix[:fi] *= np.linspace(0.0, 1.0, fi)[:, None]
    mix[-fo:] *= np.linspace(1.0, 0.0, fo)[:, None]

    # Normalize cleanly to -15.5 dBFS RMS
    cur_rms = float(np.sqrt(np.mean(mix * mix)) + 1e-12)
    mix *= (10.0 ** (-15.5 / 20.0)) / cur_rms
    peak_lim = 10.0 ** (-1.5 / 20.0)
    if float(np.max(np.abs(mix))) > peak_lim:
        mix = peak_lim * np.tanh(mix / peak_lim)

    final_rms = 20.0 * math.log10(float(np.sqrt(np.mean(mix * mix)) + 1e-12))
    final_peak = 20.0 * math.log10(float(np.max(np.abs(mix)) + 1e-12))

    pcm = np.clip(mix * 32767.0, -32768, 32767).astype(np.int16)
    Path(out_wav).parent.mkdir(parents=True, exist_ok=True)
    with wave.open(out_wav, "wb") as wf:
        wf.setnchannels(2)
        wf.setsampwidth(2)
        wf.setframerate(SR)
        wf.writeframes(pcm.tobytes())

    return {"rms_db": round(final_rms, 2), "peak_db": round(final_peak, 2)}


def prepare_external_audio(src_audio: str, duration_s: float, out_wav: str) -> Dict[str, float]:
    """Decode any user-supplied MP3/WAV song to 44.1kHz stereo WAV, peak-safe normalized to ~-14 dBFS."""
    Path(out_wav).parent.mkdir(parents=True, exist_ok=True)
    raw = subprocess.check_output(
        [
            "ffmpeg", "-v", "error", "-i", src_audio,
            "-t", f"{duration_s:.3f}", "-ar", str(SR), "-ac", "2",
            "-af", f"afade=t=in:st=0:d=0.25,afade=t=out:st={max(0.0, duration_s-1.2):.2f}:d=1.2",
            "-f", "f32le", "-",
        ]
    )
    mix = np.frombuffer(raw, dtype=np.float32).reshape(-1, 2).astype(np.float64)
    target_samples = round(duration_s * SR)
    missing = target_samples - len(mix)
    if not len(mix) or missing > round(0.02 * SR):
        raise ValueError(
            f"Custom audio is {len(mix) / SR:.3f}s, shorter than the "
            f"{duration_s:.3f}s storyboard. Use a longer track or adjust scene timings."
        )
    if missing > 0:
        mix = np.pad(mix, ((0, missing), (0, 0)))
    cur_rms = float(np.sqrt(np.mean(mix * mix)) + 1e-12)
    target_rms = 10.0 ** (-14.5 / 20.0)
    mix *= target_rms / cur_rms
    peak_lim = 10.0 ** (-1.5 / 20.0)
    if float(np.max(np.abs(mix))) > peak_lim:
        mix = peak_lim * np.tanh(mix / peak_lim)
    rms = 20.0 * math.log10(float(np.sqrt(np.mean(mix * mix)) + 1e-12))
    peak = 20.0 * math.log10(float(np.max(np.abs(mix)) + 1e-12))
    pcm = np.clip(mix * 32767.0, -32768, 32767).astype(np.int16)
    with wave.open(out_wav, "wb") as wf:
        wf.setnchannels(2)
        wf.setsampwidth(2)
        wf.setframerate(SR)
        wf.writeframes(pcm.tobytes())
    return {"rms_db": round(rms, 2), "peak_db": round(peak, 2)}
