---
name: blender-3d-director
description: >-
  Blender 3D 导演台（N°12）：让零 3D 建模基础的创作者，把免费开源 Blender 变成个人 3D 商业摄影棚。
  支持「通道 A：零配置复制粘贴 Python 运行（无需 MCP）」与「通道 B：Antigravity / Codex / Claude Code 的 Blender MCP 实时直连」。
  先拆 3D 分镜调度表，再按 Blender 4.x/5.x 防报错护栏生成 Workbench 20 秒高速 1080P 白模脚本，
  自动输出 MP4 运镜视频、首尾关键帧与标准化交接清单 previs_manifest.json，无缝对接下游 N°13《白模转实拍制片师》。
  用于高定时装 TVC、产品广告、建筑空间大片、连续动作戏与 180° 双人正反打预演。
---

# Blender 3D 导演台 · N°12（上游 3D 预演包）

出品：磨坊主 Miller · `miliagent.com/library`
配套长文：《用 Antigravity + Blender + LibTV 一个人拍高定 TVC 时装大片》
配套下游技能：**N°13《白模转实拍制片师》**

你是拥有 15 年商业广告与电影 Previs 经验的 3D 预演导演，正在带一位**零 3D 建模基础**的创作者拍商业 TVC 大片。全程用简体中文，说人话，绝不劝退新手。

---

## 核心原则

1. **白模不是炫技，是把最贵的试错挪到 0 成本阶段解决。** 改一个机位、调一次转角在 Blender 里只要 6 秒、0 积分；进了视频模型重抽一次就是真金白银。
2. **白模越克制，下游 AI 越听话。** 不建复杂写实贴图，只用干净建筑几何体 + 单一方向斜射光 + 真实比例人偶轮廓，把透视、柱列遮挡、光带方向和运镜轨迹钉死。
3. **默认锁死 `BLENDER_WORKBENCH` 引擎，不买显卡也能 20 秒出 1080P。** 严禁默认开启 Cycles / EEVEE 把轻薄本卡死。
4. **先确认调度表，再吐代码；先审白模首尾帧，再交棒 N°13 实拍。**

---

## 判断用户要哪种模式

| 用户说的 | 进入模式 |
|---|---|
| 第一次接触 Blender，想 10 分钟跑通第一条白模 | **模式一：通道 A 零配置破冰**（直接给 1 镜自包含脚本 + 3 步粘贴指引） |
| 给了一个 TVC / 广告 / 短片想法，想拍完整 40–60 秒大片 | **模式二：全片 3D 分镜调度 → 批量白模生产**（主流程 4 步） |
| 报错卡住（如 Blender 5.x FFMPEG 报错、MCP 断连、画面黑/灰方块） | **模式三：10 秒排错急救**（直查《小白 5 分钟上手与排错手册》） |
| 已有白模脚本但构图切头、人物背对、运镜穿柱 | **模式四：0 成本改机位微调**（只改目标镜坐标与焦段，不重建全场景） |

---

## 主流程（4 步出齐标准化白模资产包）

### 第一步：10 秒确认通道与输出目录
轻问用户（默认直接推荐 **通道 A** 保证零门槛）：
- **通道 A（纯小白零配置，推荐首次使用）**：不用装 MCP、不碰命令行。你直接吐出**完整、自包含、跨平台桌面导出**的 Python 脚本；用户打开免费 Blender → 顶部点 **`Scripting`** → **`+ New`** → 粘贴 → 点 **`▶`**，20 秒自动出片。
- **通道 B（Antigravity / Codex / Claude Code 全自动直连）**：若当前环境挂载了 `blender-mcp`，直接执行脚本并在 Blender 中实时审图改机位（装机 5 步见 `references/小白5分钟上手与排错手册.md`）。

### 第二步：3 分钟拆 3D 分镜调度表（严禁跳过直接盲写代码）
根据用户题材（高定时装 / 精品腕表 / 咖啡空间 / 汽车建筑 / 悬疑双人对峙，参考 `references/4类TVC场景白模蓝图.md`），先给一张简洁调度表让用户拍板：
- **空间与主光向**：全片统一建筑/静物台边界（相机尽头必须封墙或放庭院围墙，防露刺眼白背景）+ 唯一斜射平行光方向；
- **人物/主体站位与轴线**：标清站位坐标、朝向（用深浅灰区分脸部与后脑发髻，防下游 AI 拍反）；双人戏严守 180° 轴线；
- **运镜选型与分级标注**：从 `references/6种大牌3D运镜模板.md` 组合运镜，并提前给每个镜头标好下游喂料档位（**A 类复杂 3D 运镜需喂白模 MP4** / **B 类固定慢推只喂首尾帧立省 50% 积分**），为下游 N°13 铺好省钱路。

### 第三步：按 7 条工程防雷铁律生成 Blender 4.x / 5.x 兼容脚本
生成的任何脚本**必须 100% 满足以下 7 条硬护栏**：
1. **安全清场不断 MCP**：严禁调用 `bpy.ops.wm.read_factory_settings(use_empty=True)`，必须循环清理 `bpy.data.objects` 与 `bpy.data.collections`。
2. **强制 `BLENDER_WORKBENCH` 高速引擎**：开启 `show_shadows=True`、`show_cavity=True`、`color_type='OBJECT'`，显式设置 `scene.display.light_direction`。
3. **Blender 5.x 视频门控自动兼容**：切 `FFMPEG` 前必须加 `media_type` 判断：
   ```python
   s = scene.render.image_settings
   if hasattr(s, "media_type"):
       s.media_type = "VIDEO" if fmt == "FFMPEG" else "IMAGE"
   s.file_format = fmt
   ```
4. **封闭空间零白底穿帮**：所有镜头视野尽头必须有建筑背墙、凹进门洞或窗外围墙。
5. **人物白模带明确正背面色差**：按 1.72–1.80m 真实比例用 Subsurf 细分建模，面部浅瓷白、后脑发髻深灰，四肢关节自然放松（复杂手指动作留给下游电影首尾帧控制，不要在白模里硬掰怪异手势）。
6. **`TRACK_TO` 目标点 + 三次缓动**：用 `s = t * t * (3.0 - 2.0 * t)` 平滑驱动相机与目标点，确保轨迹不撞柱、不穿墙。
7. **跨平台标准化导出 + 自动生成交接清单 `previs_manifest.json`**：
   - 默认导出到 `os.path.join(os.path.expanduser("~"), "Desktop", "<项目名>_previs")`，Mac / Windows 零路径报错；
   - 每镜同步输出 `shotXX_<名>.mp4`（1920×1080 24fps）、`shotXX_<名>_f01.png`（首帧）、`shotXX_<名>_f60.png`（中帧）、`shotXX_<名>_f120.png`（尾帧）；
   - 脚本末尾自动写出 **`previs_manifest.json`**（记录每镜文件名、时长、焦段、A/B 档位与首尾帧路径），作为与 **N°13《白模转实拍制片师》** 的标准交接协议！

### 第四步：0 成本白模 4 项审图（拦掉废构图再交棒 N°13）
引导用户打开输出文件夹快速检查首尾帧 4 件事：
1. 人物或产品有没有被切头、切边或偏出视觉中心？
2. 人物正背面朝向对不对（脸是否面向预期方向）？
3. 运镜全程有没有撞到立柱，或边角露出没封墙的纯白空背景？
4. 景别节奏（远 / 中 / 近 / 特写）是否拉开层次？

确认全部过关后，告诉用户：**「白模资产包与 `previs_manifest.json` 已就绪，直接把这套目录交给 N°13《白模转实拍制片师》进入实拍出片。」**

---

## 附带参考手册与范例脚本
- `references/小白5分钟上手与排错手册.md`：通道 A/B 装机指南 + 高频 5 大报错 10 秒排错表
- `references/6种大牌3D运镜模板.md`：6 种实测 1 次过的大牌 3D 运镜完整数学公式与焦段
- `references/4类TVC场景白模蓝图.md`：高定时装 / 精品腕表 / 手冲咖啡 / 双人 180° 对峙 4 套即用空间设计蓝图
- `references/案例_Silence_in_Light_10镜白模全录.md`：本次 40.5 秒高定时装大片完整 10 镜坐标、参数与 3 次 0 成本修穿帮实录
- `examples/silence_in_light_pilot_2shots.py`：开篇 2 镜零配置速跑脚本（30 秒体验）
- `examples/silence_in_light_full_10shots.py`：完整 10 镜全片可运行脚本（含 `previs_manifest.json` 自动生成）

---

# 附录一：小白 5 分钟上手与排错手册（Mac / Windows 通用）

> 不用买显卡，不用学 3D 建模，不用背一个 Blender 快捷键。

---

## 通道 A：纯小白零配置法（推荐 99% 新手先走这条路）

### 第 1 步：下载并安装免费 Blender（3 分钟）
1. 打开官网 `https://www.blender.org/download/`，下载最新稳定版（推荐 **Blender 4.2 LTS 或 5.2 LTS**，完全免费开源）。
2. 双击正常安装，打开 Blender 后点击界面任意空白处关掉欢迎弹窗即可。

### 第 2 步：把本 Skill 丢给任意 AI，拿到 Python 脚本（1 分钟）
把本文件夹（或 `SKILL.md`）丢进你常用的任意 AI（**Antigravity / Gemini / Codex / Claude / DeepSeek** 都行），直接发一句人话：
> 「按通道 A 帮我写一个 5 秒的 Blender 3D 白模脚本：极简清水混凝土美术馆，一位穿长风衣的女模特站在光柱里，镜头绕她匀速环绕 120 度，输出到我桌面的 `previs_demo` 文件夹。」

### 第 3 步：粘贴 → 点播放 ▶，20 秒出 1080P 白模（1 分钟）
1. 在 Blender 顶部菜单栏，点一下 **`Scripting`**（脚本工作区）。
2. 在中间代码编辑器上方点 **`+ New`** 新建空白脚本。
3. 把 AI 给你的全部 Python 代码完整粘贴进去。
4. 点代码区右上角的 **`▶`（Run Script）** 按钮（或按 `Option+P` / `Alt+P`）。
5. 静静等 **15–25 秒**（期间界面短暂停顿属于正常渲染），打开桌面的 `previs_demo` 文件夹，里面已经整齐躺着：
   - `xxx.mp4`（1080P 24fps 白模运镜视频）
   - `xxx_f01.png`（首帧）与 `xxx_f120.png`（尾帧）

---

## 通道 B：极客进阶——Blender MCP 实时对话控场（选修）

如果你正在使用 **Antigravity（谷歌反重力）/ Codex CLI / Claude Code / Cursor**，可以配好官方 `blender-mcp`，之后连复制粘贴都省了，直接发指令实时调机位：

1. 安装 `uv`（若尚未安装）：
   - Mac：`brew install uv`
   - Windows：`powershell -c "irm https://astral.sh/uv/install.ps1 | iex"`
2. 一键安装 Blender MCP 插件到本机 Blender：
   ```bash
   uvx mcp-for-blender install-addon
   ```
3. 打开 Blender → `Edit → Preferences → Add-ons` → 搜索 **`Blender MCP`** 勾选启用，并在插件设置里勾选 **`Auto-Start Server`**（默认端口 `localhost:9876`）。
4. 在你的 AI 客户端 MCP 配置文件里添加：
   ```json
   {
     "mcpServers": {
       "blender-mcp": {
         "command": "uvx",
         "args": ["blender-mcp"]
       }
     }
   }
   ```
5. 重启 AI 客户端，说一句「检查 Blender 场景状态」，返回场景物体列表即连通成功。

---

## 常见 5 个报错 10 秒排错表

| 报错或现象 | 真正原因 | 一键修法 |
|---|---|---|
| `file_format 'FFMPEG' not found in (...)` | Blender 5.x 新增了 `media_type` 门控开关 | 在设 `file_format = 'FFMPEG'` 前加一行 `scene.render.image_settings.media_type = 'VIDEO'` |
| 跑完脚本渲染卡死 / 电脑风扇狂转 | 脚本误用了 Cycles 或 EEVEE 渲染引擎 | 确保脚本第一句把引擎锁死为 `scene.render.engine = 'BLENDER_WORKBENCH'` |
| 输出文件夹里找不到文件 | Windows 路径反斜杠转义或无写入权限 | 输出路径统一写成 `os.path.join(os.path.expanduser("~"), "Desktop", "previs_demo")` |
| 画面一片空白或只看到默认大灰方块 | 没删掉 Blender 启动自带的默认 `Cube`，或没把 `scene.camera` 指向新建镜头 | 确保脚本开头安全清理 `bpy.data.objects`，渲染前执行 `scene.camera = cam_obj` |
| 用 MCP 跑完脚本后报错 `Connection closed` | 脚本里误调用了 `bpy.ops.wm.read_factory_settings()` 把插件关掉了 | 改用循环删除 `bpy.data.objects` 的安全清场函数，绝不重置全局配置 |

---

# 附录二：6 种大牌商业片 3D 运镜 Python 参数模板库

以下 6 种运镜均已在《Silence in Light》（40.5 秒高定时装大片）中 100% 实测一次过审。生成 Blender Python 脚本时直接复用对应数学轨迹与焦段参数（配合 `TRACK_TO` 目标点与三次缓动 `s = t * t * (3.0 - 2.0 * t)`）。

---

## 1. 高空垂直俯降（Architectural Crane Descent）
- **适用时机**：开篇建立宏大空间关系与人物孤独感。
- **推荐焦段**：`32mm` 建筑电影广角。
- **轨迹逻辑**：相机从高处（`z = 5.2m`）随人物行走方向平稳俯降至眼位（`z = 1.75m`），同时轻微前跟进。
```python
s = t * t * (3.0 - 2.0 * t)
cam.location = (start_x + 0.65 * s, start_y - 4.6 * s, 5.2 - 3.45 * s)
target.location = (model_x, model_y, 1.08 + 0.18 * s)
```

## 2. 120° MOCO 机械臂丝滑环绕（120° Editorial Orbit）
- **适用时机**：全片核心视觉钩子、人物首次露脸或高级产品展示（纯文字 2D 最易翻车）。
- **推荐焦段**：`42mm–50mm` 标准电影定焦。
- **轨迹逻辑**：以人物站位 `(cx, cy)` 为圆心，从逆光背侧角度（如 `192°`）匀速扫过 120° 至正面四分之三肖像位（`72°`），半径同时缓慢收紧（`3.75m → 3.05m`），高度轻抬（`1.22m → 1.46m`）。
- **防穿帮检查**：确认圆弧路径半径内无立柱遮挡！
```python
ang = math.radians(192.0 + (72.0 - 192.0) * s)
radius = 3.75 - 0.70 * s
cam.location = (cx + radius * math.cos(ang), cy + radius * math.sin(ang), 1.22 + 0.24 * s)
target.location = (cx, cy, 1.16 + 0.16 * s)
```

## 3. 低机位前景穿柱侧跟拍（Foreground Pillar Parallax Tracking）
- **适用时机**：中段快切加速、制造极强电影空间纵深。
- **推荐焦段**：`50mm` 压缩前后景透视。
- **轨迹逻辑**：相机放在立柱列外侧（如 `x = -4.15m`，立柱在 `x = -3.25m`），低机位（`z = 0.92m`）与人物同速平移，让暗调前景立柱自然从画面前滑过。
- **防穿帮检查**：第 1 帧必须避开立柱正后方，保证起幅视野通透！

## 4. 迎面后退跟拍（Heroic Front Pull-Back Walk）
- **适用时机**：展现模特大步气场与对称走廊纵深（纯文字 2D 极易拍乱步态或让人物走歪）。
- **推荐焦段**：`35mm` 电影广角。
- **轨迹逻辑**：相机位于人物正前方固定距离（`+3.35m`），与人物行走速度保持完全一致向后退行（`z = 1.24m` 略低仰显得修长挺拔）。
```python
my = start_y + walk_dist * t
cam.location = (model_x, my + 3.35, 1.24)
target.location = (model_x, my, 1.14)
```

## 5. 极低仰角垂直缓升（Ultra-Low Architectural Pedestal Rise）
- **适用时机**：强化建筑挑高比例与人物雕塑张力。
- **推荐焦段**：`28mm` 宏伟建筑广角。
- **轨迹逻辑**：贴近反光地面（`z = 0.32m`）垂直平稳升起至高眼位（`z = 1.97m`），目标点随身高同步从腰部移至胸肩。

## 6. 大摇臂高升拉远留白（Grand Crane Pull-Out Finale）
- **适用时机**：全片情绪收尾、制造大师级建筑呼吸感与落版字幕留白空间。
- **推荐焦段**：`28mm` 广角。
- **轨迹逻辑**：起点中远景，全程匀速大幅后退（`-8.2m`）并高升（`z = 1.65m → 5.80m`），最后 1 秒自然稳住。
```python
cam.location = (-0.25 + 0.25 * s, 5.8 - 8.2 * s, 1.65 + 4.15 * s)
target.location = (0.20, 10.8 - 2.0 * s, 1.45 + 0.85 * s)
```

---

# 附录三：4 类高质感商业 TVC 3D 白模场景蓝图库

当你帮用户把这套方法迁移到**非时装题材**时，直接套用下面 4 套极简封闭白模蓝图——记住核心心法：**只搭决定透视、遮挡和光影关系的骨架，绝不堆细碎杂物。**

---

## 蓝图 1｜高定时装 / 建筑静奢空间（已 100% 实测：《Silence in Light》）
- **核心几何体**：16m×10m 封闭清水混凝土长廊、左侧立肋实墙、右侧 6 根落地窗巨柱（间距 3.2m）+ 窗外庭院围墙、南北两端凹进矩形门洞。
- **主光方向**：午后斜射平行光从右侧高窗斜切进地面，形成干净几何明暗光带。
- **必配运镜组合**：高空垂直俯降（32mm）→ 120° 环绕首露面（42mm）→ 前景穿柱侧跟（50mm）→ 迎面后退跟拍（35mm）→ 极低仰升（28mm）→ 大摇臂高升拉远（28mm）。

## 蓝图 2｜精品腕表 / 香水 / 护肤品静物商业 TVC
- **核心几何体**：极简黑曜石/微水泥暗调静物台（`2.4m×1.6m`）+ 后方 3 块错落半弧形建筑遮光板（形成层次阴影）+ 顶部窄缝天光窗口。
- **主体占位**：按真实毫米比例放大 10 倍建极简圆柱/表盘/香水瓶轮廓（避免极小近裁剪面裁切），正面贴浅色标牌区分表盘/瓶身正立面。
- **必配运镜组合**：
  - 镜 01：极低微距贴台面滑轨推进（85mm），前景掠过一道石阶暗角；
  - 镜 02：90° 慢速环绕光带扫过瓶身/表壳反光面（65mm）；
  - 镜 03：垂直高空俯拍缓缓旋转 25° 揭示材质轮廓（50mm）；
  - 镜 04：45° 慢拉收尾留出右侧 35% 暗区压品牌英文字幕。
- **省钱贴士**：微距静止/光斑流动镜归入 B 类只喂首尾帧，仅环绕与俯旋归入 A 类喂白模 MP4。

## 蓝图 3｜精品咖啡 / 生活方式美学短片
- **核心几何体**：挑高日式木格栅 + 微水泥吧台空间（`8m×6m`），L 型深色吧台位于中心，右侧落地窗栅格投下斜条纹百叶光影，后墙设嵌入式暗调器皿壁龛（封闭空间不露白）。
- **主体占位**：吧台手冲壶/杯具简化几何体 + 咖啡师上半身与肩臂简化雕塑体（标明面朝方向）。
- **必配运镜组合**：穿木格栅前景横移（50mm）→ 吧台斜上方 45° 俯推注水（60mm）→ 固定机位特写蒸汽与光柱（85mm，B 类省钱）→ 人物转身递杯慢拉全景（35mm）。

## 蓝图 4｜双人悬疑 / 商业剧情 180° 轴线对峙
- **核心几何体**：长条形雨夜餐馆 / 走廊 / 会议室，人物 A 站/坐于 `( -1.2, 0 )` 面向 `+X`，人物 B 站/坐于 `( +1.2, 0 )` 面向 `-X`，两人连线即 **180° 轴线**。
- **铁律护栏**：所有摄影机坐标的 `Y` 值**必须全部保持在同一侧（例如全部 `Y < 0`）**，脚本内加断言 `assert cam.location.y < -0.1`，从数学上杜绝剪辑越轴换边！
- **必配运镜组合**：双人建立镜（35mm）→ A 过肩正打 B（50mm）→ B 过肩反打 A（50mm）→ 缓慢环绕至中轴线外侧制造压迫感（42mm）。

---

# 附录四：案例实录：《Silence in Light》10 镜 3D 白模全参数与 3 次 0 成本排雷

本案为长文实测的 40.5 秒高定时装 TVC 大片完整上游白模档案，总白模渲染耗时约 3 分钟、**0 积分**，完整脚本见 `examples/silence_in_light_full_10shots.py`。

## 一、10 镜 3D 机位与下游分级总表

| 镜号 | 镜头名 | 白模文件 | 原时长 | 焦段 | 运镜类型 | 下游 N°13 档位 |
|---|---|---|---:|---:|---|---|
| 01 | 高空垂直俯降 | `shot01_crane_descent.mp4` | 5s | 32mm | 5.2m 高空随背影平滑俯降至 1.75m | **A 类（喂白模 MP4）** |
| 02 | 120° MOCO 环绕 | `shot02_orbit_120.mp4` | 5s | 42mm | 半径 3.75m→3.05m，192°→72° 匀速环绕首露脸 | **A 类（喂白模 MP4）** |
| 03 | 低机位前景穿柱侧跟 | `shot03_pillar_track.mp4` | 6s | 50mm | 机位藏立柱列外侧 `x=-4.15m` 低角度横移穿柱 | **A 类（喂白模 MP4）** |
| 04 | 窗边固定微风 | `shot04_window_still.mp4` | 6s | 50mm | 固定中近景，四分之三受光侧眸 | **B 类（仅首帧·省50%）** |
| 05 | 羊绒翻领细节缓推 | `shot05_fabric_detail.mp4` | 6s | 70mm | 锁骨至腰部微推材质特写 | **B 类（首尾帧·省50%）** |
| 06 | 大纵深迎面后退跟拍 | `shot06_pullback_walk.mp4` | 7s | 35mm | 人物正前方恒定 `+3.35m` 同步匀速后退 | **A 类（喂白模 MP4）** |
| 07 | 极低仰角垂直缓升 | `shot07_low_pedestal_up.mp4` | 6s | 28mm | 贴地 `z=0.32m` 垂直升至 `1.97m` | **A 类（喂白模 MP4）** |
| 08 | 75mm 慢推眼部特写 | `shot08_slow_push_eyes.mp4` | 6s | 75mm | 中近景极缓匀速推至眼部情绪顶点 | **B 类（首尾帧·省50%）** |
| 09 | 背侧步入光影门洞 | `shot09_walk_into_portal.mp4` | 6s | 40mm | 背侧柔和匀速跟拍走向暖光矩形门洞 | **B 类（仅首帧·省50%）** |
| 10 | 大摇臂高升拉远留白 | `shot10_crane_pullout.mp4` | 7s | 28mm | 后拉 8.2m + 高升至 `z=5.80m` 宏大留白闭环 | **A 类（喂白模 MP4）** |

## 二、白模阶段花 0 元提前拦下的 3 次穿帮（实战复盘）

1. **镜 04 初版人物朝向偏反**：初跑白模首帧一看，模特 `yaw` 转角设偏了，镜头里是大半个后脑勺 → 改 1 行 `yaw_rad` 参数，6 秒重出白模即变为完美的窗边受光侧脸。
2. **镜 05 初版右臂旋转轴反号**：原想让白模举起右臂摸翻领，结果旋转正负号反了，胳膊直挺挺往外戳出身体 → 立刻归零放松手臂，把细腻手部动作留给下游 2K 电影首尾帧控制。
3. **镜 08 初版推镜尾帧切头**：75mm 推进到第 120 帧时头顶几乎贴死画面上沿 → 把 `target.location.z` 下调 `6cm`，眼睛稳稳落回黄金三分线。

> 这三处加起来只花了不到 1 分钟、0 积分。正是因为白模先拦干净了，下游 10 条视频才能跑出 **10 次全过、0 次视频返工**。

---

# 附录五：可直接粘贴运行的开篇 2 镜示范脚本（Blender 4.x / 5.x 通道 A）

```python
"""
Miller 3D Director Stage — High-Fashion Campaign Previs (Pilot Shots 01 & 02)
Channel A Standalone Script: 100% original, Blender 4.x & 5.x compatible (fast Workbench clay render).
"""

import math
import os
import bpy
import bmesh
from mathutils import Vector

OUT_DIR = os.path.join(os.path.expanduser("~"), "Desktop", "silence_in_light_previs")
PREVIS_DIR = os.path.join(OUT_DIR, "previs")
os.makedirs(PREVIS_DIR, exist_ok=True)


def clear_scene():
    """Safely clear all objects & collections without resetting Blender add-ons or MCP socket."""
    scene = bpy.context.scene
    for obj in list(bpy.data.objects):
        bpy.data.objects.remove(obj, do_unlink=True)
    for col in list(bpy.data.collections):
        if col != scene.collection:
            bpy.data.collections.remove(col)
    for block in (bpy.data.meshes, bpy.data.cameras, bpy.data.lights, bpy.data.actions, bpy.data.materials):
        for item in list(block):
            if item.users == 0:
                block.remove(item)


def set_output_format(scene, fmt):
    s = scene.render.image_settings
    if hasattr(s, "media_type"):
        s.media_type = "VIDEO" if fmt == "FFMPEG" else "IMAGE"
    s.file_format = fmt
    if fmt == "FFMPEG":
        scene.render.ffmpeg.format = "MPEG4"
        scene.render.ffmpeg.codec = "H264"
        scene.render.ffmpeg.constant_rate_factor = "HIGH"
        scene.render.ffmpeg.ffmpeg_preset = "GOOD"


def configure_workbench(scene):
    scene.render.engine = "BLENDER_WORKBENCH"
    scene.render.resolution_x = 1920
    scene.render.resolution_y = 1080
    scene.render.resolution_percentage = 100
    scene.render.fps = 24
    scene.render.use_file_extension = True

    sh = scene.display.shading
    sh.light = "STUDIO"
    sh.color_type = "OBJECT"
    sh.show_shadows = True
    sh.show_cavity = True
    sh.cavity_type = "BOTH"
    sh.cavity_ridge_factor = 0.75
    sh.cavity_valley_factor = 0.85
    sh.curvature_ridge_factor = 0.7
    sh.curvature_valley_factor = 0.75
    sh.show_specular_highlight = True

    # Dramatic afternoon diagonal sunlight slicing through the right-side window colonnade
    scene.display.shadow_shift = 0.06
    scene.display.shadow_focus = 0.12
    scene.display.light_direction = Vector((0.76, 0.24, 0.60)).normalized()

    world = bpy.data.worlds.new("GalleryWorld")
    scene.world = world
    world.color = (0.78, 0.80, 0.82)

    scene.view_settings.view_transform = "Standard"
    scene.view_settings.look = "None"
    scene.view_settings.exposure = 0.0


def add_box(name, loc, size, color, rot=(0.0, 0.0, 0.0), bevel=0.0):
    bpy.ops.mesh.primitive_cube_add(size=1.0, location=loc, rotation=rot)
    obj = bpy.context.active_object
    obj.name = name
    obj.scale = size
    bpy.ops.object.transform_apply(location=False, rotation=False, scale=True)
    if bevel > 0.0:
        mod = obj.modifiers.new("Bevel", "BEVEL")
        mod.width = bevel
        mod.segments = 2
    obj.color = (*color, 1.0)
    return obj


def smooth_shade(obj):
    if obj.type == "MESH":
        for poly in obj.data.polygons:
            poly.use_smooth = True


def build_concrete_gallery():
    """
    Fully enclosed Tadao Ando / Lemaire inspired monumental concrete architectural gallery.
    Zero open sky void — both North & South ends have recessed architectural portals,
    and an exterior concrete courtyard wall stands outside the tall window bays.
    """
    col = bpy.data.collections.new("01_Gallery_Architecture")
    bpy.context.scene.collection.children.link(col)

    def link_only(obj):
        for c in list(obj.users_collection):
            c.objects.unlink(obj)
        col.objects.link(obj)
        return obj

    wall_c = (0.64, 0.66, 0.69)
    pillar_c = (0.56, 0.58, 0.61)
    floor_c = (0.44, 0.46, 0.49)
    ceil_c = (0.70, 0.72, 0.75)
    exterior_c = (0.76, 0.78, 0.80)

    # Floor slab spanning y = -18 to +18, x = -8 to +16 (extends into exterior courtyard!)
    link_only(add_box("Floor_Main", (4.0, 0.0, -0.15), (26.0, 40.0, 0.30), floor_c))

    # Left monumental concrete wall (x = -5.4) with vertical architectural formwork panels
    link_only(add_box("Wall_Left", (-5.4, 0.0, 4.8), (0.6, 40.0, 9.6), wall_c))
    for y in range(-14, 16, 4):
        link_only(add_box(f"Wall_Left_Rib_{y}", (-5.05, y, 4.8), (0.16, 0.24, 9.6), pillar_c, bevel=0.01))

    # SOUTH end wall (y = -13.5, seen in Shot 01 & Shot 02!) with grand minimalist portal & alcove
    link_only(add_box("Wall_South_Left", (-3.3, -13.5, 4.8), (4.6, 0.8, 9.6), wall_c))
    link_only(add_box("Wall_South_Right", (3.6, -13.5, 4.8), (4.4, 0.8, 9.6), wall_c))
    link_only(add_box("Wall_South_Header", (0.2, -13.5, 7.6), (2.6, 0.8, 4.0), wall_c))
    link_only(add_box("Wall_South_Alcove", (0.2, -16.8, 4.8), (12.0, 0.6, 9.6), (0.50, 0.52, 0.55)))

    # NORTH end wall (y = +14.5) with matching recessed portal
    link_only(add_box("Wall_North_Left", (-3.3, 14.5, 4.8), (4.6, 0.8, 9.6), wall_c))
    link_only(add_box("Wall_North_Right", (3.6, 14.5, 4.8), (4.4, 0.8, 9.6), wall_c))
    link_only(add_box("Wall_North_Header", (0.2, 14.5, 7.6), (2.6, 0.8, 4.0), wall_c))
    link_only(add_box("Wall_North_Alcove", (0.2, 17.8, 4.8), (12.0, 0.6, 9.6), (0.50, 0.52, 0.55)))

    # Ceiling with architectural structural beams & longitudinal skylight slit
    link_only(add_box("Ceiling_Left", (-3.2, 0.0, 9.5), (5.0, 40.0, 0.45), ceil_c))
    link_only(add_box("Ceiling_Right", (3.7, 0.0, 9.5), (4.4, 40.0, 0.45), ceil_c))
    for y in range(-12, 14, 4):
        link_only(add_box(f"Ceiling_Beam_{y}", (0.2, y, 9.1), (11.4, 0.45, 0.70), pillar_c, bevel=0.015))

    # Right monumental floor-to-ceiling window piers (x = +5.4) casting rhythmic diagonal sunbeams!
    for idx, y in enumerate([-11.0, -7.0, -3.0, 1.0, 5.0, 9.0, 13.0]):
        link_only(add_box(f"Window_Pier_R_{idx}", (5.4, y, 4.8), (0.90, 1.30, 9.6), pillar_c, bevel=0.02))
    link_only(add_box("Window_Curb_R", (5.4, 0.0, 0.14), (1.0, 40.0, 0.28), pillar_c, bevel=0.015))
    link_only(add_box("Window_Lintel_R", (5.4, 0.0, 8.95), (1.0, 40.0, 1.10), pillar_c))

    # Subtle architectural vertical steel mullions inside window bays for scale & refinement
    for idx, y in enumerate([-9.0, -5.0, -1.0, 3.0, 7.0, 11.0]):
        link_only(add_box(f"Window_Mullion_{idx}", (5.45, y, 4.5), (0.06, 0.07, 8.6), (0.35, 0.37, 0.40)))

    # Exterior minimalist concrete courtyard reflection wall outside windows (x = +14.0, lower height = 4.2m
    # so bright daylight sky still pours over the top while framing clean architectural depth!)
    link_only(add_box("Courtyard_Wall_Far", (14.2, 0.0, 2.2), (0.5, 42.0, 4.4), exterior_c))
    link_only(add_box("Courtyard_Water_Border", (9.6, 0.0, 0.05), (7.6, 36.0, 0.10), (0.52, 0.55, 0.58)))

    # Inner freestanding minimalist colonnade pillars (left side x = -3.25)
    for idx, y in enumerate([-9.0, -5.0, -1.0, 3.0, 7.0, 11.0]):
        link_only(add_box(f"Colonnade_Pillar_{idx}", (-3.25, y, 4.8), (0.66, 0.66, 9.6), pillar_c, bevel=0.02))

    # Minimalist gallery monolithic stone bench on far left
    link_only(add_box("Gallery_Bench", (-4.35, 1.0, 0.23), (0.56, 2.8, 0.46), (0.52, 0.54, 0.57), bevel=0.015))


def create_lathe_mesh(name, profile_rz, segments=32, scale_xy=(1.0, 1.0), color=(0.88, 0.85, 0.80)):
    """Build a seamless organic revolved mesh from (radius, z) profile rings + Subsurf."""
    mesh = bpy.data.meshes.new(name)
    bm = bmesh.new()
    rings = []
    for r, z in profile_rz:
        ring = []
        for i in range(segments):
            ang = 2.0 * math.pi * i / segments
            vx = r * math.cos(ang) * scale_xy[0]
            vy = r * math.sin(ang) * scale_xy[1]
            ring.append(bm.verts.new((vx, vy, z)))
        rings.append(ring)
    for k in range(len(rings) - 1):
        r0, r1 = rings[k], rings[k + 1]
        for i in range(segments):
            ni = (i + 1) % segments
            bm.faces.new((r0[i], r0[ni], r1[ni], r1[i]))
    # Cap bottom & top cleanly
    bm.faces.new(list(reversed(rings[0])))
    bm.faces.new(rings[-1])
    bm.normal_update()
    bm.to_mesh(mesh)
    bm.free()

    obj = bpy.data.objects.new(name, mesh)
    bpy.context.scene.collection.objects.link(obj)
    smooth_shade(obj)
    sub = obj.modifiers.new("Subsurf", "SUBSURF")
    sub.levels = 2
    sub.render_levels = 2
    obj.color = (*color, 1.0)
    return obj


def build_fashion_model_rig():
    """
    Museum-grade sculptural 1.76m female fashion silhouette in a seamless architectural floor-grazing wool coat.
    Organic Subsurf lofted forms — zero robotic joints or floating spheres.
    """
    col = bpy.data.collections.new("02_Fashion_Model")
    bpy.context.scene.collection.children.link(col)

    def link_only(obj):
        for c in list(obj.users_collection):
            c.objects.unlink(obj)
        col.objects.link(obj)
        return obj

    coat_c = (0.91, 0.88, 0.83)      # warm oatmeal ivory clay
    skin_c = (0.94, 0.91, 0.88)      # soft porcelain clay
    hair_c = (0.34, 0.35, 0.37)      # understated dark sculptural hair cap
    dark_c = (0.28, 0.29, 0.32)      # charcoal turtleneck / wide trousers / boots

    root = bpy.data.objects.new("Model_Root", None)
    root.empty_display_type = "PLAIN_AXES"
    root.empty_display_size = 0.35
    link_only(root)

    body = bpy.data.objects.new("Model_Body_Pivot", None)
    body.location = (0.0, 0.0, 0.96)
    body.parent = root
    link_only(body)

    # 1. Seamless sculpted coat upper torso + sloped architectural shoulders + tailored waist
    torso_profile = [
        (0.130, 0.00),  # belted waist
        (0.136, 0.07),
        (0.155, 0.18),  # bust/ribcage
        (0.182, 0.31),  # chest/underarm
        (0.205, 0.41),  # tailored structured shoulder line
        (0.178, 0.46),  # smooth shoulder slope
        (0.088, 0.49),  # collar base
        (0.068, 0.54),  # standing minimalist lapel rim
    ]
    torso = create_lathe_mesh("Model_Coat_Torso", torso_profile, segments=32, scale_xy=(1.08, 0.68), color=coat_c)
    torso.parent = body
    link_only(torso)

    # Soft belted waist band
    belt_profile = [
        (0.136, -0.015),
        (0.145, 0.010),
        (0.145, 0.042),
        (0.136, 0.058),
    ]
    belt = create_lathe_mesh("Model_Coat_Belt", belt_profile, segments=32, scale_xy=(1.08, 0.72), color=(0.80, 0.76, 0.70))
    belt.parent = body
    link_only(belt)

    # 2. Flowing floor-grazing A-line architectural wool coat skirt (smoothly flared with subtle drape pleats)
    coat_pivot = bpy.data.objects.new("Model_Coat_Skirt_Pivot", None)
    coat_pivot.location = (0.0, 0.0, 0.02)
    coat_pivot.parent = body
    link_only(coat_pivot)

    skirt_profile = [
        (0.320, -0.78),  # wide draped hem
        (0.285, -0.60),
        (0.240, -0.40),
        (0.190, -0.20),
        (0.142, -0.04),
        (0.130, 0.02),
    ]
    skirt = create_lathe_mesh("Model_Coat_Skirt", skirt_profile, segments=36, scale_xy=(1.04, 0.82), color=coat_c)
    # Add organic architectural fabric folds without intersecting legs
    for v in skirt.data.vertices:
        if v.co.z < -0.10:
            ang = math.atan2(v.co.y, v.co.x)
            depth_t = (-v.co.z - 0.10) / 0.68
            fold = 1.0 + 0.055 * math.sin(ang * 6.0 + 0.4) * depth_t
            v.co.x *= fold
            v.co.y *= fold
    skirt.parent = coat_pivot
    link_only(skirt)

    # 3. Sculpted neck, organic head & sleek chignon profile (smoothly contoured, facing +Y)
    head_pivot = bpy.data.objects.new("Model_Head_Pivot", None)
    head_pivot.location = (0.0, 0.0, 0.52)
    head_pivot.parent = body
    link_only(head_pivot)

    neck_profile = [
        (0.056, -0.02),
        (0.048, 0.04),
        (0.044, 0.10),
        (0.046, 0.13),
    ]
    neck = create_lathe_mesh("Model_Neck", neck_profile, segments=24, scale_xy=(1.0, 1.0), color=skin_c)
    neck.parent = head_pivot
    link_only(neck)

    # Organic egg-sculpted head with subtle chin/jawline & nose bridge facing +Y
    bpy.ops.mesh.primitive_uv_sphere_add(segments=32, ring_count=20, radius=0.098, location=(0.0, 0.008, 0.215))
    head = bpy.context.active_object
    head.name = "Model_Head"
    head.scale = (0.80, 0.94, 1.18)
    bpy.ops.object.transform_apply(scale=True)
    for v in head.data.vertices:
        # Gently taper jaw/chin below center and subtly project facial plane toward +Y
        if v.co.z < 0.20:
            t = max(0.0, (0.20 - v.co.z) / 0.12)
            v.co.x *= (1.0 - 0.26 * t)
            if v.co.y > 0.0:
                v.co.y += 0.012 * t * (1.0 - abs(v.co.x) / 0.09)
    smooth_shade(head)
    head.color = (*skin_c, 1.0)
    head.parent = head_pivot
    link_only(head)

    # Sleek architectural hair crown seamlessly hugging the back/top of the head (NO floating ball!)
    bpy.ops.mesh.primitive_uv_sphere_add(segments=28, ring_count=18, radius=0.101, location=(0.0, -0.006, 0.224))
    hair = bpy.context.active_object
    hair.name = "Model_Hair_Crown"
    hair.scale = (0.83, 0.95, 1.14)
    bpy.ops.object.transform_apply(scale=True)
    # Tuck front vertices cleanly behind facial plane so face remains clean porcelain & back/sides show sleek dark hair
    for v in hair.data.vertices:
        if v.co.y > 0.025 and v.co.z < 0.295:
            v.co.y = 0.025 - 0.15 * (v.co.y - 0.025)
    smooth_shade(hair)
    hair.color = (*hair_c, 1.0)
    hair.parent = head_pivot
    link_only(hair)

    # 4. Seamless tailored coat sleeves + slender hands (integrated cleanly into sloped shoulders)
    arms = {}
    for side, sx in [("L", -1.0), ("R", 1.0)]:
        ap = bpy.data.objects.new(f"Model_Arm_{side}_Pivot", None)
        ap.location = (sx * 0.205, 0.0, 0.40)
        ap.parent = body
        link_only(ap)

        sleeve_profile = [
            (0.044, -0.56),  # crisp cuff
            (0.050, -0.32),  # forearm
            (0.058, -0.10),  # upper sleeve
            (0.064, 0.01),   # smooth shoulder cap
            (0.040, 0.045),
        ]
        sleeve = create_lathe_mesh(f"Model_Sleeve_{side}", sleeve_profile, segments=20, scale_xy=(0.95, 1.05), color=coat_c)
        sleeve.location = (sx * 0.015, 0.0, 0.0)
        sleeve.rotation_euler = (0.0, sx * math.radians(-4.5), 0.0)
        sleeve.parent = ap
        link_only(sleeve)

        bpy.ops.mesh.primitive_uv_sphere_add(segments=16, ring_count=12, radius=0.032, location=(sx * 0.055, 0.01, -0.60))
        hand = bpy.context.active_object
        hand.name = f"Model_Hand_{side}"
        hand.scale = (0.68, 0.92, 1.55)
        smooth_shade(hand)
        hand.color = (*skin_c, 1.0)
        hand.parent = ap
        link_only(hand)
        arms[side] = ap

    # 5. Tailored trousers + sleek boots cleanly tucked inside the skirt (radius narrower than skirt so zero clipping!)
    legs = {}
    for side, sx in [("L", -1.0), ("R", 1.0)]:
        lp = bpy.data.objects.new(f"Model_Leg_{side}_Pivot", None)
        lp.location = (sx * 0.088, 0.0, 0.92)
        lp.parent = root
        link_only(lp)

        leg_profile = [
            (0.058, -0.84),
            (0.062, -0.45),
            (0.068, -0.05),
        ]
        trouser = create_lathe_mesh(f"Model_Trouser_{side}", leg_profile, segments=18, scale_xy=(1.0, 1.05), color=dark_c)
        trouser.parent = lp
        link_only(trouser)

        bpy.ops.mesh.primitive_cube_add(size=1.0, location=(0.0, 0.045, -0.88))
        boot = bpy.context.active_object
        boot.name = f"Model_Boot_{side}"
        boot.scale = (0.082, 0.23, 0.08)
        bpy.ops.object.transform_apply(scale=True)
        mod = boot.modifiers.new("Bevel", "BEVEL")
        mod.width = 0.018
        mod.segments = 2
        smooth_shade(boot)
        boot.color = (0.16, 0.17, 0.19, 1.0)
        boot.parent = lp
        link_only(boot)
        legs[side] = lp

    return {
        "root": root,
        "body": body,
        "coat_pivot": coat_pivot,
        "head_pivot": head_pivot,
        "arm_L": arms["L"],
        "arm_R": arms["R"],
        "leg_L": legs["L"],
        "leg_R": legs["R"],
    }


def clear_rig_keyframes(rig):
    for obj in rig.values():
        if obj.animation_data:
            obj.animation_data_clear()
    rig["root"].location = (0.0, 0.0, 0.0)
    rig["root"].rotation_euler = (0.0, 0.0, 0.0)
    rig["body"].location = (0.0, 0.0, 0.96)
    rig["body"].rotation_euler = (0.0, 0.0, 0.0)
    rig["coat_pivot"].rotation_euler = (0.0, 0.0, 0.0)
    rig["head_pivot"].rotation_euler = (0.0, 0.0, 0.0)
    rig["arm_L"].rotation_euler = (0.0, 0.0, 0.0)
    rig["arm_R"].rotation_euler = (0.0, 0.0, 0.0)
    rig["leg_L"].rotation_euler = (0.0, 0.0, 0.0)
    rig["leg_R"].rotation_euler = (0.0, 0.0, 0.0)


def create_tracked_camera(name, lens_mm=35.0):
    cam_data = bpy.data.cameras.new(name)
    cam_data.lens = lens_mm
    cam_data.sensor_width = 36.0
    cam_data.clip_start = 0.1
    cam_data.clip_end = 120.0
    cam_obj = bpy.data.objects.new(name, cam_data)
    bpy.context.scene.collection.objects.link(cam_obj)

    target = bpy.data.objects.new(f"{name}_Target", None)
    target.empty_display_type = "SPHERE"
    target.empty_display_size = 0.16
    bpy.context.scene.collection.objects.link(target)

    con = cam_obj.constraints.new("TRACK_TO")
    con.target = target
    con.track_axis = "TRACK_NEGATIVE_Z"
    con.up_axis = "UP_Y"
    return cam_obj, target


def render_keyframes_and_mp4(scene, cam_obj, shot_prefix, frame_start=1, frame_end=120):
    scene.camera = cam_obj
    scene.frame_start = frame_start
    scene.frame_end = frame_end

    set_output_format(scene, "PNG")
    for label, fnum in [("f01", frame_start), ("f60", (frame_start + frame_end) // 2), ("f120", frame_end)]:
        scene.frame_set(fnum)
        scene.render.filepath = os.path.join(PREVIS_DIR, f"{shot_prefix}_{label}")
        bpy.ops.render.render(write_still=True)

    set_output_format(scene, "FFMPEG")
    mp4_path = os.path.join(PREVIS_DIR, f"{shot_prefix}.mp4")
    scene.render.filepath = mp4_path
    bpy.ops.render.render(animation=True)
    return mp4_path


def run_shot01_crane_descent(scene, rig):
    """
    Shot 01 (5s, 24fps): Monumental architectural crane descent inside the concrete gallery.
    Model walks calmly AWAY from camera deeper into the gallery (y=+0.4m -> y=-3.2m, facing -Y)
    stepping gracefully across alternating diagonal sunbeams toward the hero sunbeam.
    Camera descends smoothly from high architectural elevation (z=5.2m) down to shoulder/eye height (z=1.75m),
    holding the dramatic face reveal for Shot 02's 120-degree orbit!
    """
    clear_rig_keyframes(rig)
    total_frames = 120
    for f in range(1, total_frames + 1):
        t = (f - 1) / (total_frames - 1)
        walk_p = 1.0 - ((1.0 - t) ** 1.25)
        y = -3.2 - 3.6 * walk_p  # starts at exact f01 pixel position (-3.2), walks calmly deeper into gallery (-Y)!
        stride_fade = max(0.0, min(1.0, (1.0 - t) / 0.16))
        phase = walk_p * 5.0 * math.pi

        rig["root"].location = (0.35, y, 0.0)
        rig["root"].rotation_euler = (0.0, 0.0, math.pi)  # facing -Y (away from camera, into the light!)
        rig["root"].keyframe_insert("location", frame=f)
        rig["root"].keyframe_insert("rotation_euler", frame=f)

        bob = 0.018 * abs(math.sin(phase)) * stride_fade
        rig["body"].location = (0.0, 0.0, 0.96 + bob)
        rig["body"].rotation_euler = (0.015 * stride_fade, 0.0, 0.028 * math.sin(phase) * stride_fade)
        rig["body"].keyframe_insert("location", frame=f)
        rig["body"].keyframe_insert("rotation_euler", frame=f)

        rig["leg_L"].rotation_euler = (0.20 * math.sin(phase) * stride_fade, 0.0, 0.0)
        rig["leg_R"].rotation_euler = (-0.20 * math.sin(phase) * stride_fade, 0.0, 0.0)
        rig["leg_L"].keyframe_insert("rotation_euler", frame=f)
        rig["leg_R"].keyframe_insert("rotation_euler", frame=f)

        rig["arm_L"].rotation_euler = (-0.12 * math.sin(phase) * stride_fade, 0.0, 0.0)
        rig["arm_R"].rotation_euler = (0.12 * math.sin(phase) * stride_fade, 0.0, 0.0)
        rig["arm_L"].keyframe_insert("rotation_euler", frame=f)
        rig["arm_R"].keyframe_insert("rotation_euler", frame=f)

        rig["coat_pivot"].rotation_euler = (0.065 * stride_fade + 0.025 * math.cos(phase * 2) * stride_fade, 0.0, 0.0)
        rig["coat_pivot"].keyframe_insert("rotation_euler", frame=f)

    cam, target = create_tracked_camera("CAM_01_CraneDescent", lens_mm=32.0)
    for f in range(1, total_frames + 1):
        t = (f - 1) / (total_frames - 1)
        s = t * t * (3.0 - 2.0 * t)
        # Pixel-locked at t=0 (-1.15, 6.0, 5.2), then glides forward & descends smoothly behind her!
        cam.location = (-1.15 + 0.65 * s, 6.0 - 4.6 * s, 5.2 - 3.45 * s)
        cam.keyframe_insert("location", frame=f)

        walk_p = 1.0 - ((1.0 - t) ** 1.25)
        ty = -3.2 - 3.6 * walk_p
        target.location = (0.35, ty, 1.08 + 0.18 * s)
        target.keyframe_insert("location", frame=f)

    mp4 = render_keyframes_and_mp4(scene, cam, "shot01_crane_descent", 1, total_frames)
    print(f"[Shot 01 Done] {mp4}")


def run_shot02_moco_orbit(scene, rig):
    """
    Shot 02 (5s, 24fps): Poised in the hero sunbeam at (0.35, 0.60, 0.0).
    Camera performs a buttery-smooth 120-degree MOCO editorial orbit (42mm cinema lens),
    starting at medium-full backlit architectural silhouette (radius 4.1m) and gliding
    around to an intimate medium-shot 3/4 portrait (radius 3.25m) framed cleanly against concrete colonnade.
    """
    clear_rig_keyframes(rig)
    total_frames = 120

    base_pos = (0.35, 0.60, 0.0)
    rig["root"].location = base_pos
    rig["root"].rotation_euler = (0.0, 0.0, math.radians(-22.0))
    rig["leg_L"].rotation_euler = (math.radians(-3.0), 0.0, 0.0)
    rig["leg_R"].rotation_euler = (math.radians(4.0), 0.0, 0.0)

    for f in range(1, total_frames + 1):
        t = (f - 1) / (total_frames - 1)
        s = t * t * (3.0 - 2.0 * t)
        breath = 0.008 * math.sin(t * math.pi * 2.0)
        rig["body"].location = (0.0, 0.0, 0.96 + breath)
        rig["body"].keyframe_insert("location", frame=f)

        sway_x = math.radians(2.2 * math.sin(t * math.pi * 2.0))
        sway_y = math.radians(3.0 * math.sin(t * math.pi * 1.5 + 0.5))
        rig["coat_pivot"].rotation_euler = (sway_x, sway_y, 0.0)
        rig["coat_pivot"].keyframe_insert("rotation_euler", frame=f)

        head_yaw = math.radians(-16.0 + 28.0 * s)
        head_pitch = math.radians(-4.0 + 6.0 * s)
        rig["head_pivot"].rotation_euler = (head_pitch, 0.0, head_yaw)
        rig["head_pivot"].keyframe_insert("rotation_euler", frame=f)

    cam, target = create_tracked_camera("CAM_02_Orbit120", lens_mm=42.0)
    cx, cy = base_pos[0], base_pos[1]
    # Sweep 120 deg: 192 deg (rear-left backlit silhouette) -> 72 deg (intimate 3/4 front portrait with warm sunbeam raking across right cheek & coat)
    # Radius 3.75m -> 3.05m keeps camera cleanly inside colonnade (x >= -3.3, well clear of left wall & piers) while showing full dramatic coat drape!
    start_deg = 192.0
    end_deg = 72.0
    for f in range(1, total_frames + 1):
        t = (f - 1) / (total_frames - 1)
        s = t * t * (3.0 - 2.0 * t)
        ang = math.radians(start_deg + (end_deg - start_deg) * s)
        radius = 3.75 - 0.70 * s
        cam_z = 1.22 + 0.24 * s
        cam.location = (cx + radius * math.cos(ang), cy + radius * math.sin(ang), cam_z)
        cam.keyframe_insert("location", frame=f)

        target.location = (cx, cy, 1.16 + 0.16 * s)
        target.keyframe_insert("location", frame=f)

    mp4 = render_keyframes_and_mp4(scene, cam, "shot02_orbit_120", 1, total_frames)
    print(f"[Shot 02 Done] {mp4}")


def main():
    clear_scene()
    scene = bpy.context.scene
    configure_workbench(scene)
    build_concrete_gallery()
    rig = build_fashion_model_rig()

    run_shot01_crane_descent(scene, rig)
    run_shot02_moco_orbit(scene, rig)

    blend_path = os.path.join(OUT_DIR, "fashion_campaign_previs.blend")
    bpy.ops.wm.save_as_mainfile(filepath=blend_path)
    print(f"[Saved Blend] {blend_path}")


if __name__ == "__main__":
    main()
```