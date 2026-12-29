# 《沙海纪元》科幻美学与零穿帮提示词模板库

> 适用于：Midjourney V8 / 即梦图片 / Nano Banana / Seedance 2.6 / 可灵 4.5
> 替换 `【方括号】` 中的内容即可直接套用。

---

## 1. Patrice Vermette 粗野主义巨物美学（静帧母版）

```text
Cinematic 70mm IMAX still in the production design spirit of Patrice Vermette.
A solitary 【人物，如 robed desert nomad】 standing on a razor-sharp sunlit dune ridge in the lower left foreground (figure occupies less than 12% of frame height).
Towering across the hazy horizon, a colossal brutalist monolithic 【巨构，如 obsidian orbital dreadnought / suspended concrete citadel】 descending silently through towering walls of golden dust.
Materials: raw weathered basalt, matte oxidized iron, wind-scoured sand, zero glossy chrome, zero neon lights.
Lighting: harsh low-angle desert sunlight cutting through dense atmospheric haze, deep natural shadow gradients.
Color palette: warm desert ochre, matte charcoal, desaturated slate sky.
Shot on ARRI Alexa 65, 35mm anamorphic prime, organic film grain, full-bleed 16:9 composition, no black letterbox bars, no text.
```

---

## 2. Territory Studio 去电子化光学 HUD 叠加规范

**不要把 HUD 写进视频生成提示词里**（AI 极易把文字画乱码）。正确做法是视频生成纯净无字画面，在后期按以下规格叠加光学投影文字：

- **字号与字距**：主短句 `28–34px`（4K 下 `56–68px`），细体无衬线（Helvetica Neue Light / Eurostile / DIN Light），字距 `letter-spacing: 0.22em`。
- **发丝刻度线**：`1px` 纯白 `rgba(255,255,255,0.28)` 极简横线 + 极小遥测编号（如 `MONOLITH VII // SECTOR 09 // ATMOSPHERIC SEAL LOCKED`），透明度 `0.38–0.55`。
- **台词克制铁律**：每句不超过 5 个英文词或 10 个中文字，例如：
  - `IRON HAS FALLEN HERE BEFORE`
  - `Ground team deploy`
  - `Static surge in lower cores`
  - `Hull breach`
- **严禁**：蓝色扫描框、绿色代码瀑布、红框感叹号弹窗、渐变发光字。

---

## 3. 核心道具独立工程三视图锁帧模板（治好道具变形）

凡是主角要拿在手里互动的科幻装置，**先独立出这一张图**，再把这张图当作 Reference 喂给视频与分镜：

```text
Industrial sci-fi prop concept turnaround sheet on clean neutral matte gray studio background (#2B2D30).
Three orthographic views (front, side profile, 3/4 isometric detail) of a heavy brutalist 【道具名，如 desert seismic core detonator】.
Design details: matte blackened titanium casing, recessed weathered bronze heat-sink rings, hexagonal heavy grip handle, narrow recessed amber energy vents glowing faintly from deep inside, wind-scratched dust in crevices.
Zero glowing blue holograms, zero toy-like plastic parts, tangible machined weight.
Sharp studio softbox lighting, ultra-detailed mechanical blueprint finish, 16:9 clean layout.
```

---

## 4. 群体士兵统一头盔与盔甲三视图模板（治好头盔跳变）

```text
Military sci-fi trooper costume turnaround sheet on neutral light-gray studio backdrop.
Front, side, and back full-body views plus two enlarged helmet close-ups on the right.
Strict helmet geometry: smooth matte off-white/ash-gray composite dome with a crisp, narrow black T-shaped visor slit (T-Visor), zero horizontal flat slits, zero bulky round domes.
Armor: layered weathered ceramic shoulder plates, heavy pleated dark charcoal combat skirt cloak, dust-worn matte tactical rifle.
Consistent silhouette across all angles, film wardrobe reference photography.
```

---

## 5. 防抽帧原生一镜到底视频提示词模板（Seedance 2.6 / 可灵）

**核心公式**：`[唯一主体与锁死道具] + [单一连续物理动作轨迹] + [单调摄影机运动] + [材质与环境物理反馈] + [负面防穿帮约束]`

```text
[Subject & Locked Prop]: The dust-cloaked desert wanderer gripping the heavy matte obsidian seismic core device (matching reference prop geometry exactly, faint warm amber glow inside recessed vents) with both gloved hands.
[Single Continuous Action]: In one unbroken fluid 5-second motion, the wanderer raises the heavy core overhead, pivots shoulders with real physical weight, and drives the pointed spike straight downward deep into the shifting dune sand. Sand erupts outward around the impact base as the core locks upright.
[Camera]: Tight medium close-up tracking smoothly downward with the plunge of the device, subtle handheld cinema weight, 50mm lens, shallow depth of field.
[Atmosphere]: Swirling golden desert dust catching warm rim light, gritty natural motion blur.
[Constraints]: Strict prop geometry consistency from frame 1 to final frame, zero morphing into thin iron rods, zero sudden cuts, zero slow-motion stuttering, full-bleed 16:9 frame with no black bars.
```

---

## 6. 穿帮返工 3 秒速查表

| 翻车现象 | 真实根因 | 正确修法（只改对应层） |
| :--- | :--- | :--- |
| 科幻装置举到一半变成一根细铁棍 | 仅靠文字描述道具，缺视觉几何锚点 | 停抽视频！先用模板 3 出一张灰底独立道具卡，作为 Reference 重出首帧 |
| 士兵小队前一个镜头方头盔、下一个圆头盔 | 提示词只写了 `sci-fi soldiers` | 用模板 4 锁死 `T-Visor` 三视图，所有群像镜绑定同一张盔甲参考图 |
| 5 秒视频中间突然卡顿/瞬移/脸糊 | 单镜塞了超过 1 个动作，或广角拉扯变形 | 砍掉次要动作，坚持“一镜一动作”，拉近景别到中近景 |
| 剪进 16:9 工程后，某一镜上下冒出黑边 | 模型自动脑补了 2.39:1 宽银幕画幅 | 运行 `scripts/audit_blackbars_and_grade.py` 自动扫描像素黑边并裁回满屏 4K |
| 高潮爆炸听起来像刮黑板刺耳、炸不透 | 3.2 kHz 频段能量堆积 + 爆破前缺少静音对比 | 运行 `scripts/vacuum_blast_mix_template.py` 切出 1.65s 真空抽空并削峰 3.2 kHz |
| 发到 X / 抖音首页缩略图一片纯黑 | 正片前 1 秒从纯黑淡入 | 运行 `scripts/prepend_4k_poster_lossless.py` 无损拼接 1.5s 4K 海报开场 |
