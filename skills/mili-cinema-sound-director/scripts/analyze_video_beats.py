#!/usr/bin/env python3
"""
N°15 v2.0 · Cinema Video Beat & Cut Analyzer (Zero External API, Pure FFmpeg + NumPy)
Analyzes any local silent AI video (MP4) to extract:
  1. Exact duration, resolution, FPS
  2. Visual scene cuts (shot boundaries)
  3. Motion energy peaks (footsteps, turns, door movements, impacts)
  4. Stillness / breathing pause pockets (ideal for 1-2s cinema silence)
  5. A timestamped contact-sheet JPG (timecode_strip.jpg) so any AI or human director
     can visually align audio events to exact 0.1s video timestamps.
  6. A starter sound_plan.json template pre-populated with detected timestamps.
"""
from __future__ import annotations
import argparse
import json
import math
import pathlib
import subprocess
import numpy as np


def ffprobe_meta(video_path: str) -> dict:
    cmd = [
        "ffprobe", "-v", "error", "-select_streams", "v:0",
        "-show_entries", "stream=width,height,r_frame_rate,duration",
        "-show_entries", "format=duration",
        "-of", "json", video_path,
    ]
    out = subprocess.check_output(cmd, text=True)
    data = json.loads(out)
    st = data["streams"][0]
    dur = float(data["format"].get("duration") or st.get("duration") or 0.0)
    num, den = st["r_frame_rate"].split("/")
    fps = float(num) / max(1.0, float(den))
    return {
        "width": int(st["width"]),
        "height": int(st["height"]),
        "fps": round(fps, 3),
        "duration": round(dur, 3),
    }


def compute_motion_curve(video_path: str, sample_fps: float = 10.0) -> tuple[np.ndarray, np.ndarray]:
    """Decode scaled 160x90 grayscale frames at sample_fps and compute frame-to-frame luma diff."""
    w, h = 160, 90
    cmd = [
        "ffmpeg", "-v", "error", "-i", video_path,
        "-vf", f"fps={sample_fps},scale={w}:{h},format=gray",
        "-f", "rawvideo", "-pix_fmt", "gray", "pipe:1",
    ]
    raw = subprocess.check_output(cmd)
    n_frames = len(raw) // (w * h)
    if n_frames < 2:
        return np.array([0.0]), np.array([0.0])
    arr = np.frombuffer(raw[: n_frames * w * h], dtype=np.uint8).reshape(n_frames, h, w).astype(np.float32) / 255.0
    diff = np.mean(np.abs(np.diff(arr, axis=0)), axis=(1, 2))
    times = (np.arange(len(diff)) + 0.5) / sample_fps
    return times, diff


def detect_events(times: np.ndarray, diff: np.ndarray, duration: float) -> dict:
    if len(diff) < 3:
        return {"scene_cuts": [], "motion_peaks": [], "stillness_windows": []}
    med = float(np.median(diff)) + 1e-6
    std = float(np.std(diff)) + 1e-6

    # Scene cuts: sharp spikes (> max(0.18, med + 4*std))
    cut_thresh = max(0.18, med + 4.0 * std)
    cuts = []
    last_c = -1.0
    for t, v in zip(times, diff):
        if v >= cut_thresh and (t - last_c) >= 0.5:
            cuts.append(round(float(t), 2))
            last_c = float(t)

    # Motion peaks: local maxima above med + 0.8*std, spaced >= 0.7s
    peak_thresh = med + 0.75 * std
    peaks = []
    last_p = -1.0
    for i in range(1, len(diff) - 1):
        if diff[i] >= peak_thresh and diff[i] >= diff[i - 1] and diff[i] >= diff[i + 1]:
            t = float(times[i])
            if t - last_p >= 0.7:
                peaks.append({"time": round(t, 2), "intensity": round(float(diff[i] / (med + 1e-5)), 2)})
                last_p = t

    # Stillness windows: contiguous spans >= 0.9s where motion <= med * 0.85
    still_thresh = med * 0.88
    still = []
    in_seg = False
    seg_s = 0.0
    for t, v in zip(times, diff):
        if v <= still_thresh and not in_seg:
            in_seg = True
            seg_s = float(t)
        elif v > still_thresh and in_seg:
            in_seg = False
            if float(t) - seg_s >= 0.9:
                still.append({"start": round(seg_s, 2), "end": round(float(t), 2)})
    if in_seg and (duration - seg_s) >= 0.9:
        still.append({"start": round(seg_s, 2), "end": round(duration, 2)})

    return {
        "scene_cuts": cuts,
        "motion_peaks": peaks[:12],
        "stillness_windows": still[:6],
    }


def make_timecode_strip(video_path: str, duration: float, out_jpg: pathlib.Path, n_tiles: int = 8) -> None:
    """Extract n_tiles evenly spaced frames with crisp exact second markers (e.g. 00.0s .. 10.0s)."""
    cols = 4
    rows = math.ceil(n_tiles / cols)
    step = max(0.2, duration / max(1, n_tiles))
    # Use drawtext if available, else clean tile strip
    vf = (
        f"fps=1/{step:.4f},scale=640:360,"
        f"drawbox=x=12:y=12:w=132:h=38:color=black@0.72:t=fill,"
        f"drawtext=text='%{{pts\\:hms}}':x=22:y=20:fontsize=20:fontcolor=white,"
        f"tile={cols}x{rows}"
    )
    cmd = ["ffmpeg", "-y", "-v", "error", "-i", video_path, "-vf", vf, "-frames:v", "1", str(out_jpg)]
    res = subprocess.run(cmd, capture_output=True)
    if res.returncode != 0:
        # Fallback if ffmpeg lacks drawtext filter
        vf_fb = f"fps=1/{step:.4f},scale=640:360,tile={cols}x{rows}"
        subprocess.run(["ffmpeg", "-y", "-v", "error", "-i", video_path, "-vf", vf_fb, "-frames:v", "1", str(out_jpg)], check=True)


def build_starter_plan(meta: dict, events: dict) -> dict:
    dur = meta["duration"]
    foley = []
    for i, pk in enumerate(events["motion_peaks"][:4]):
        foley.append({
            "type": "foley_step",
            "time": pk["time"],
            "gain_db": -13.0,
            "pan": 0.0,
            "note": f"Auto-detected motion peak #{i+1} — inspect timecode_strip.jpg and refine sound type",
        })
    return {
        "duration": dur,
        "target_lufs": -16.0,
        "room_space": "concrete_hall",
        "events": [
            {"type": "room_tone", "start": 0.0, "end": dur, "freq_hz": 40.0, "gain_db": -28.0},
            {"type": "weather_bed", "subtype": "glass_rain", "start": 0.0, "end": dur, "pan": 0.35, "gain_db": -22.0},
            *foley,
        ],
    }


def main() -> None:
    ap = argparse.ArgumentParser(description="Analyze local MP4 video cuts, motion peaks & stillness pockets for cinema sound design.")
    ap.add_argument("--video", required=True, help="Path to local input MP4 video")
    ap.add_argument("--out_dir", required=True, help="Directory to save beat_report.json, starter_sound_plan.json & timecode_strip.jpg")
    ap.add_argument("--tiles", type=int, default=8, help="Number of frames on the timecode inspection strip (default 8)")
    args = ap.parse_args()

    out_dir = pathlib.Path(args.out_dir)
    out_dir.mkdir(parents=True, exist_ok=True)

    meta = ffprobe_meta(args.video)
    times, diff = compute_motion_curve(args.video, sample_fps=10.0)
    events = detect_events(times, diff, meta["duration"])

    strip_path = out_dir / "timecode_strip.jpg"
    make_timecode_strip(args.video, meta["duration"], strip_path, n_tiles=args.tiles)

    report = {
        "video": str(pathlib.Path(args.video).resolve()),
        "meta": meta,
        "detected": events,
        "timecode_strip": str(strip_path.resolve()),
    }
    (out_dir / "beat_report.json").write_text(json.dumps(report, ensure_ascii=False, indent=2), encoding="utf-8")
    starter = build_starter_plan(meta, events)
    (out_dir / "starter_sound_plan.json").write_text(json.dumps(starter, ensure_ascii=False, indent=2), encoding="utf-8")

    print(f"Analyzed {args.video}: {meta['width']}x{meta['height']} @ {meta['fps']}fps, {meta['duration']}s")
    print(f"  Scene cuts        : {events['scene_cuts']}")
    print(f"  Motion peaks (s)  : {[p['time'] for p in events['motion_peaks']]}")
    print(f"  Stillness windows : {events['stillness_windows']}")
    print(f"  Contact strip     : {strip_path}")
    print(f"  Starter JSON plan : {out_dir / 'starter_sound_plan.json'}")


if __name__ == "__main__":
    main()
