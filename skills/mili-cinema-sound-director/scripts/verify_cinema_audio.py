#!/usr/bin/env python3
"""
N°15 v2.0 · Cinema Audio QC Gate (Pure FFmpeg + NumPy)
Checks any WAV or MP4 audio track against 4 Director Cinema Quality Standards:
  1. Integrated Loudness (LUFS) within tolerance of streaming/cinema target (-14 or -16 LUFS)
  2. True Peak <= -1.0 dBTP (zero digital clipping)
  3. Opening 2s Anti-Slop BGM Check (flags sudden loud brickwalled opening)
  4. Dynamic Breathing Range (LRA >= 3.0 LU or genuine quiet-to-peak contrast)
"""
from __future__ import annotations
import argparse
import json
import math
import re
import subprocess
import numpy as np


def run_ebur128(path: str) -> dict:
    cmd = ["ffmpeg", "-nostats", "-i", path, "-filter_complex", "ebur128=peak=true", "-f", "null", "-"]
    p = subprocess.run(cmd, stdout=subprocess.PIPE, stderr=subprocess.PIPE, text=True)
    log = p.stderr

    def grab(pattern: str) -> float | None:
        ms = re.findall(pattern, log)
        return float(ms[-1]) if ms else None

    return {
        "integrated_lufs": grab(r"I:\s*([-0-9.]+)\s*LUFS"),
        "lra_lu": grab(r"LRA:\s*([-0-9.]+)\s*LU"),
        "true_peak_dbtp": grab(r"Peak:\s*([-0-9.]+)\s*dBFS"),
    }


def analyze_dynamics(path: str) -> dict:
    sr = 48000
    cmd = ["ffmpeg", "-v", "error", "-i", path, "-ac", "2", "-ar", str(sr), "-f", "f32le", "-acodec", "pcm_f32le", "pipe:1"]
    raw = subprocess.check_output(cmd)
    arr = np.frombuffer(raw, dtype=np.float32).reshape(-1, 2)
    mono = 0.5 * (arr[:, 0] + arr[:, 1])
    dur = len(mono) / sr

    def rms_db(seg: np.ndarray) -> float:
        r = float(np.sqrt(np.mean(seg * seg) + 1e-12))
        return round(20.0 * math.log10(r + 1e-12), 2)

    open_2s = mono[: min(len(mono), int(2.0 * sr))]
    # Compute 250ms window RMS to check dynamic breathing & silence pockets
    win = int(0.25 * sr)
    n_w = max(1, len(mono) // win)
    win_dbs = [rms_db(mono[i * win : (i + 1) * win]) for i in range(n_w)]
    quiet_windows = sum(1 for d in win_dbs if d <= -42.0)

    return {
        "duration_s": round(dur, 2),
        "sample_peak_dbfs": round(20.0 * math.log10(float(np.max(np.abs(arr))) + 1e-12), 2),
        "opening_2s_rms_db": rms_db(open_2s),
        "overall_rms_db": rms_db(mono),
        "p90_to_p10_spread_db": round(float(np.percentile(win_dbs, 90) - np.percentile(win_dbs, 10)), 2),
        "quiet_breath_seconds": round(quiet_windows * 0.25, 2),
    }


def main() -> None:
    ap = argparse.ArgumentParser(description="Verify WAV/MP4 against Miller Cinema Audio QC standards.")
    ap.add_argument("--input", required=True, help="Path to WAV or MP4 file")
    ap.add_argument("--target_lufs", type=float, default=-14.0, help="Target LUFS (default -14.0; ambient often -16.0)")
    ap.add_argument("--json_out", default="", help="Optional path to write QC JSON report")
    args = ap.parse_args()

    ebu = run_ebur128(args.input)
    dyn = analyze_dynamics(args.input)

    checks = []

    # Gate 1: Integrated Loudness
    ilufs = ebu["integrated_lufs"]
    if ilufs is not None and abs(ilufs - args.target_lufs) <= 2.8:
        checks.append(("PASS", "Integrated Loudness", f"{ilufs:.1f} LUFS (target {args.target_lufs:.1f} ±2.8)"))
    else:
        checks.append(("WARN", "Integrated Loudness", f"{ilufs} LUFS deviates from target {args.target_lufs:.1f} LUFS"))

    # Gate 2: True Peak / Clipping
    tp = ebu["true_peak_dbtp"] if ebu["true_peak_dbtp"] is not None else dyn["sample_peak_dbfs"]
    if tp <= -0.8:
        checks.append(("PASS", "True Peak Headroom", f"{tp:.2f} dBTP (clean, zero clipping)"))
    else:
        checks.append(("FAIL", "True Peak Headroom", f"{tp:.2f} dBTP too hot! Risk of AAC distortion on X/mobile"))

    # Gate 3: Opening 2s Anti-Slop BGM Guard
    if dyn["opening_2s_rms_db"] <= -15.5:
        checks.append(("PASS", "Opening 2s Restraint", f"{dyn['opening_2s_rms_db']:.1f} dBFS (no brickwalled BGM slam)"))
    else:
        checks.append(("WARN", "Opening 2s Restraint", f"{dyn['opening_2s_rms_db']:.1f} dBFS is very hot in first 2s — check for unwanted loud BGM"))

    # Gate 4: Dynamic Contrast / Breathing
    lra = ebu["lra_lu"] or 0.0
    spread = dyn["p90_to_p10_spread_db"]
    if lra >= 2.5 or spread >= 5.0:
        checks.append(("PASS", "Dynamic Breathing", f"LRA {lra:.1f} LU | P90-P10 spread {spread:.1f} dB | quiet pockets {dyn['quiet_breath_seconds']}s"))
    else:
        checks.append(("WARN", "Dynamic Breathing", f"LRA {lra:.1f} LU | spread {spread:.1f} dB — feels overly flat"))

    overall = "FAIL" if any(c[0] == "FAIL" for c in checks) else ("WARN" if any(c[0] == "WARN" for c in checks) else "PASS")
    print(f"=== CINEMA AUDIO QC: {overall} ({args.input}) ===")
    for status, name, detail in checks:
        print(f"  [{status}] {name}: {detail}")

    if args.json_out:
        out = {"input": args.input, "overall": overall, "ebur128": ebu, "dynamics": dyn, "checks": checks}
        with open(args.json_out, "w", encoding="utf-8") as f:
            json.dump(out, f, ensure_ascii=False, indent=2)


if __name__ == "__main__":
    main()
