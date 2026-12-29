#!/usr/bin/env python3
"""
N°16｜AI 科幻大片制片与 4K 终剪 Skill
脚本 1：逐镜像素级黑边体检 + 满屏 16:9 裁切 + 统一荒漠 BT.709 电影调色

用法示例：
  # 仅扫描黑边体检（输出每个镜头的上下黑边像素与报告 JSON）
  python3 audit_blackbars_and_grade.py --input-dir ./raw_shots --audit-only

  # 自动裁掉隐形黑边 + 统一荒漠沙金 BT.709 调色并输出 4K 16:9 满屏素材
  python3 audit_blackbars_and_grade.py --input-dir ./raw_shots --output-dir ./graded_4k --grade desert-dune
"""
from __future__ import annotations

import argparse
import json
import pathlib
import subprocess
import sys
from typing import Dict, List, Optional, Tuple


VIDEO_EXTS = {".mp4", ".mov", ".mkv", ".m4v"}


def ffprobe_stream(video: pathlib.Path) -> Dict:
    cmd = [
        "ffprobe",
        "-v", "error",
        "-select_streams", "v:0",
        "-show_entries", "stream=width,height,r_frame_rate,duration",
        "-of", "json",
        str(video),
    ]
    out = subprocess.check_output(cmd, text=True)
    data = json.loads(out)
    streams = data.get("streams", [])
    if not streams:
        raise RuntimeError(f"No video stream found in {video}")
    return streams[0]


def detect_letterbox_pixels(video: pathlib.Path, luma_threshold: int = 14) -> Tuple[int, int, int, int]:
    """
    从视频中段抽取 3 帧原始灰度像素，逐行检测顶部与底部连续纯黑像素行数。
    返回 (width, height, top_black_px, bottom_black_px)。
    """
    info = ffprobe_stream(video)
    w = int(info["width"])
    h = int(info["height"])
    dur = float(info.get("duration") or 3.0)
    sample_ts = [max(0.2, dur * r) for r in (0.25, 0.5, 0.75)]

    top_counts: List[int] = []
    bot_counts: List[int] = []

    for ts in sample_ts:
        cmd = [
            "ffmpeg", "-v", "error",
            "-ss", f"{ts:.3f}",
            "-i", str(video),
            "-frames:v", "1",
            "-vf", "format=gray",
            "-f", "rawvideo",
            "-",
        ]
        raw = subprocess.check_output(cmd)
        if len(raw) < w * h:
            continue

        top_px = 0
        for y in range(h // 2):
            row = raw[y * w : (y + 1) * w]
            if sum(row) / w <= luma_threshold:
                top_px += 1
            else:
                break

        bot_px = 0
        for y in range(h - 1, h // 2, -1):
            row = raw[y * w : (y + 1) * w]
            if sum(row) / w <= luma_threshold:
                bot_px += 1
            else:
                break

        top_counts.append(top_px)
        bot_counts.append(bot_px)

    if not top_counts:
        return w, h, 0, 0
    # 取三帧最小值，防止暗场镜头误判为黑边
    return w, h, min(top_counts), min(bot_counts)


def build_grade_filter(grade: str) -> str:
    if grade == "desert-dune":
        # 《沙海纪元》荒漠沙金主调：轻微压暗高光过曝、提暖沙尘中调、稳固黑场、微胶片颗粒
        return (
            "eq=contrast=1.06:brightness=-0.015:saturation=1.04:gamma=0.98,"
            "colorbalance=rs=0.04:gs=0.01:bs=-0.05:rm=0.03:gm=0.005:bm=-0.04:rh=0.02:gh=0.005:bh=-0.02,"
            "noise=alls=4:allf=t+u"
        )
    if grade == "neutral-cinema":
        return "eq=contrast=1.04:saturation=1.02,noise=alls=3:allf=t+u"
    return ""


def process_shot(
    video: pathlib.Path,
    out_path: pathlib.Path,
    w: int,
    h: int,
    top_px: int,
    bot_px: int,
    target_w: int,
    target_h: int,
    grade: str,
    crf: int,
) -> None:
    filters: List[str] = []

    if top_px >= 6 or bot_px >= 6:
        # 裁掉黑边后，再按 16:9 居中裁切确保零变形满屏
        safe_top = top_px + 2 if top_px >= 6 else 0
        safe_bot = bot_px + 2 if bot_px >= 6 else 0
        eff_h = max(64, h - safe_top - safe_bot)
        # 确保裁切宽满足 16:9 比例
        eff_w = min(w, int(round(eff_h * 16 / 9)))
        eff_w -= eff_w % 2
        eff_h -= eff_h % 2
        x0 = (w - eff_w) // 2
        filters.append(f"crop={eff_w}:{eff_h}:{x0}:{safe_top}")

    filters.append(f"scale={target_w}:{target_h}:flags=lanczos")
    filters.append("setsar=1")

    g = build_grade_filter(grade)
    if g:
        filters.append(g)

    filters.append("format=yuv420p")
    vf = ",".join(filters)

    cmd = [
        "ffmpeg", "-y", "-v", "error",
        "-i", str(video),
        "-vf", vf,
        "-c:v", "libx264",
        "-preset", "slow",
        "-crf", str(crf),
        "-pix_fmt", "yuv420p",
        "-colorspace", "bt709",
        "-color_primaries", "bt709",
        "-color_trc", "bt709",
        "-c:a", "aac", "-b:a", "256k", "-ar", "48000",
        "-movflags", "+faststart",
        str(out_path),
    ]
    subprocess.run(cmd, check=True)


def main() -> int:
    parser = argparse.ArgumentParser(
        description="N°16 逐镜像素黑边体检与统一荒漠 BT.709 满屏调色脚本"
    )
    parser.add_argument("--input-dir", required=True, help="待检素材文件夹路径")
    parser.add_argument("--output-dir", default="", help="输出修复后素材文件夹（非仅审计模式必填）")
    parser.add_argument("--audit-only", action="store_true", help="仅做像素黑边审计，不输出转码视频")
    parser.add_argument(
        "--grade",
        choices=["none", "desert-dune", "neutral-cinema"],
        default="desert-dune",
        help="统一调色预设（默认 desert-dune 荒漠沙金）",
    )
    parser.add_argument("--target-width", type=int, default=3840, help="目标输出宽度（默认 3840）")
    parser.add_argument("--target-height", type=int, default=2160, help="目标输出高度（默认 2160）")
    parser.add_argument("--luma-threshold", type=int, default=14, help="判定纯黑边的灰度阈值（默认 14）")
    parser.add_argument("--crf", type=int, default=15, help="x264 母带质量 CRF（默认 15）")
    args = parser.parse_args()

    in_dir = pathlib.Path(args.input_dir).expanduser().resolve()
    if not in_dir.is_dir():
        print(f"ERROR: 输入目录不存在: {in_dir}", file=sys.stderr)
        return 1

    videos = sorted([p for p in in_dir.iterdir() if p.is_file() and p.suffix.lower() in VIDEO_EXTS])
    if not videos:
        print(f"WARNING: 目录内未找到视频文件: {in_dir}")
        return 0

    out_dir: Optional[pathlib.Path] = None
    if not args.audit_only:
        if not args.output_dir:
            print("ERROR: 非 --audit-only 模式必须指定 --output-dir", file=sys.stderr)
            return 1
        out_dir = pathlib.Path(args.output_dir).expanduser().resolve()
        out_dir.mkdir(parents=True, exist_ok=True)

    report = []
    flagged = 0
    for idx, v in enumerate(videos, 1):
        w, h, top_px, bot_px = detect_letterbox_pixels(v, args.luma_threshold)
        has_bars = top_px >= 6 or bot_px >= 6
        if has_bars:
            flagged += 1
        status = f"FLAGGED (TOP {top_px}px / BOT {bot_px}px)" if has_bars else "CLEAN (0px)"
        print(f"[{idx:02d}/{len(videos):02d}] {v.name:<40} {w}x{h} -> {status}")
        entry = {
            "file": v.name,
            "width": w,
            "height": h,
            "top_black_px": top_px,
            "bottom_black_px": bot_px,
            "has_letterbox": has_bars,
        }
        if out_dir is not None:
            dst = out_dir / f"{v.stem}_4k_fullbleed.mp4"
            process_shot(
                v, dst, w, h, top_px, bot_px,
                args.target_width, args.target_height, args.grade, args.crf
            )
            entry["output"] = str(dst)
        report.append(entry)

    report_path = (out_dir or in_dir) / "blackbar_audit_report.json"
    report_path.write_text(json.dumps(report, ensure_ascii=False, indent=2), encoding="utf-8")
    print(f"\n体检完成：共 {len(videos)} 镜，检出隐形黑边 {flagged} 镜。报告已写入：{report_path}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
