# 跨平台执行适配手册（LibTV CLI / 即梦 CLI / 可灵 / 网页端通用）

本套工作流的逻辑完全中立——上游输入永远是 **Blender 白模 MP4 + 首尾帧 PNG**，下游只需要按你手头的工具替换对应的提交命令或上传步骤。

---

## 适配器 1：LibTV CLI（全自动实测验证模板）

### 1. 初始化项目画布并上传白模
```bash
libtv project create "高定时装大片 · Blender白模实测" -w 0
libtv project use <projectUuid>

libtv upload -f previs/shot02_orbit_120_f01.png "02_白模首帧_镜02"
libtv upload -f previs/shot02_orbit_120_f120.png "02_白模尾帧_镜02"
libtv upload -f previs/shot02_orbit_120.mp4 "02_白模视频_镜02"
```

### 2. 生成人物设定卡与 2K 电影首尾帧（`Seedream 5.5`）
```bash
# 人物三视图设定卡（text2image）
libtv node create -t image "00_模特与高定服装设定卡" \
  -s model="Seedream 5.5" -s quality=2K -s ratio=16:9 -s count=1 \
  --prompt "<三视图人物与服装提示词>" -r

# 白模转 2K 电影首帧（image2image，务必把白模放图1、设定卡放图2）
libtv node create -t image "02_电影首帧_镜02" \
  --left <白模首帧ID> --left <设定卡ID> \
  -s model="Seedream 5.5" -s modeType=image2image -s quality=2K -s ratio=16:9 -s count=1 \
  --prompt "严格保持图1白模构图与透视，还原图2人物与服装……<风格锚>" -r
```

### 3. 分级跑 480P 样片（`Seedance 2.5（样片模式）`）
```bash
# A 类：复杂 3D 运镜（传白模 MP4 视频直驱 + 首尾帧 + 设定卡）
libtv node create -t video "02_试片_镜02_120度环绕" \
  --left <电影首帧ID> --left <电影尾帧ID> --left <白模视频ID> --left <设定卡ID> \
  -s model="Seedance 2.5（样片模式）" -s modeType=mixed2video \
  -s ratio=16:9 -s resolution=480p -s duration=5 -s enableSound=off -s count=1 \
  --prompt "以图1为起幅，严格参照视频1的120度环绕轨迹，精准落幅在图2……<风格锚>" -r

# B 类：固定 / 细节 / 慢推镜（不传白模 MP4，直省 50% 计费时长！）
libtv node create -t video "08_试片_镜08_慢推眼部特写" \
  --left <电影首帧ID> --left <电影尾帧ID> --left <设定卡ID> \
  -s model="Seedance 2.5（样片模式）" -s modeType=mixed2video \
  -s ratio=16:9 -s resolution=480p -s duration=6 -s enableSound=off -s count=1 \
  --prompt "以图1为起幅极慢匀速推近至图2……<风格锚>" -r
```

### 4. 粗剪审片通过后，一键原样直出 1080P 正片 + 完整配乐
```bash
# 零重抽直出 1080P 正片（7 天内有效）
libtv video final -n <过审样片节点ID>

# 无水印下载
libtv download -n <1080P正片节点ID> --watermark false -o deliverables_1080p/

# 生成 60 秒纯器乐高定配乐（ElevenMusic V3，不写作曲家名）
libtv node create -t audio "配乐_高定脉冲弦乐" \
  -s model="ElevenMusic V3" -s duration=60000 -s instrumental=1 \
  --prompt "<按秒描述乐器、BPM、空间混响与情绪曲线>" -r
```

---

## 适配器 2：即梦 CLI / 火山方舟 Seedance / 可灵 / 任意网页端通用替换法

只要你手头的工具支持「图生图参考」与「首尾帧 / 视频参考生视频」，套用完全相同的 4 步结构，仅替换入口参数即可：

| 步骤 | 即梦（Jimeng CLI / 网页） | 可灵（Kling 3.0 / 4.0） | 通用网页端（TapNow / RunningHub 等） |
|---|---|---|---|
| **1. 设定卡** | Seedream 5.5 文生图 2K（16:9 三联） | Kling Image 4.0 文生图 | 任意高一致性写实生图模型 |
| **2. 白模转首尾帧** | 图生图垫 `[白模帧, 设定卡]` | 参考图垫 `[白模帧, 设定卡]` | 上传白模帧 + 设定卡做 I2I 重绘 |
| **3. A 类复杂运镜** | Seedance 全能参考（视频+图片混合） | `Kling 3.0 动作迁移`（首帧+白模MP4） | 选支持参考视频/首尾帧的模式（先 480P/720P 试跑） |
| **4. B 类固定/慢推** | 首尾帧生视频（不传白模 MP4 省钱） | 首尾帧生视频（不传白模 MP4） | 首尾帧模式直出，关闭杂乱音乐 |
