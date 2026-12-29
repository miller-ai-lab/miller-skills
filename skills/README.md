# Skills 收录与上架规范

每个公开 Skill 放在 `skills/<skill-name>/` 独立目录下（统一使用小写连字符 `kebab-case` 命名），并满足以下要求：

## 1. 必备文件：`SKILL.md`

开头必须包含标准 YAML frontmatter：

```markdown
---
name: your-skill-name
description: 一句话说明这个 Skill 解决什么问题、什么时候触发使用。
---

# Skill 标题

（清晰的操作流程、输入要求、输出规范与示例）
```

## 2. 同步登记：`catalog.json`

上架新 Skill 时，在根目录 `catalog.json` 的 `skills` 数组中追加一条元数据，供 [miliagent.com](https://miliagent.com) 自动拉取展示：

```json
{
  "id": "your-skill-name",
  "title": "中文显示名",
  "summary": "一句话亮点介绍",
  "category": "aigc-film",
  "path": "skills/your-skill-name",
  "x_post_url": "https://x.com/TuyetloanP81840/status/...",
  "website_url": "https://miliagent.com/skills/your-skill-name",
  "updated_at": "2026-12-29"
}
```

## 3. 上架前脱敏自查

- 不包含任何 API Key、Cookie、Webhook URL、私有本地绝对路径或未授权商业素材；
- 涉及大文件（如示例视频/高清图）请放 Release 附件或外链，避免直接提交超大二进制文件。
