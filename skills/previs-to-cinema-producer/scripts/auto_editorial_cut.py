"""
Build the Paris High-Fashion Editorial Director's Cut (~41s, 1080P, <15MB for instant Antigravity & X playback)
featuring:
1. Dramatic Slow -> Fast Acceleration -> Sudden-Stop Climax -> Grand Finale pacing contrast
2. Museum-grade Paris editorial English typography rendered at 2x supersampled RGBA using real macOS Didot & Helvetica Neue
3. Matching Synchronized Left Blender Clay / Right 1080P Editorial Split-Screen Cut (same fast/slow rhythm + crisp top labels)
"""

import argparse
import os
import shutil
import subprocess
from PIL import Image, ImageDraw, ImageFilter, ImageFont

# 默认读取桌面工作目录；支持通过命令行参数覆盖，方便 Antigravity / Codex / Claude Code 一键调用：
#   python3 auto_editorial_cut.py --base ~/Desktop/silence_in_light_previs --music ScoreB_ParisPulse.mp3
def _parse_args():
    p = argparse.ArgumentParser(description="N°13 一键 40.5 秒快慢精剪 + 巴黎高定英文字幕 + 左右同步分屏脚本")
    p.add_argument("--base", default=os.path.join(os.path.expanduser("~"), "Desktop", "silence_in_light_previs"),
                   help="项目根目录（含 previs/ 和 deliverables_1080p/clips_1080p/）")
    p.add_argument("--music", default=ARGS.music, help="music/ 目录下的纯器乐配乐文件名")
    p.add_argument("--brand", default=ARGS.brand, help="片尾落版品牌名")
    p.add_argument("--title", default=ARGS.title, help="开篇主标题")
    return p.parse_args()

ARGS = _parse_args() if __name__ == "__main__" else argparse.Namespace(
    base=os.path.join(os.path.expanduser("~"), "Desktop", "silence_in_light_previs"),
    music=ARGS.music,
    brand=ARGS.brand,
    title=ARGS.title,
)
BASE = os.path.expanduser(ARGS.base)
PREVIS_DIR = os.path.join(BASE, "previs")
DELIV_DIR = os.path.join(BASE, "deliverables_1080p")
CLIPS_DIR = os.path.join(DELIV_DIR, "clips_1080p")
MUSIC_DIR = os.path.join(DELIV_DIR, "music")
OV_DIR = os.path.join(DELIV_DIR, "overlays_editorial")
TMP_DIR = os.path.join(DELIV_DIR, "tmp_editorial")
AUDIT_DIR = os.path.join(DELIV_DIR, "audit_editorial")
FFMPEG = shutil.which("ffmpeg") or "/opt/homebrew/bin/ffmpeg"

for d in (OV_DIR, TMP_DIR, AUDIT_DIR):
    os.makedirs(d, exist_ok=True)

DIDOT_PATH = "/System/Library/Fonts/Supplemental/Didot.ttc"
HELV_PATH = "/System/Library/Fonts/HelveticaNeue.ttc"
AVENIR_PATH = "/System/Library/Fonts/Avenir Next.ttc"


def load_font(path, size, index=0):
    candidates = [
        (path, index),
        (path, 0),
        ("/System/Library/Fonts/Supplemental/Georgia.ttf", 0),
        ("C:/Windows/Fonts/georgia.ttf", 0),
        ("C:/Windows/Fonts/arial.ttf", 0),
        ("/usr/share/fonts/truetype/dejavu/DejaVuSerif.ttf", 0),
    ]
    for fp, idx in candidates:
        if os.path.exists(fp):
            try:
                return ImageFont.truetype(fp, size=size, index=idx)
            except Exception:
                continue
    return ImageFont.load_default()


def draw_tracked_text(draw, text, x, y, font, fill, tracking=0, anchor="center"):
    """Draw crisp letter-spaced editorial text with exact horizontal alignment."""
    chars = list(text)
    widths = [draw.textbbox((0, 0), ch, font=font)[2] - draw.textbbox((0, 0), ch, font=font)[0] for ch in chars]
    # Preserve real space width cleanly
    space_w = draw.textbbox((0, 0), "M", font=font)[2] * 0.42
    adv = []
    for ch, w in zip(chars, widths):
        adv.append(space_w if ch == " " else w)
    total_w = sum(adv) + tracking * max(0, len(chars) - 1)

    if anchor == "center":
        cx = x - total_w / 2.0
    elif anchor == "right":
        cx = x - total_w
    else:
        cx = x

    for ch, w in zip(chars, adv):
        if ch != " ":
            draw.text((cx, y), ch, font=font, fill=fill)
        cx += w + tracking
    return total_w


def make_overlay(filename, draw_fn, w=1920, h=1080):
    """Render 2x supersampled RGBA typography overlay with ultra-subtle cinema shadow for pure readability."""
    scale = 2
    W, H = w * scale, h * scale

    # Foreground crisp ivory text layer
    fg = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    draw_fg = ImageDraw.Draw(fg)
    draw_fn(draw_fg, W, H, scale, is_shadow=False)

    # Whisper-soft dark cinema shadow layer so ultra-thin Didot strokes stay legible over sunlit concrete
    sh = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    draw_sh = ImageDraw.Draw(sh)
    draw_fn(draw_sh, W, H, scale, is_shadow=True)
    sh = sh.filter(ImageFilter.GaussianBlur(radius=14))

    comp = Image.alpha_composite(sh, fg)
    final = comp.resize((w, h), Image.Resampling.LANCZOS)
    out_path = os.path.join(OV_DIR, filename)
    final.save(out_path)
    return out_path


def build_all_overlays():
    ivory = (250, 247, 242, 248)
    ivory_soft = (244, 240, 234, 215)
    ivory_micro = (240, 236, 230, 175)
    hairline = (245, 240, 232, 140)
    shadow_col = (6, 8, 12, 195)
    shadow_soft = (6, 8, 12, 165)

    # HelveticaNeue.ttc index 0 = Regular, index 10/11 = UltraLight/Light; Avenir Next index 0 = Regular, index 10 = UltraLight
    # Use clean upright Helvetica Neue (index 10 = Light or fallback 0) & Didot Regular (index 0)
    def sans(sz):
        return load_font(HELV_PATH, sz, index=10)

    # 1. Opening Campaign Title (Shot 01 · Slow Breath)
    def ov_opening(draw, W, H, s, is_shadow):
        f_eye = sans(13 * s)
        f_title = load_font(DIDOT_PATH, 54 * s, index=0)
        c1 = shadow_soft if is_shadow else ivory_soft
        c2 = shadow_col if is_shadow else ivory
        cl = shadow_soft if is_shadow else hairline
        draw_tracked_text(draw, "AUTUMN / WINTER CAMPAIGN", W / 2, 192 * s, f_eye, c1, tracking=8 * s, anchor="center")
        draw_tracked_text(draw, ARGS.title, W / 2, 234 * s, f_title, c2, tracking=18 * s, anchor="center")
        draw.rectangle([W / 2 - 28 * s, 324 * s, W / 2 + 28 * s, 325.5 * s], fill=cl)

    # 2. Shot 02 Lower-Right Architectural Chapter Tag (sits over deep shaded concrete floor — 100% legible!)
    def ov_s02(draw, W, H, s, is_shadow):
        f_num = load_font(DIDOT_PATH, 18 * s, index=0)
        f_txt = sans(13 * s)
        c1 = shadow_col if is_shadow else ivory
        c2 = shadow_soft if is_shadow else ivory_soft
        cl = shadow_soft if is_shadow else hairline
        y0 = 964 * s
        tw = draw_tracked_text(draw, "ARCHITECTURE OF STILLNESS", W - 96 * s, y0, f_txt, c2, tracking=7 * s, anchor="right")
        line_r = W - 96 * s - tw - 18 * s
        draw.rectangle([line_r - 34 * s, y0 + 7 * s, line_r, y0 + 8.5 * s], fill=cl)
        draw_tracked_text(draw, "01", line_r - 52 * s, y0 - 4 * s, f_num, c1, tracking=3 * s, anchor="right")

    # 3. Shot 04 Crisp Editorial Margin Whisper (Bottom-Left shaded floor)
    def ov_s04(draw, W, H, s, is_shadow):
        f_txt = sans(13 * s)
        c = shadow_soft if is_shadow else ivory_soft
        draw_tracked_text(draw, "CASHMERE & CONCRETE", 96 * s, 964 * s, f_txt, c, tracking=8 * s, anchor="left")

    # 4. Shot 05 Fabric Detail Caption (Bottom-Left)
    def ov_s05(draw, W, H, s, is_shadow):
        f_num = load_font(DIDOT_PATH, 18 * s, index=0)
        f_txt = sans(13 * s)
        c1 = shadow_col if is_shadow else ivory
        c2 = shadow_soft if is_shadow else ivory_soft
        cl = shadow_soft if is_shadow else hairline
        x0, y0 = 96 * s, 964 * s
        draw_tracked_text(draw, "02", x0, y0 - 4 * s, f_num, c1, tracking=3 * s, anchor="left")
        draw.rectangle([x0 + 42 * s, y0 + 7 * s, x0 + 76 * s, y0 + 8.5 * s], fill=cl)
        draw_tracked_text(draw, "THE WEIGHT OF FORM", x0 + 94 * s, y0, f_txt, c2, tracking=7 * s, anchor="left")

    # 5. Shot 08 Sudden-Stop Emotional Climax Poetic Line (Lower Center)
    def ov_s08(draw, W, H, s, is_shadow):
        f_poetic = load_font(DIDOT_PATH, 26 * s, index=0)
        c = shadow_col if is_shadow else ivory
        draw_tracked_text(draw, "WHERE LIGHT BECOMES PRESENCE", W / 2, 948 * s, f_poetic, c, tracking=10 * s, anchor="center")

    # 6. Shot 10 Grand Finale Fashion House Lockup (balanced single-space ATELIER MILI + strong crisp contrast!)
    def ov_finale(draw, W, H, s, is_shadow):
        f_brand = load_font(DIDOT_PATH, 62 * s, index=0)
        f_sub = sans(13 * s)
        f_micro = sans(11 * s)
        c1 = (6, 8, 12, 230) if is_shadow else ivory
        c2 = (6, 8, 12, 210) if is_shadow else ivory
        c3 = (6, 8, 12, 180) if is_shadow else ivory_micro
        cl = (6, 8, 12, 180) if is_shadow else hairline
        draw_tracked_text(draw, ARGS.brand, W / 2, 258 * s, f_brand, c1, tracking=20 * s, anchor="center")
        draw.rectangle([W / 2 - 34 * s, 356 * s, W / 2 + 34 * s, 357.5 * s], fill=cl)
        draw_tracked_text(draw, "CAMPAIGN FILM · N° 01", W / 2, 380 * s, f_sub, c2, tracking=9 * s, anchor="center")
        draw_tracked_text(draw, "3D PREVIS IN BLENDER  ×  LIBTV", W / 2, 988 * s, f_micro, c3, tracking=7 * s, anchor="center")

    # 7. Split-Screen Persistent Smoke-Black Liquid-Glass Top Header Pills (100% readable on bright clay windows!)
    def ov_split_labels(draw, W, H, s, is_shadow):
        f_lbl = sans(11 * s)
        if not is_shadow:
            # Left pill: BLENDER 3D PREVIS
            draw.rounded_rectangle([24 * s, 18 * s, 260 * s, 50 * s], radius=16 * s, fill=(13, 15, 18, 178), outline=(255, 255, 255, 58), width=1 * s)
            # Right pill: LIBTV · SEEDANCE 2.5 · 1080P
            draw.rounded_rectangle([W / 2 + 24 * s, 18 * s, W / 2 + 348 * s, 50 * s], radius=16 * s, fill=(13, 15, 18, 178), outline=(255, 255, 255, 58), width=1 * s)
            draw_tracked_text(draw, "BLENDER 3D PREVIS", 42 * s, 27 * s, f_lbl, (246, 243, 238, 235), tracking=4 * s, anchor="left")
            draw_tracked_text(draw, "LIBTV · SEEDANCE 2.5 · 1080P", W / 2 + 42 * s, 27 * s, f_lbl, (246, 243, 238, 235), tracking=4 * s, anchor="left")
            draw.rectangle([W / 2 - 1, 0, W / 2 + 1, H], fill=(255, 255, 255, 75))

    return {
        "opening": make_overlay("ov_01_opening.png", ov_opening),
        "s02": make_overlay("ov_02_stillness.png", ov_s02),
        "s04": make_overlay("ov_04_cashmere.png", ov_s04),
        "s05": make_overlay("ov_05_form.png", ov_s05),
        "s08": make_overlay("ov_08_presence.png", ov_s08),
        "finale": make_overlay("ov_10_finale.png", ov_finale),
        "split_lbl": make_overlay("ov_split_labels.png", ov_split_labels, w=1920, h=540),
    }


def apply_overlay_to_segment(in_mp4, ov_png, out_mp4, st, ed, fade_d=0.45):
    """Composite a 1920x1080 RGBA typography PNG smoothly over a segment with exact fade-in/out."""
    fc = (
        f"[1:v]format=rgba,fade=t=in:st={st:.2f}:d={fade_d:.2f}:alpha=1,"
        f"fade=t=out:st={ed-fade_d:.2f}:d={fade_d:.2f}:alpha=1[ov];"
        f"[0:v][ov]overlay=0:0:shortest=1[v]"
    )
    subprocess.run([
        FFMPEG, "-y", "-i", in_mp4, "-loop", "1", "-i", ov_png,
        "-filter_complex", fc, "-map", "[v]", "-an",
        "-c:v", "libx264", "-crf", "17", "-preset", "medium", "-pix_fmt", "yuv420p", out_mp4
    ], check=True, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)


def main():
    ovs = build_all_overlays()
    print("[Overlays Rendered OK]", flush=True)

    # Dynamic Fast/Slow Luxury Pacing Plan (~41.0s total):
    # ACT I (Slow Breath): 5.0s -> 4.8s
    # ACT II (Sharp Fast Acceleration x5): 2.8s -> 2.1s -> 3.0s -> 3.6s -> 2.6s
    # ACT III (Sudden-Stop Emotional Climax): 5.8s -> 3.2s
    # ACT IV (Monumental Long Finale): 6.8s
    # Total = 39.7s -> let's nudge S01=5.2, S02=5.0, S03=2.9, S04=2.1, S05=3.1, S06=3.7, S07=2.7, S08=5.8, S09=3.2, S10=7.0 -> 40.7s!
    cut_plan = [
        # sid, clay_mp4, ss, dur, overlay_key, ov_st, ov_ed
        ("01", "shot01_crane_descent.mp4",    0.00, 5.04, "opening", 0.70, 4.35),
        ("02", "shot02_orbit_120.mp4",        0.04, 4.96, "s02",     0.75, 4.35),
        ("03", "shot03_pillar_track.mp4",     1.10, 2.90, None,      0.00, 0.00),
        ("04", "shot04_window_still.mp4",     0.80, 2.10, "s04",     0.25, 1.90),
        ("05", "shot05_fabric_detail.mp4",    1.20, 3.10, "s05",     0.35, 2.75),
        ("06", "shot06_pullback_walk.mp4",    0.90, 3.70, None,      0.00, 0.00),
        ("07", "shot07_low_pedestal_up.mp4",  1.20, 2.70, None,      0.00, 0.00),
        ("08", "shot08_slow_push_eyes.mp4",   0.20, 5.80, "s08",     1.30, 5.30),
        ("09", "shot09_walk_into_portal.mp4", 0.80, 3.20, None,      0.00, 0.00),
        ("10", "shot10_crane_pullout.mp4",    0.04, 7.00, "finale",  2.40, 6.50),
    ]
    total_dur = sum(c[3] for c in cut_plan)  # 40.50s!

    c_segs, s_segs = [], []
    for sid, clay_name, ss, dur, ov_key, ost, oed in cut_plan:
        ai_1080 = os.path.join(CLIPS_DIR, f"{sid}_1080p.mp4")
        clay_mp4 = os.path.join(PREVIS_DIR, clay_name)

        # 1. Pure Cinema 1080P segment
        c_raw = os.path.join(TMP_DIR, f"ed_c_raw_{sid}.mp4")
        vf_c = "scale=1920:1080:flags=lanczos,fps=24,setsar=1"
        if sid == "01":
            vf_c += ",fade=t=in:st=0:d=0.45"
        if sid == "10":
            vf_c += f",fade=t=out:st={dur-0.95:.2f}:d=0.95"
        subprocess.run([
            FFMPEG, "-y", "-ss", f"{ss:.2f}", "-t", f"{dur:.2f}", "-i", ai_1080,
            "-vf", vf_c, "-an", "-c:v", "libx264", "-crf", "17", "-preset", "medium", "-pix_fmt", "yuv420p", c_raw
        ], check=True, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)

        if ov_key:
            c_final = os.path.join(TMP_DIR, f"ed_c_ov_{sid}.mp4")
            apply_overlay_to_segment(c_raw, ovs[ov_key], c_final, ost, oed, fade_d=0.42)
            c_segs.append(c_final)
        else:
            c_segs.append(c_raw)

        # 2. Synchronized Split-Screen segment (exact same dynamic fast/slow pacing + subtle top labels!)
        s_seg = os.path.join(TMP_DIR, f"ed_s_{sid}.mp4")
        fc = (
            "[0:v]scale=960:540:flags=lanczos,fps=24,setsar=1[l];"
            "[1:v]scale=960:540:flags=lanczos,fps=24,setsar=1[r];"
            "[l][r]hstack=inputs=2[hs];"
            "[hs][2:v]overlay=0:0"
        )
        if sid == "01":
            fc += ",fade=t=in:st=0:d=0.45"
        if sid == "10":
            fc += f",fade=t=out:st={dur-0.95:.2f}:d=0.95"
        fc += "[v]"
        subprocess.run([
            FFMPEG, "-y",
            "-ss", f"{ss:.2f}", "-t", f"{dur:.2f}", "-i", clay_mp4,
            "-ss", f"{ss:.2f}", "-t", f"{dur:.2f}", "-i", ai_1080,
            "-i", ovs["split_lbl"],
            "-filter_complex", fc, "-map", "[v]", "-an",
            "-c:v", "libx264", "-crf", "17", "-preset", "medium", "-pix_fmt", "yuv420p", s_seg
        ], check=True, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
        s_segs.append(s_seg)

    def concat_v(files, out_path):
        ltxt = os.path.join(TMP_DIR, "concat_ed.txt")
        with open(ltxt, "w") as lf:
            for fp in files:
                lf.write(f"file '{fp}'\n")
        subprocess.run([FFMPEG, "-y", "-f", "concat", "-safe", "0", "-i", ltxt, "-c", "copy", out_path],
                       check=True, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)

    sil_c = os.path.join(TMP_DIR, "ed_cinema_silent.mp4")
    sil_s = os.path.join(TMP_DIR, "ed_split_silent.mp4")
    concat_v(c_segs, sil_c)
    concat_v(s_segs, sil_s)

    # Mux with ScoreB_ParisPulse (Miller's chosen track!) — clean <15MB web-optimized 1080P for direct Antigravity & X playback!
    score_b = os.path.join(MUSIC_DIR, ARGS.music)
    af = f"loudnorm=I=-14:TP=-1.5:LRA=9,afade=t=in:st=0:d=0.25,afade=t=out:st={total_dur-2.2:.2f}:d=2.2"

    out_cinema = os.path.join(DELIV_DIR, "EDITORIAL_41s_1080p_ScoreB.mp4")
    out_split = os.path.join(DELIV_DIR, "EDITORIAL_41s_Split_ScoreB.mp4")

    subprocess.run([
        FFMPEG, "-y", "-i", sil_c, "-i", score_b,
        "-map", "0:v:0", "-map", "1:a:0",
        "-c:v", "libx264", "-crf", "22", "-preset", "medium", "-pix_fmt", "yuv420p", "-movflags", "+faststart",
        "-af", af, "-c:a", "aac", "-b:a", "256k", "-t", f"{total_dur:.2f}", out_cinema
    ], check=True, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)

    subprocess.run([
        FFMPEG, "-y", "-i", sil_s, "-i", score_b,
        "-map", "0:v:0", "-map", "1:a:0",
        "-c:v", "libx264", "-crf", "21", "-preset", "medium", "-pix_fmt", "yuv420p", "-movflags", "+faststart",
        "-af", af, "-c:a", "aac", "-b:a", "256k", "-t", f"{total_dur:.2f}", out_split
    ], check=True, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)

    # Extract 4 audit frames (Opening Title, Shot 02 Tag, Shot 08 Climax Line, Shot 10 ATELIER MILI Finale) for visual check!
    for label, ts in [("01_title", 2.4), ("02_tag", 7.2), ("08_climax", 27.2), ("10_finale", 38.2)]:
        subprocess.run([
            FFMPEG, "-y", "-ss", f"{ts:.2f}", "-i", out_cinema, "-vframes", "1",
            os.path.join(AUDIT_DIR, f"ed_{label}.png")
        ], check=True, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
    subprocess.run([
        FFMPEG, "-y", "-ss", "7.2", "-i", out_split, "-vframes", "1",
        os.path.join(AUDIT_DIR, "ed_split_check.png")
    ], check=True, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)

    print(f"=== EDITORIAL CUT COMPLETE ({total_dur:.2f}s) ===", flush=True)
    print("Cinema:", out_cinema)
    print("Split :", out_split)


if __name__ == "__main__":
    main()
