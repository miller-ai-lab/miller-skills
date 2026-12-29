---
name: mili-cinema-sound-director
description: >-
  电影级 AI 声场工程师 v2.0（N°15 · Miller《一人电影工业 · 声音篇》官方免费开源工程包）。
  零剪映拉轨、零专业 DAW、零付费音效素材库，全链路「看片识镜 → 双引擎算声 → 自动母带与响度体检」：
  第一步用 analyze_video_beats.py 读取任意本地无声 MP4 自动检测镜头切点、动作峰值与静帧时间码；
  第二步双模式智能分流：模式 A（有对白剧情 / 短剧）输出卡死画面秒数的即梦 SeedAudio 1.5 导演控声脚本；
  模式 B（无对白空镜 / 建筑 TVC / 科幻大片）生成 JSON 声音分镜单，驱动内置 5 大真实空间卷积混响 × 7 大纯数学零素材模块自动合成 48kHz 立体声并一步 FFmpeg -14 LUFS 封装；
  第三步运行 verify_cinema_audio.py 自动完成 4 项院线响度与防爆音体检。
---

# N°15 v2.0｜电影级 AI 声场工程师（Mili Cinema Sound Director）

由 **Miller（`@TuyetloanP81840` · `miliagent.com/library/`）** 基于真实片场声音工业标准与实测数据打造。

无论你的画面来自 **即梦、可灵、Seedance、Sora、Veo 还是 Blender**，也无论你懂不懂代码，都可以按以下 **3 步工业级工作流**，把无声或廉价配乐的 AI 视频原地升级为音画严丝合缝的院线级成片。

---

## 第一步：先「看片识镜」，再写声音（杜绝音画错位）

1. **如果用户提供了本地 MP4 路径（推荐，全自动工程模式）**：
   先运行内置看片分析脚本（纯 FFmpeg + NumPy，零额外 API Key）：
   ```bash
   python3 scripts/analyze_video_beats.py --video input.mp4 --out_dir ./sound_work --tiles 8
   ```
   脚本会 3 秒输出：
   - `beat_report.json`：精确视频时长、FPS、镜头切点、画面运动峰值秒数、天然停顿留白窗口；
   - `timecode_strip.jpg`：带精确时间码的 8 格关键帧审片图；
   - `starter_sound_plan.json`：预填好时间锚点的 JSON 声音分镜草稿。
   **强制铁律**：必须先读取 `timecode_strip.jpg` 和 `beat_report.json`，看清画面里人物究竟在第几秒停步、转身、触碰物体、雨窗在左侧还是右侧，**绝不闭着眼睛瞎配场景对不上的声音**。

2. **如果用户只发了一句文字描述（零代码模式）**：
   先帮用户把场景拆成《0.1 秒级三轨声音分镜单（Spotting Sheet）》，明确空间材质与声像方向：

| 音轨 | 目标响度参考 | 电影工业职责 | 严禁踩雷 |
| :--- | :---: | :--- | :--- |
| **轨 1｜空间空气底噪（Room Tone）** | `-32 ~ -26 dB` | 锁死建筑/空间物理空气压（24–115Hz）与方向性环境层（雨窗/风声/机房低鸣），决定画面“真不真” | 彻底静音（像断线）、全频段刺耳白噪 |
| **轨 2｜毫秒级物理拟音（Foley）** | `-16 ~ -10 dB` | 全片只抓 **3–5 个画面可见的物理触碰点**，标出精确秒数与左右声像，全部送进同一房间卷积混响 | 画面没有门锁却硬加门锁声、满屏塞满杂音 |
| **轨 3｜次声波与静音留白（Sub / Silence）** | `-24 ~ -18 dB` | 用极克制的 40–58Hz 低频压迫或 **1–2 秒骤然静音留白** 托住情绪，绝不靠烂大街 BGM 抢戏 | 0 秒乱糊悲情钢琴、廉价恐怖大弦乐 |

---

## 第二步：双引擎智能分流（不拿错工具硬拧）

### 模式 A｜有对白 / 人物呼吸 / 短剧商业片 → 输出「即梦 `SeedAudio 1.5` 导演三层控声脚本」

**实测铁律**：
- 绝不写“配紧张悬疑 / 感人煽情电影背景音乐”，必须显式写死 **“不加任何背景音乐”**；
- 绝不写“惊慌大喊 / 崩溃哭喊”，改成 **“压低声音，先轻吸一口克制气音，自然电影对白语速，零朗诵腔”**；
- 用具体物理数字锁死画面节奏（例如 **“微湿石材地面缓慢皮鞋脚步回响四步后戛然而止”**）；
- 显式写出 **静音留白秒数** 与 **人物空间距离回声**（例如 **“停顿两秒只留冷雨”**、**“距离略远带微弱大厅回声”**）。

**可直接复制进即梦 `SeedAudio 1.5` 的标准格式**：
```text
[场景音效：深夜大雨中安静昏暗的现代公寓客厅，窗外持续冷雨轻敲落地玻璃。入户木门在身后沉稳合上发出一声干脆的金属门锁咔哒轻响，女鞋踩在深色木地板上缓慢走三步后骤然停住，陷入一秒半安静，不加任何背景音乐。]
<角色A>（压低声音，先轻吸一口克制气音，自然电影对白语速，零朗诵腔）：“<极简短台词>”
[场景音效：停顿<2秒>，只保留窗外冷雨敲玻璃与室内安静空气底噪，不加任何背景音乐。]
<角色B>（<音色质感>，距离较远坐在客厅另一头，带微弱室内空间混响）：“<极简短台词>”
```
> 5 套高频场景模板（悬疑对峙 / 高定商业 TVC 旁白 / 雨夜情感戏 / 科幻独白 / 30 语种出海翻配）见 [references/seedaudio-15-director-templates.md](./references/seedaudio-15-director-templates.md)。

---

### 模式 B｜无对白空镜 / 建筑 TVC / 科幻大片 → JSON 驱动「5 空间 × 7 模块」零素材代码合成 + 一步封装

**实测硬边界**：`SeedAudio 1.5` 脱离人物台词时无法单出纯无对白空镜氛围或次声波。此时直接基于第一步看片结果，编写一份 `sound_plan.json` 驱动内置引擎 [scripts/cinema_sound_engine.py](./scripts/cinema_sound_engine.py)：

- **5 套真实物理空间卷积混响（`room_space`）**：
  `concrete_hall`（2.5s 清水混凝土大厅）｜`interior_cabin`（0.55s 封闭室内/车厢）｜`rainy_street`（1.35s 湿润雨街）｜`metal_chamber`（1.9s 太空舱/潜艇金属壁）｜`open_valley`（3.2s 空旷山谷风场）
- **7 套纯数学零素材声学模块（`events`）**：
  1. `room_tone`：物理空气压底噪（可调 `freq_hz`、`gain_db`）
  2. `weather_bed`：`glass_rain`（夹胶玻璃冷雨，支持 `pan` 严格对齐雨窗左右方向）/ `wind_howl`（低频呼啸风声）/ `machine_hum`（机房/舱体机械低鸣）
  3. `foley_step`：湿石/皮鞋/高跟脚步（逐帧卡准 `time`、`pan`，自动共进房间卷积混响）
  4. `foley_mech`：`door_lock`（沉闷阻尼钢门锁）/ `glass_touch`（指尖轻触冷玻璃微共鸣）/ `heartbeat`（低频心跳）/ `metal_hit`（金属撞击）
  5. `shepard_riser`：诺兰式 8 层 Shepard 无限上升音 + 42Hz/58Hz 双耳引力拍频
  6. `hard_cut`：全轨 45ms 骤然切断至 `-72 dBFS` 绝对真空静音窗口（`start` 到 `end`）
  7. `sub_drop`：96Hz→27Hz 电影级低频砸底 + 极克制高频晶莹余韵

**一条命令完成 0 素材合成 + `-14/-16 LUFS` 院线母带封装（免开剪映）**：
```bash
python3 scripts/cinema_sound_engine.py \
  --plan ./sound_work/sound_plan.json \
  --out ./sound_work/cinema_master.wav \
  --mux input.mp4 \
  --out_mp4 ./sound_work/output_cinema_master.mp4
```
> 也可直接跑内置快速预设：`--preset concrete_rain` 或 `--preset interstellar_blackhole`。

---

## 第三步：自动院线响度与听感体检门（必跑）

成片封完后，立刻运行 4 项自动化听感体检（检查综合响度 LUFS、防削波 True Peak `≤ -1.0 dBTP`、前 2 秒防乱糊轰头 BGM、动态呼吸感 LRA）：
```bash
python3 scripts/verify_cinema_audio.py --input ./sound_work/output_cinema_master.mp4 --target_lufs -14
```
如果任意一项报 `FAIL` 或 `WARN`，按提示微调 JSON 里对应事件的 `gain_db` 或加一段 1–1.5 秒呼吸留白后 3 秒重跑即可交付。
