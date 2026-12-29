# 先读我｜N°15 v2.0《电影级 AI 声场工程师》开源工程包

> 作者：**Miller（`@TuyetloanP81840`）** ｜ 官网免费资料库：`https://miliagent.com/library/`  
> 配套长文：《0 音效库、0 剪映拉轨：用代码给 AI 大片算出院线级声场｜一人电影工业 · 声音篇》

---

## 这个包能帮你解决什么问题？

很多朋友花大精力卷出了 1080P / 4K 的 AI 画面，一发出去却因为声音发干、乱塞廉价钢琴或贴片感太重瞬间毁掉高级感。这套 `v2.0` 工程包**不用装专业混音软件、不用开剪映手动拉轨、不用买一分钱音效会员**，直接把“看片 → 算声 → 封装 → 体检”打穿成一条标准电影声音流水线。

---

## 包内 5 个核心模块

1. **`SKILL.md`**：核心导演声音工作流（零代码模式直接拖进任意 AI 对话即用）。
2. **`references/seedaudio-15-director-templates.md`**：5 套实测零 BGM 翻车的即梦 `SeedAudio 1.5` 导演控声模板 + JSON 声音分镜单示例。
3. **`scripts/analyze_video_beats.py`**：自动看片识镜脚本，读取任意本地无声 MP4，输出精确切点、运动峰值与带时间码的 8 格审片图。
4. **`scripts/cinema_sound_engine.py`**：0 素材库纯 Python NumPy 声场合成引擎（5 大物理空间卷积混响 × 7 大声学模块），支持 JSON 声音分镜单直出并一步 FFmpeg `-14 LUFS` 封装成片。
5. **`scripts/verify_cinema_audio.py`**：院线级 4 项响度与防爆音自动体检脚本。

---

## 两条 30 秒上手路径

### 路径 A｜纯文字零代码（适合 90% 即梦 / 短剧 / 商业片创作者）
1. 把本包里的 **`SKILL.md`** 直接上传或粘贴进 Claude / ChatGPT / DeepSeek / 豆包；
2. 发一句你的画面描述和时长（例如：“15 秒深夜回家公寓客厅，入户门合上、木地板走三步停住，女主压低声音问一句，客厅沙发另一头男主回一句”）；
3. AI 会直接输出 0.1 秒级三轨声音分镜单 + 可直接粘贴进 **即梦 `SeedAudio 1.5`** 的导演控声脚本。

### 路径 B｜全自动工程流（适合无对白空镜 / 科幻大片 / 批量免剪映自动成片）
只需本机已装 Python 3.9+、`numpy` 和 `ffmpeg`（无需任何外部 MP3 素材库）：

```bash
# 第 1 步：自动看片拆时间码与动作点
python3 scripts/analyze_video_beats.py --video your_video.mp4 --out_dir ./work --tiles 8

# 第 2 步：按 JSON 声音分镜单合成 0 素材电影声场并一步封装进原视频
python3 scripts/cinema_sound_engine.py \
  --plan ./work/starter_sound_plan.json \
  --out ./work/master.wav \
  --mux your_video.mp4 \
  --out_mp4 ./work/final_cinema.mp4

# 第 3 步：跑 4 项院线响度与防爆音体检
python3 scripts/verify_cinema_audio.py --input ./work/final_cinema.mp4 --target_lufs -14
```

> 装进 Claude 时，可在「自定义 → 技能」直接上传整个本压缩包；Antigravity / Codex 用户解压放进本地技能目录即可直接调用全部 3 个脚本。
