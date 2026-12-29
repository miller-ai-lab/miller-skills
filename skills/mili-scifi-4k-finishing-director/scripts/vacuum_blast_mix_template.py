#!/usr/bin/env python3
"""
N°16｜AI 科幻大片制片与 4K 终剪 Skill
脚本 2：高潮声场四刀终混引擎（真空抽空 + 3.2kHz 削峰暖爆破 + 白闪硬切断 + -14 LUFS 母带）

保持 4K 视频轨原封不动（-c:v copy），仅对音频轨施加院线级物理整形并输出两遍 EBU R128 响度报告。

用法示例：
  python3 vacuum_blast_mix_template.py \
    --input master_cut.mp4 \
    --output master_sound_finished.mp4 \
    --vacuum-start 90.3 --vacuum-dur 1.65 \
    --blast-start 91.95 --blast-dur 4.5 \
    --whiteflash-at 125.9
"""
from __future__ import annotations

import argparse
import json
import pathlib
import re
import subprocess
import sys


def parse_loudnorm_json(stderr_text: str) -> dict:
    matches = re.findall(r"\{[^{}]*\"input_i\"[^{}]*\}", stderr_text, re.S)
    if not matches:
        raise RuntimeError("未能从 FFmpeg 输出中解析 loudnorm 测量数据")
    return json.loads(matches[-1])


def build_audio_chain(
    vacuum_start: float,
    vacuum_dur: float,
    blast_start: float,
    blast_dur: float,
    whiteflash_at: float,
    shrill_cut_db: float,
) -> str:
    vac_end = vacuum_start + vacuum_dur
    blast_end = blast_start + blast_dur
    wf_fade_end = whiteflash_at + 0.12

    filters = [
        # 1. 高潮前真空抽空：瞬间压至 -78 dB 形成零重力窒息留白
        (
            f"volume=eval=frame:volume="
            f"'if(between(t,{vacuum_start:.3f},{vac_end:.3f}),0.00012,1.0)'"
        ),
        # 2. 爆破暖声塑形：3.2kHz 刺耳啸叫削峰 + 68Hz 胸口低频厚实支撑
        (
            f"equalizer=f=3200:t=q:w=2.0:g={shrill_cut_db:.1f}:"
            f"enable='between(t,{blast_start:.3f},{blast_end:.3f})'"
        ),
        (
            f"equalizer=f=68:t=q:w=1.1:g=2.8:"
            f"enable='between(t,{blast_start:.3f},{blast_end:.3f})'"
        ),
        # 3. 白闪转场硬切断：白闪 0.12s 内切净前段战争轰鸣尾音，防止污染寂静尾声
        (
            f"volume=eval=frame:volume="
            f"'if(between(t,{whiteflash_at:.3f},{wf_fade_end:.3f}),0.001,1.0)'"
        ),
        # 次声波保护：切掉 22Hz 以下无效直流隆隆声，保护扬声器动态余量
        "highpass=f=22",
    ]
    return ",".join(filters)


def main() -> int:
    parser = argparse.ArgumentParser(
        description="N°16 科幻大片高潮声场四刀终混引擎（视频流零损 -c:v copy）"
    )
    parser.add_argument("--input", required=True, help="输入 4K 视频文件路径")
    parser.add_argument("--output", required=True, help="输出音频终混后视频路径")
    parser.add_argument("--vacuum-start", type=float, default=90.30, help="真空抽空起始秒（默认 90.30）")
    parser.add_argument("--vacuum-dur", type=float, default=1.65, help="真空抽空时长秒（默认 1.65）")
    parser.add_argument("--blast-start", type=float, default=91.95, help="爆破起点秒（默认 91.95）")
    parser.add_argument("--blast-dur", type=float, default=4.50, help="爆破 EQ 持续秒（默认 4.50）")
    parser.add_argument("--whiteflash-at", type=float, default=125.90, help="白闪零轰鸣硬切断时刻秒（默认 125.90）")
    parser.add_argument("--shrill-cut-db", type=float, default=-6.0, help="3.2kHz 削峰 dB（默认 -6.0）")
    parser.add_argument("--target-i", type=float, default=-14.0, help="目标综合响度 LUFS（默认 -14.0）")
    parser.add_argument("--target-tp", type=float, default=-1.5, help="目标真峰值 dBTP（默认 -1.5）")
    parser.add_argument("--target-lra", type=float, default=11.0, help="目标响度范围 LU（默认 11.0）")
    args = parser.parse_args()

    inp = pathlib.Path(args.input).expanduser().resolve()
    out = pathlib.Path(args.output).expanduser().resolve()
    if not inp.is_file():
        print(f"ERROR: 输入文件不存在: {inp}", file=sys.stderr)
        return 1

    base_af = build_audio_chain(
        args.vacuum_start, args.vacuum_dur,
        args.blast_start, args.blast_dur,
        args.whiteflash_at, args.shrill_cut_db,
    )

    print("Pass 1/2: 测量四刀声学处理后的动态响度...")
    pass1_af = f"{base_af},loudnorm=I={args.target_i}:TP={args.target_tp}:LRA={args.target_lra}:print_format=json"
    p1 = subprocess.run(
        ["ffmpeg", "-v", "info", "-i", str(inp), "-vn", "-af", pass1_af, "-f", "null", "-"],
        capture_output=True, text=True, check=True,
    )
    m = parse_loudnorm_json(p1.stderr)
    print(f"  实测输入响度: {m['input_i']} LUFS | 真峰值: {m['input_tp']} dBTP | LRA: {m['input_lra']} LU")

    print("Pass 2/2: 施加线性精准 EBU R128 母带并无损复制 4K 视频流...")
    pass2_af = (
        f"{base_af},"
        f"loudnorm=I={args.target_i}:TP={args.target_tp}:LRA={args.target_lra}:"
        f"measured_I={m['input_i']}:measured_TP={m['input_tp']}:"
        f"measured_LRA={m['input_lra']}:measured_thresh={m['input_thresh']}:"
        f"offset={m['target_offset']}:linear=true:print_format=summary"
    )
    out.parent.mkdir(parents=True, exist_ok=True)
    p2 = subprocess.run(
        [
            "ffmpeg", "-y", "-v", "info",
            "-i", str(inp),
            "-c:v", "copy",
            "-af", pass2_af,
            "-c:a", "aac", "-b:a", "320k", "-ar", "48000",
            "-movflags", "+faststart",
            str(out),
        ],
        capture_output=True, text=True, check=True,
    )
    for line in p2.stderr.splitlines():
        if any(k in line for k in ("Output Integrated", "Output True Peak", "Output LRA")):
            print(" ", line.strip())

    print(f"\n声场终混完成（4K 视频零损直出）：{out}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
