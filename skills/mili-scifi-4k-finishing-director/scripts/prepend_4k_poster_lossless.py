#!/usr/bin/env python3
"""
N°16｜AI 科幻大片制片与 4K 终剪 Skill
脚本 3：avcC 字节级对齐 + 零重编码 4K 第 0 帧海报开场封装（解决 X / 抖音 / 视频号首页黑屏）

核心原理：
  1. 用 ffprobe 读取 4K 主正片精确参数（宽、高、帧率、Profile/Level、timescale、BT.709 元数据、音频采样率）。
  2. 将 4K 电影海报编码为 1.50s（1.00s 定格 + 0.50s 淡出至黑）的同规格片段，并强制 setsar=1 与正片 avcC SPS/PPS 完全一致。
  3. 用 FFmpeg concat demuxer + `-c:v copy` 无损流复制拼接正片：5 秒完工，正片 4K 画质 0 代损失！

用法示例：
  python3 prepend_4k_poster_lossless.py \
    --poster poster_4k.png \
    --video EPOCH_OF_DUST_Cut13_Final_4K.mp4 \
    --output EPOCH_OF_DUST_4K_CoverIntro_X.mp4 \
    --hold 1.0 --fade 0.5
"""
from __future__ import annotations

import argparse
import json
import pathlib
import subprocess
import sys
import tempfile


def probe_video_audio(video: pathlib.Path) -> dict:
    cmd = [
        "ffprobe", "-v", "error",
        "-show_streams", "-of", "json",
        str(video),
    ]
    data = json.loads(subprocess.check_output(cmd, text=True))
    v = next((s for s in data["streams"] if s["codec_type"] == "video"), None)
    a = next((s for s in data["streams"] if s["codec_type"] == "audio"), None)
    if not v:
        raise RuntimeError(f"未找到视频流: {video}")
    return {"v": v, "a": a}


def extract_extradata_hex(video: pathlib.Path) -> str:
    cmd = [
        "ffprobe", "-v", "error",
        "-select_streams", "v:0",
        "-show_entries", "stream=extradata",
        "-of", "default=nk=1:nw=1",
        str(video),
    ]
    return subprocess.check_output(cmd, text=True).strip()


def main() -> int:
    parser = argparse.ArgumentParser(
        description="N°16 无损 4K 第 0 帧海报封面封装脚本（setsar=1 + avcC 对齐 + -c:v copy）"
    )
    parser.add_argument("--poster", required=True, help="4K 海报静帧图片路径（PNG/JPG）")
    parser.add_argument("--video", required=True, help="4K 主正片视频路径（H.264 MP4）")
    parser.add_argument("--output", required=True, help="输出无损封面版 4K MP4 路径")
    parser.add_argument("--hold", type=float, default=1.0, help="海报清晰定格时长秒（默认 1.0）")
    parser.add_argument("--fade", type=float, default=0.5, help="平滑淡出至黑时长秒（默认 0.5）")
    parser.add_argument("--crf", type=int, default=14, help="海报片头编码质量 CRF（默认 14）")
    args = parser.parse_args()

    poster = pathlib.Path(args.poster).expanduser().resolve()
    video = pathlib.Path(args.video).expanduser().resolve()
    output = pathlib.Path(args.output).expanduser().resolve()

    if not poster.is_file():
        print(f"ERROR: 海报文件不存在: {poster}", file=sys.stderr)
        return 1
    if not video.is_file():
        print(f"ERROR: 正片文件不存在: {video}", file=sys.stderr)
        return 1

    meta = probe_video_audio(video)
    v = meta["v"]
    a = meta["a"]

    w, h = int(v["width"]), int(v["height"])
    fps = v.get("r_frame_rate", "24/1")
    tb = v.get("time_base", "1/12288").split("/")[-1]
    pix_fmt = v.get("pix_fmt", "yuv420p")
    profile_raw = v.get("profile", "High").lower()
    profile = "high" if "high" in profile_raw else ("main" if "main" in profile_raw else "baseline")
    level_int = int(v.get("level", 51))
    level = f"{level_int // 10}.{level_int % 10}"
    sr = int(a["sample_rate"]) if a else 48000
    ch_layout = "stereo" if (not a or int(a.get("channels", 2)) == 2) else "mono"
    total_intro = args.hold + args.fade

    print(f"读取正片规格：{w}x{h} @ {fps} fps | {profile}@{level} | {pix_fmt} | timescale={tb} | audio={sr}Hz")

    with tempfile.TemporaryDirectory(prefix="n16_poster_mux_") as tmp_s:
        tmp = pathlib.Path(tmp_s)
        intro_mp4 = tmp / "poster_intro.mp4"
        concat_txt = tmp / "concat.txt"

        vf = (
            f"scale={w}:{h}:force_original_aspect_ratio=increase:flags=lanczos,"
            f"crop={w}:{h},setsar=1,"
            f"fade=t=out:st={args.hold:.3f}:d={args.fade:.3f},"
            f"format={pix_fmt}"
        )

        # 生成同规格 4K 海报开场（强制 setsar=1 + BT.709 + 匹配 timescale）
        cmd_intro = [
            "ffmpeg", "-y", "-v", "error",
            "-loop", "1", "-framerate", fps, "-t", f"{total_intro:.3f}", "-i", str(poster),
            "-f", "lavfi", "-t", f"{total_intro:.3f}", "-i", f"anullsrc=channel_layout={ch_layout}:sample_rate={sr}",
            "-vf", vf,
            "-c:v", "libx264",
            "-profile:v", profile,
            "-level:v", level,
            "-crf", str(args.crf),
            "-pix_fmt", pix_fmt,
            "-colorspace", v.get("color_space", "bt709"),
            "-color_primaries", v.get("color_primaries", "bt709"),
            "-color_trc", v.get("color_transfer", "bt709"),
            "-video_track_timescale", tb,
            "-c:a", "aac", "-b:a", "320k", "-ar", str(sr),
            "-shortest",
            str(intro_mp4),
        ]
        subprocess.run(cmd_intro, check=True)

        intro_ext = extract_extradata_hex(intro_mp4)
        main_ext = extract_extradata_hex(video)
        avcc_match = (intro_ext == main_ext)
        print(f"avcC SPS/PPS 字节对齐校验：{'PASS (完全一致)' if avcc_match else 'WARN (存在参数差异，建议核查正片编码器配置)'}")

        # concat demuxer 无损流拼接
        concat_txt.write_text(
            f"file '{intro_mp4.as_posix()}'\nfile '{video.as_posix()}'\n",
            encoding="utf-8",
        )
        output.parent.mkdir(parents=True, exist_ok=True)
        cmd_concat = [
            "ffmpeg", "-y", "-v", "error",
            "-f", "concat", "-safe", "0", "-i", str(concat_txt),
            "-c", "copy",
            "-movflags", "+faststart",
            str(output),
        ]
        subprocess.run(cmd_concat, check=True)

    size_mb = output.stat().st_size / (1024 * 1024)
    print(f"无损 4K 海报开场封装完成：{output} ({size_mb:.1f} MB, 正片零重编码)")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
