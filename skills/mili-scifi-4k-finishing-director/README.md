# N°16｜AI 科幻大片制片与 4K 终剪 Skill（《沙海纪元》全流程实战包）

> 配套长文：《Seedance 2.6 + Antigravity 一个人拍《沙丘》级 4K 科幻片：72 小时零穿帮全实操（附 Skill）》
> 官方资料库：https://miliagent.com/library/
> 作者：Miller（@TuyetloanP81840）

---

## 这个包能帮你省掉什么？

拍 15 秒炫技片段很简单，但把 **35 个镜头剪成一部 2 分 24 秒、4K 满屏、零穿帮、高潮有真空抽空与影院爆破声场** 的科幻短片，90% 的创作者会死在 5 个坑里：

1. **巨物没压迫感，HUD 像劣质网游 UI**：缺少 Patrice Vermette 的粗野主义建筑比例与 Territory Studio 的去电子化光学字幕语法。
2. **道具和头盔切镜就穿帮**：主视觉锁住了主角，却没给核心道具建独立多视角资产卡，进视频模型立刻退化成铁棍或变形方块。
3. **动作镜头卡顿、掉帧、抽风**：把两段短片段硬拼，或把 10 秒塞进 5 个动作，导致动作断裂。
4. **成片夹带隐形黑边、色彩忽冷忽热**：AI 视频模型随机输出 2.39:1 宽银幕黑边，剪到 16:9 成片里画面突然缩水一截。
5. **X / 抖音 / 视频号首页黑屏 + 高潮声音发尖刺耳**：为了电影感前 1 秒淡入黑场，导致算法流封面全黑；或者 3.2 kHz 金属啸叫刺耳、转场低频拖尾。

本技能包把《沙海纪元 / EPOCH OF DUST》（72 小时 · 1,232 张底图 · 108 次生成 · 26 稿精剪 · 35 镜 4K）跑通的整套标准与脚本全部开源，支持**网页 AI 零代码**和**本地智能体全自动**双通道使用。

---

## 目录结构

```text
mili-scifi-4k-finishing-director/
├── README.md                                          # 本说明文件（先读我）
├── SKILL.md                                           # 核心导演与终剪指令（网页 AI / 本地智能体通用）
├── references/
│   └── dune-aesthetic-and-prop-lock-templates.md      # 巨物美学、去电子化 HUD、三视图锁道具、防抽帧提示词库
└── scripts/
    ├── audit_blackbars_and_grade.py                   # 逐镜像素黑边体检 + 满屏裁切 + 统一荒漠 BT.709 调色
    ├── vacuum_blast_mix_template.py                   # 1.65s 真空抽空 + 3.2kHz 削峰暖爆破 + 白闪硬切断 + -14 LUFS 母带
    └── prepend_4k_poster_lossless.py                  # avcC 字节级对齐 + 零重编码 4K 第 0 帧海报开场封装
```

---

## 两种用法（零基础 & 进阶）

### 通道 A｜网页 AI 零代码用法（Claude / ChatGPT / DeepSeek / 豆包 / Kimi）

1. 解压本压缩包，将 **`SKILL.md`** 和 **`references/dune-aesthetic-and-prop-lock-templates.md`** 直接拖进任意 AI 对话框。
2. 发送一句你的科幻片想法，例如：
   > 「按这个 Skill 帮我拆一部 2 分钟荒漠科幻短片：先出世界观视觉锁、角色与核心道具独立三视图提示词，再按单镜头单意图原则写出即梦 Seedance 2.6 分镜脚本。」
3. 遇到画面变丑、道具变形、字幕太网游感时，直接把出问题的截图贴给 AI，让它按 `SKILL.md` 里的《穿帮返工判定表》定位只改哪一层。

### 通道 B｜本地智能体全自动终剪（Antigravity / Claude Code / Codex / OpenClaw）

1. 将整个 `mili-scifi-4k-finishing-director` 文件夹放入你的智能体 Skills 目录（如 `~/.gemini/config/skills/`、`~/.codex/skills/`，或在 Claude 网页版「自定义 → 技能」上传外层 zip）。
2. 确保本机已安装 Python 3.9+ 与 FFmpeg（macOS 可通过 `brew install ffmpeg` 安装）。
3. 直接把装满素材的文件夹和 4K 封面海报交给智能体：
   - **批量查黑边 + 满屏拉色**：
     ```bash
     python3 scripts/audit_blackbars_and_grade.py --input-dir ./raw_shots --output-dir ./graded_shots --audit-only
     python3 scripts/audit_blackbars_and_grade.py --input-dir ./raw_shots --output-dir ./graded_shots --grade desert-dune
     ```
   - **高潮真空抽空 + 3.2kHz 削峰 + 白闪硬切断母带混音**：
     ```bash
     python3 scripts/vacuum_blast_mix_template.py \
       --input master_cut.mp4 \
       --output master_audio_finished.mp4 \
       --vacuum-start 90.3 --vacuum-dur 1.65 \
       --blast-start 91.95 --blast-dur 4.5 \
       --whiteflash-at 125.9
     ```
   - **4K 第 0 帧无损海报开场封装（零重编码）**：
     ```bash
     python3 scripts/prepend_4k_poster_lossless.py \
       --poster poster_4k.png \
       --video master_audio_finished.mp4 \
       --output final_4k_x_upload.mp4 \
       --hold 1.0 --fade 0.5
     ```

---

## 环境与依赖

- Python 3.9+（仅需标准库，零第三方 pip 依赖）
- FFmpeg & FFprobe 6.0+（用于像素黑边采样、色彩矩阵转换、音频动态滤镜、流复制无损封装）
