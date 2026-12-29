# Miller Skills

面向 **AI 创作者、AIGC 影视工作流与一人公司（OPC）** 的公开 AI Agent Skills 合集。

本仓库作为公开 Skills 的**唯一代码源头（Single Source of Truth）**，配套我的 X（[@TuyetloanP81840](https://x.com/TuyetloanP81840)）实战长文与个人网站（[miliagent.com](https://miliagent.com)）同步维护。

[![X (Twitter)](https://img.shields.io/badge/X-@TuyetloanP81840-000000?style=flat&logo=x&logoColor=white)](https://x.com/TuyetloanP81840)
[![Website](https://img.shields.io/badge/Website-miliagent.com-111111?style=flat&logo=safari&logoColor=white)](https://miliagent.com)
[![License: MIT](https://img.shields.io/badge/License-MIT-blue.svg)](./LICENSE)

---

## 已收录 Skills 目录

> 首批公开 Skills 正在脱敏整理并陆续上架中（目录数据同步维护在 [`catalog.json`](./catalog.json)，可供网站自动拉取展示）。

| Skill | 目录 | 适用场景 | 配套文章 / 说明 |
| --- | --- | --- | --- |
| *Coming Soon* | `skills/<skill-name>/` | AIGC 影视工作流、X 创作提效与一人公司自动化 | 关注 [@TuyetloanP81840](https://x.com/TuyetloanP81840) 获取最新更新 |

---

## 快速使用

兼容支持标准 `SKILL.md` 规范的 AI Agent（如 Antigravity、Claude Code、Codex、Cursor 等）：

```bash
# 克隆本仓库
git clone https://github.com/tuyetloanpham08-png/miller-skills.git

# 将需要的 Skill 目录复制到你的 Agent skills 目录，例如：
# cp -r miller-skills/skills/<skill-name> ~/.agents/skills/
```

---

## 仓库结构

```text
miller-skills/
├── catalog.json                  # 供个人网站（miliagent.com）自动同步的 Skill 索引清单
├── skills/
│   ├── README.md                 # Skill 编写、脱敏与上架规范
│   └── <skill-name>/
│       ├── SKILL.md              # 必需：包含 name / description frontmatter 与完整指令
│       ├── references/           # 可选：参考资料与示例
│       └── scripts/              # 可选：辅助脚本
└── .github/workflows/
    └── validate-skills.yml       # 自动校验结构完整性与防密钥泄漏扫描
```

---

## 隐私与安全约定

- 本仓库仅收录经人工与 CI 双重检查的**公开可分享版 Skill**。
- 每次提交均由 GitHub Actions 自动校验 `catalog.json`、`SKILL.md` 格式并执行敏感凭据模式扫描，禁止任何 API Key、Token 或私人配置文件入库。

---

## 开源协议

本项目基于 [MIT License](./LICENSE) 开源。欢迎 Star、Fork 或通过 Issue 提出想要的新 Skill 方向。
