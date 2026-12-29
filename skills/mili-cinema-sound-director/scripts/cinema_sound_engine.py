#!/usr/bin/env python3
"""
N°15 v2.0 · Zero-Sample Cinema Sound Synthesis Engine (Pure Python NumPy + FFmpeg)
By Miller (@TuyetloanP81840 · miliagent.com/library/)

Zero external audio samples. Zero DAW. Zero Jianying timeline dragging.
Supports:
  1. JSON-Driven Parametric Sound Plan (--plan sound_plan.json):
     - 5 Physical Convolution Reverb Spaces:
       concrete_hall | interior_cabin | rainy_street | metal_chamber | open_valley
     - 7 Pure-Math Zero-Sample Acoustic Event Types:
       room_tone | weather_bed (glass_rain / wind_howl / machine_hum) |
       foley_step | foley_mech (door_lock / glass_touch / heartbeat / metal_hit) |
       shepard_riser | hard_cut | sub_drop
  2. One-Command Built-in Cinema Presets (--preset concrete_rain | interstellar_blackhole)
  3. Optional Direct Video Mux (--mux input.mp4 --out_mp4 final.mp4) at -14/-16 LUFS 48kHz AAC.
"""
from __future__ import annotations
import argparse
import json
import math
import pathlib
import subprocess
import tempfile
import wave
import numpy as np

SR = 48000


def db_to_lin(db: float) -> float:
    return 10.0 ** (db / 20.0)


def pink_noise(n: int, rng: np.random.Generator) -> np.ndarray:
    white = rng.standard_normal(n)
    spec = np.fft.rfft(white)
    freqs = np.fft.rfftfreq(n, d=1.0 / SR)
    scale = 1.0 / np.maximum(freqs, 18.0) ** 0.56
    scale[0] = 0.0
    out = np.fft.irfft(spec * scale, n=n)
    return out / (np.max(np.abs(out)) + 1e-9)


def fft_bandpass(sig: np.ndarray, lo: float | None = None, hi: float | None = None, order: float = 2.0) -> np.ndarray:
    n = len(sig)
    spec = np.fft.rfft(sig)
    freqs = np.fft.rfftfreq(n, d=1.0 / SR)
    mask = np.ones_like(freqs)
    if lo is not None and lo > 0:
        mask *= 1.0 / np.sqrt(1.0 + (lo / np.maximum(freqs, 1e-4)) ** (2.0 * order))
        mask[0] = 0.0
    if hi is not None and hi > 0:
        mask *= 1.0 / np.sqrt(1.0 + (freqs / hi) ** (2.0 * order))
    return np.fft.irfft(spec * mask, n=n)


def fft_convolve(sig: np.ndarray, ir: np.ndarray) -> np.ndarray:
    n = len(sig) + len(ir) - 1
    nfft = 1 << (n - 1).bit_length()
    out = np.fft.irfft(np.fft.rfft(sig, nfft) * np.fft.rfft(ir, nfft), n=nfft)
    return out[: len(sig)]


def make_space_ir(space: str, seed: int = 42) -> tuple[np.ndarray, np.ndarray]:
    """Synthesize physically grounded stereo impulse responses for 5 cinema architectural spaces."""
    rng = np.random.default_rng(seed)
    cfg = {
        "concrete_hall":  (2.50, 2.2, 5200.0, [(0.011, 0.34), (0.023, 0.25), (0.041, 0.19), (0.068, 0.13), (0.109, 0.09)]),
        "interior_cabin": (0.55, 0.48, 2800.0, [(0.006, 0.30), (0.013, 0.20), (0.022, 0.12)]),
        "rainy_street":   (1.35, 1.15, 6500.0, [(0.018, 0.22), (0.047, 0.17), (0.092, 0.11)]),
        "metal_chamber":  (1.90, 1.65, 7200.0, [(0.008, 0.38), (0.019, 0.30), (0.037, 0.22), (0.061, 0.16)]),
        "open_valley":    (3.20, 2.80, 2400.0, [(0.085, 0.18), (0.190, 0.13), (0.340, 0.08)]),
    }.get(space, (2.50, 2.2, 5200.0, [(0.011, 0.34), (0.023, 0.25), (0.041, 0.19)]))

    dur, rt60, hi_cut, early = cfg
    n = int(dur * SR)
    t = np.arange(n) / SR
    ir_l = np.zeros(n)
    ir_r = np.zeros(n)
    ir_l[0] = 1.0
    ir_r[0] = 1.0

    for idx, (dt, amp) in enumerate(early):
        p = int(dt * SR)
        if p + 6 < n:
            ir_l[p] += amp * (1.0 if idx % 2 == 0 else 0.72)
            ir_r[p + 4] += amp * (0.72 if idx % 2 == 0 else 1.0)

    tail_l = rng.standard_normal(n) * np.exp(-6.9 * t / rt60)
    tail_r = rng.standard_normal(n) * np.exp(-6.9 * t / (rt60 * 1.04))
    if space == "metal_chamber":
        # Subtle metallic modal sheen
        for f0, a in [(312.0, 0.08), (587.0, 0.05), (945.0, 0.03)]:
            tail_l += a * np.sin(2.0 * np.pi * f0 * t) * np.exp(-4.5 * t)
            tail_r += a * np.sin(2.0 * np.pi * (f0 + 1.4) * t) * np.exp(-4.5 * t)

    tail_l = fft_bandpass(tail_l, lo=65.0, hi=hi_cut, order=1.5)
    tail_r = fft_bandpass(tail_r, lo=65.0, hi=hi_cut, order=1.5)
    ir_l += 0.22 * tail_l / (np.max(np.abs(tail_l)) + 1e-9)
    ir_r += 0.22 * tail_r / (np.max(np.abs(tail_r)) + 1e-9)

    norm = max(np.sqrt(np.sum(ir_l ** 2)), np.sqrt(np.sum(ir_r ** 2))) + 1e-9
    return ir_l / norm, ir_r / norm


def pan_gains(pan: float) -> tuple[float, float]:
    """Equal-power stereo pan: pan in [-1.0 (left), +1.0 (right)]."""
    ang = (np.clip(pan, -1.0, 1.0) + 1.0) * 0.25 * math.pi
    return math.cos(ang), math.sin(ang)


def add_event(buf_l: np.ndarray, buf_r: np.ndarray, mono_sig: np.ndarray, start_s: float, pan: float, gain_db: float) -> None:
    s0 = max(0, int(start_s * SR))
    if s0 >= len(buf_l):
        return
    ln = min(len(mono_sig), len(buf_l) - s0)
    gl, gr = pan_gains(pan)
    g = db_to_lin(gain_db)
    buf_l[s0 : s0 + ln] += mono_sig[:ln] * (g * gl)
    buf_r[s0 : s0 + ln] += mono_sig[:ln] * (g * gr)


def synth_foley_step(rng: np.random.Generator, heel: bool = True) -> np.ndarray:
    """Rock-solid 2-stage cinema footstep on polished stone/concrete (crisp heel strike + forefoot sole tap, zero hollow boom)."""
    n = int(0.28 * SR)
    t = np.arange(n) / SR
    p_var = float(rng.uniform(0.95, 1.06))

    # Stage 1 (0ms): Rigid hard heel impact on stone (dense woody-stone modal body + sharp transient snap, ZERO booming sub-sine!)
    snap = fft_bandpass(rng.standard_normal(n), lo=1750.0, hi=6800.0, order=2.0) * np.exp(-t * 210.0)
    # Dense stacked-leather / stone modal ring (decays super fast in 14-22ms -> solid "哒/咔" weight)
    modal = (
        0.55 * np.sin(2.0 * np.pi * (495.0 * p_var) * t + rng.uniform(0, 6.28)) * np.exp(-t * 115.0)
        + 0.65 * np.sin(2.0 * np.pi * (890.0 * p_var) * t + rng.uniform(0, 6.28)) * np.exp(-t * 145.0)
        + 0.45 * np.sin(2.0 * np.pi * (1520.0 * p_var) * t + rng.uniform(0, 6.28)) * np.exp(-t * 190.0)
    )
    stone_body = fft_bandpass(rng.standard_normal(n), lo=340.0, hi=1950.0, order=2.0) * np.exp(-t * 105.0)
    # Tight floor contact weight (145Hz tight thud, ultra-short 14ms decay -> firm not boomy)
    weight = np.sin(2.0 * np.pi * (155.0 * p_var) * t) * np.exp(-t * 125.0) * 0.24
    sig = 0.78 * snap + 0.58 * modal + 0.62 * stone_body + weight

    if heel:
        # Stage 2 (+95-115ms): Forefoot leather sole contact on polished wet stone ("嗒-哒" natural gait)
        dt2 = float(rng.uniform(0.092, 0.116))
        t2 = np.maximum(0.0, t - dt2)
        mask2 = (t >= dt2).astype(np.float64)
        sole_body = fft_bandpass(rng.standard_normal(n), lo=260.0, hi=1850.0, order=1.8) * np.exp(-t2 * 95.0) * mask2
        sole_modal = (
            0.38 * np.sin(2.0 * np.pi * (410.0 * p_var) * t2) * np.exp(-t2 * 105.0)
            + 0.30 * np.sin(2.0 * np.pi * (760.0 * p_var) * t2) * np.exp(-t2 * 135.0)
        ) * mask2
        wet_sheen = fft_bandpass(rng.standard_normal(n), lo=2400.0, hi=6400.0, order=1.8) * np.exp(-t2 * 145.0) * mask2 * 0.22
        sig += 0.46 * (0.65 * sole_body + 0.55 * sole_modal + wet_sheen)

    # Micro 0.6ms anti-click edge + high-pass 110Hz so zero muddy bass-drum boom
    edge = min(28, n)
    sig[:edge] *= np.linspace(0.0, 1.0, edge)
    sig = fft_bandpass(sig, lo=115.0, hi=8500.0, order=2.0)
    return sig / (np.max(np.abs(sig)) + 1e-9)


def synth_foley_mech(subtype: str, rng: np.random.Generator) -> np.ndarray:
    if subtype == "glass_touch":
        # Pure tactile fingertip press on thick cold laminated glass: damped 125Hz glass pane thud + soft organic fingertip contact, zero bell ping
        n = int(0.42 * SR)
        t = np.arange(n) / SR
        pane_thud = np.sin(2.0 * np.pi * (128.0 - 24.0 * t) * t) * np.exp(-t * 28.0) * 0.72
        finger_tap = fft_bandpass(rng.standard_normal(n), lo=380.0, hi=1850.0, order=2.0) * np.exp(-t * 95.0) * 0.55
        glass_body = fft_bandpass(rng.standard_normal(n), lo=140.0, hi=460.0, order=2.0) * np.exp(-t * 38.0) * 0.42
        sig = pane_thud + finger_tap + glass_body
        return sig / (np.max(np.abs(sig)) + 1e-9)
    elif subtype == "heartbeat":
        n = int(0.60 * SR)
        t = np.arange(n) / SR
        lub = np.sin(2.0 * np.pi * 54.0 * t) * np.exp(-t * 18.0)
        dub_t = np.maximum(0.0, t - 0.19)
        dub = np.sin(2.0 * np.pi * 46.0 * dub_t) * np.exp(-dub_t * 22.0) * (t >= 0.19)
        sig = lub + 0.72 * dub
        return sig / (np.max(np.abs(sig)) + 1e-9)
    elif subtype == "metal_hit":
        n = int(0.75 * SR)
        t = np.arange(n) / SR
        noise = fft_bandpass(rng.standard_normal(n), lo=350.0, hi=4800.0, order=1.5) * np.exp(-t * 18.0)
        thump = np.sin(2.0 * np.pi * 88.0 * t) * np.exp(-t * 14.0)
        sig = 0.75 * thump + 0.55 * noise
        return sig / (np.max(np.abs(sig)) + 1e-9)
    else:
        # Default: damped heavy steel door_lock (zero bell-ring!)
        n = int(0.55 * SR)
        t = np.arange(n) / SR
        c1 = fft_bandpass(rng.standard_normal(n), lo=600.0, hi=3200.0, order=2.0) * np.exp(-t * 95.0)
        t2 = np.maximum(0.0, t - 0.085)
        c2 = fft_bandpass(rng.standard_normal(n), lo=320.0, hi=2100.0, order=2.0) * np.exp(-t2 * 70.0) * (t >= 0.085)
        thump = (
            np.sin(2.0 * np.pi * 165.0 * t) * np.exp(-t * 36.0)
            + 0.75 * np.sin(2.0 * np.pi * 115.0 * t2) * np.exp(-t2 * 28.0) * (t >= 0.085)
        )
        sig = 0.52 * c1 + 0.65 * c2 + 0.50 * thump
        return sig / (np.max(np.abs(sig)) + 1e-9)


def synth_from_plan(plan: dict) -> tuple[np.ndarray, float]:
    dur = float(plan.get("duration", 10.0))
    target_lufs = float(plan.get("target_lufs", -16.0))
    space = str(plan.get("room_space", "concrete_hall"))
    n = int(dur * SR)
    rng = np.random.default_rng(int(plan.get("seed", 2026)))

    bed_l = np.zeros(n, dtype=np.float64)
    bed_r = np.zeros(n, dtype=np.float64)
    dry_l = np.zeros(n, dtype=np.float64)
    dry_r = np.zeros(n, dtype=np.float64)
    post_cuts = []

    for ev in plan.get("events", []):
        etype = ev.get("type", "")
        s = float(ev.get("start", ev.get("time", 0.0)))
        e = float(ev.get("end", dur))
        s0 = max(0, int(s * SR))
        e0 = min(n, int(e * SR))
        ln = max(0, e0 - s0)
        pan = float(ev.get("pan", 0.0))
        gain_db = float(ev.get("gain_db", -20.0))

        if etype == "room_tone" and ln > 0:
            t = np.arange(ln) / SR
            f0 = float(ev.get("freq_hz", 40.0))
            air = fft_bandpass(pink_noise(ln, rng), lo=24.0, hi=115.0, order=2.0)
            hum = 0.35 * np.sin(2.0 * np.pi * f0 * t) * (1.0 + 0.14 * np.sin(2.0 * np.pi * 0.18 * t))
            sig = (air + hum) / (np.max(np.abs(air + hum)) + 1e-9)
            f_seg = min(int(0.04 * SR), ln // 4)
            if f_seg > 1:
                sig[:f_seg] *= np.linspace(0.0, 1.0, f_seg)
                sig[-f_seg:] *= np.linspace(1.0, 0.0, f_seg)
            g = db_to_lin(gain_db)
            bed_l[s0:e0] += sig * g
            bed_r[s0:e0] += np.roll(sig, 11) * g

        elif etype == "weather_bed" and ln > 0:
            sub = str(ev.get("subtype", "glass_rain"))
            t = np.arange(ln) / SR
            g = db_to_lin(gain_db)
            gl, gr = pan_gains(pan)
            if sub == "wind_howl":
                w1 = fft_bandpass(pink_noise(ln, rng), lo=120.0, hi=520.0, order=2.2)
                w2 = fft_bandpass(pink_noise(ln, rng), lo=260.0, hi=880.0, order=2.2)
                mod = 0.55 + 0.45 * np.sin(2.0 * np.pi * 0.19 * t + 0.4)
                bed_l[s0:e0] += (w1 * mod) * (g * gl)
                bed_r[s0:e0] += (w2 * mod) * (g * gr)
            elif sub == "machine_hum":
                f_base = float(ev.get("freq_hz", 60.0))
                mh = 0.55 * np.sin(2.0 * np.pi * f_base * t) + 0.25 * np.sin(2.0 * np.pi * (f_base * 2.0) * t)
                mh += 0.25 * fft_bandpass(pink_noise(ln, rng), lo=80.0, hi=360.0, order=2.0)
                mh /= np.max(np.abs(mh)) + 1e-9
                bed_l[s0:e0] += mh * (g * gl)
                bed_r[s0:e0] += mh * (g * gr)
            else:
                # 15mm laminated glass rain (muffled indoor acoustics, directional pan!)
                r_l = fft_bandpass(pink_noise(ln, rng), lo=220.0, hi=2600.0, order=2.0)
                r_r = fft_bandpass(pink_noise(ln, rng), lo=320.0, hi=3900.0, order=1.8)
                sw = 0.88 + 0.12 * np.sin(2.0 * np.pi * 0.23 * t)
                # Sparse micro-raindrop glass patters
                n_drops = max(8, int(ln / SR * 22))
                for _ in range(n_drops):
                    p = int(rng.integers(0, max(1, ln - 400)))
                    dt = np.arange(400) / SR
                    df = float(rng.uniform(1350.0, 2900.0))
                    drop = np.sin(2.0 * np.pi * df * dt) * np.exp(-dt * 120.0) * float(rng.uniform(0.05, 0.16))
                    r_r[p : p + 400] += drop
                    r_l[p : p + 400] += drop * 0.35
                r_l = r_l * sw
                r_r = r_r * sw
                f_seg = min(int(0.05 * SR), ln // 4)
                if f_seg > 1:
                    fi = np.linspace(0.0, 1.0, f_seg)
                    fo = np.linspace(1.0, 0.0, f_seg)
                    r_l[:f_seg] *= fi; r_r[:f_seg] *= fi
                    r_l[-f_seg:] *= fo; r_r[-f_seg:] *= fo
                bed_l[s0:e0] += r_l * (g * (0.65 + 0.35 * gl))
                bed_r[s0:e0] += r_r * (g * (0.65 + 0.35 * gr))

        elif etype == "foley_step":
            step = synth_foley_step(rng, heel=bool(ev.get("heel", True)))
            add_event(dry_l, dry_r, step, s, pan, gain_db)

        elif etype == "foley_mech":
            mech = synth_foley_mech(str(ev.get("subtype", "door_lock")), rng)
            add_event(dry_l, dry_r, mech, s, pan, gain_db)

        elif etype == "shepard_riser" and ln > 0:
            t = np.arange(ln) / SR
            prog = t / max(0.1, ln / SR)
            # Binaural infrasound + 8-octave continuous Shepard Tone
            g = db_to_lin(gain_db)
            sub_l = 0.45 * np.sin(2.0 * np.pi * 42.0 * t) + 0.20 * np.sin(2.0 * np.pi * 58.0 * t)
            sub_r = 0.45 * np.sin(2.0 * np.pi * 43.15 * t) + 0.20 * np.sin(2.0 * np.pi * 58.65 * t)
            shep = np.zeros(ln)
            for k in range(8):
                x = (k + 0.55 * prog) % 8.0
                env = np.exp(-0.5 * ((x - 4.0) / 1.55) ** 2)
                freq = 32.0 * (2.0 ** x)
                phase = np.cumsum(2.0 * np.pi * freq / SR)
                shep += env * np.sin(phase)
            shep /= np.max(np.abs(shep)) + 1e-9
            rise_env = 0.25 + 0.75 * (prog ** 1.45)
            bed_l[s0:e0] += (sub_l + 0.55 * shep * rise_env) * g
            bed_r[s0:e0] += (sub_r + 0.55 * np.roll(shep, 7) * rise_env) * g

        elif etype == "sub_drop" and ln > 0:
            t = np.arange(ln) / SR
            dur_d = ln / SR
            f_start = float(ev.get("freq_start", 96.0))
            f_end = float(ev.get("freq_end", 27.0))
            f_inst = f_start * ((f_end / f_start) ** (t / max(0.2, dur_d)))
            ph = np.cumsum(2.0 * np.pi * f_inst / SR)
            drop = np.sin(ph) * np.exp(-t * 1.1)
            punch = fft_bandpass(rng.standard_normal(ln), lo=55.0, hi=260.0, order=2.0) * np.exp(-t * 14.0)
            shimmer = 0.08 * (np.sin(2.0 * np.pi * 528.0 * t) + 0.6 * np.sin(2.0 * np.pi * 792.0 * t)) * np.exp(-t * 1.4)
            sig = drop + 0.45 * punch + shimmer
            sig /= np.max(np.abs(sig)) + 1e-9
            g = db_to_lin(gain_db)
            bed_l[s0:e0] += sig * g
            bed_r[s0:e0] += (drop + 0.45 * punch + shimmer * 0.92) / (np.max(np.abs(drop + 0.45 * punch + shimmer)) + 1e-9) * g

        elif etype == "hard_cut" and ln > 0:
            post_cuts.append((s0, e0, float(ev.get("fade_ms", 45.0))))

    # Convolve ALL dry foley into the unified physical room space!
    ir_l, ir_r = make_space_ir(space)
    wet_l = fft_convolve(dry_l, ir_l)
    wet_r = fft_convolve(dry_r, ir_r)
    wet_mix = float(plan.get("reverb_mix", 0.55))

    mix_l = bed_l + (1.0 - wet_mix * 0.4) * dry_l + wet_mix * wet_l
    mix_r = bed_r + (1.0 - wet_mix * 0.4) * dry_r + wet_mix * wet_r

    # Apply surgical hard_cut absolute vacuum silence pockets across ALL tracks
    for s0, e0, fade_ms in post_cuts:
        f = max(16, int(fade_ms / 1000.0 * SR))
        mask = np.ones(n, dtype=np.float64)
        mask[s0:e0] = 0.00025  # -72 dBFS absolute vacuum silence
        if s0 >= f:
            mask[s0 - f : s0] = np.linspace(1.0, 0.00025, f)
        if e0 + f <= n:
            mask[e0 : e0 + f] = np.linspace(0.00025, 1.0, f)
        mix_l *= mask
        mix_r *= mask

    # Gentle 60ms start/end fades
    ef = min(int(0.06 * SR), n // 8)
    fade_in = np.linspace(0.0, 1.0, ef)
    fade_out = np.linspace(1.0, 0.0, ef)
    mix_l[:ef] *= fade_in
    mix_r[:ef] *= fade_in
    mix_l[-ef:] *= fade_out
    mix_r[-ef:] *= fade_out

    stereo = np.stack([mix_l, mix_r], axis=1)
    peak = float(np.max(np.abs(stereo))) + 1e-12
    stereo = stereo / peak * 0.88
    return stereo, target_lufs


def preset_plan(name: str, duration: float, lufs: float) -> dict:
    if name == "interstellar_blackhole":
        cut_s = round(duration * 0.70, 2)
        cut_e = round(min(duration - 1.8, cut_s + 1.6), 2)
        return {
            "duration": duration,
            "target_lufs": lufs,
            "room_space": "metal_chamber",
            "events": [
                {"type": "room_tone", "start": 0.0, "end": cut_s, "freq_hz": 42.0, "gain_db": -16.0},
                {"type": "shepard_riser", "start": 1.2, "end": cut_s, "gain_db": -11.0},
                {"type": "foley_mech", "subtype": "heartbeat", "time": 2.5, "gain_db": -14.0},
                {"type": "foley_mech", "subtype": "heartbeat", "time": 3.75, "gain_db": -13.0},
                {"type": "foley_mech", "subtype": "heartbeat", "time": 5.0, "gain_db": -12.0},
                {"type": "foley_mech", "subtype": "heartbeat", "time": 6.25, "gain_db": -11.0},
                {"type": "foley_mech", "subtype": "heartbeat", "time": 7.5, "gain_db": -10.5},
                {"type": "foley_mech", "subtype": "heartbeat", "time": 8.75, "gain_db": -10.0},
                {"type": "foley_mech", "subtype": "heartbeat", "time": 10.0, "gain_db": -9.5},
                {"type": "hard_cut", "start": cut_s, "end": cut_e, "fade_ms": 45.0},
                {"type": "sub_drop", "start": cut_e, "end": duration, "freq_start": 96.0, "freq_end": 27.0, "gain_db": -6.0},
            ],
        }
    else:
        return {
            "duration": duration,
            "target_lufs": lufs,
            "room_space": "concrete_hall",
            "events": [
                {"type": "room_tone", "start": 0.0, "end": duration, "freq_hz": 40.0, "gain_db": -26.0},
                {"type": "weather_bed", "subtype": "glass_rain", "start": 0.0, "end": duration, "pan": 0.45, "gain_db": -20.5},
                {"type": "foley_step", "time": 0.85, "pan": -0.25, "gain_db": -11.5},
                {"type": "foley_step", "time": 1.95, "pan": -0.10, "gain_db": -11.0},
                {"type": "foley_step", "time": 3.10, "pan": 0.05, "gain_db": -11.0},
                {"type": "foley_step", "time": 4.25, "pan": 0.20, "gain_db": -11.5},
                {"type": "foley_mech", "subtype": "glass_touch", "time": min(duration - 1.5, 6.20), "pan": 0.35, "gain_db": -12.0},
            ],
        }


def write_mastered_wav(stereo: np.ndarray, out_wav: str, lufs: float) -> None:
    pcm = np.clip(stereo * 32767.0, -32768, 32767).astype(np.int16)
    with tempfile.NamedTemporaryFile(suffix=".wav", delete=False) as tf:
        raw_path = tf.name
    with wave.open(raw_path, "wb") as wf:
        wf.setnchannels(2)
        wf.setsampwidth(2)
        wf.setframerate(SR)
        wf.writeframes(pcm.tobytes())
    subprocess.run(
        [
            "ffmpeg", "-y", "-v", "error", "-i", raw_path,
            "-af", f"highpass=f=24,loudnorm=I={lufs}:TP=-1.5:LRA=11",
            "-ar", str(SR), "-ac", "2", "-c:a", "pcm_s16le", out_wav,
        ],
        check=True,
    )
    pathlib.Path(raw_path).unlink(missing_ok=True)


def mux_into_video(video_in: str, wav_in: str, mp4_out: str, lufs: float) -> None:
    subprocess.run(
        [
            "ffmpeg", "-y", "-v", "error", "-i", video_in, "-i", wav_in,
            "-map", "0:v:0", "-map", "1:a:0",
            "-c:v", "copy",
            "-af", f"highpass=f=24,loudnorm=I={lufs}:TP=-1.5:LRA=11",
            "-c:a", "aac", "-b:a", "320k", "-ar", str(SR),
            "-movflags", "+faststart", "-shortest", mp4_out,
        ],
        check=True,
    )


def main() -> None:
    ap = argparse.ArgumentParser(description="N°15 v2.0 Zero-Sample Cinema Sound Synthesis Engine")
    ap.add_argument("--plan", default="", help="Path to JSON sound_plan file (recommended)")
    ap.add_argument("--preset", default="concrete_rain", choices=["concrete_rain", "interstellar_blackhole"], help="Built-in preset if --plan omitted")
    ap.add_argument("--duration", type=float, default=10.0, help="Preset duration in seconds")
    ap.add_argument("--lufs", type=float, default=-16.0, help="Target loudness LUFS (default -16 for ambient, -14 for dramatic)")
    ap.add_argument("--out", required=True, help="Output 48kHz stereo mastered WAV path")
    ap.add_argument("--mux", default="", help="Optional input MP4 to directly replace audio track")
    ap.add_argument("--out_mp4", default="", help="Optional output mastered MP4 path (requires --mux)")
    args = ap.parse_args()

    if args.plan:
        plan = json.loads(pathlib.Path(args.plan).read_text(encoding="utf-8"))
        stereo, lufs = synth_from_plan(plan)
    else:
        plan = preset_plan(args.preset, args.duration, args.lufs)
        stereo, lufs = synth_from_plan(plan)

    write_mastered_wav(stereo, args.out, lufs)
    print(f"RENDERED MASTER WAV: {args.out} ({len(stereo)/SR:.2f}s, space={plan.get('room_space')}, target={lufs} LUFS)")

    if args.mux and args.out_mp4:
        mux_into_video(args.mux, args.out, args.out_mp4, lufs)
        print(f"MUXED MASTER MP4   : {args.out_mp4}")


if __name__ == "__main__":
    main()
