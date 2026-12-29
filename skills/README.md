# Skills 收录与上架规范

每个公开 Skill 放在 `skills/<skill-name>/` 独立目录下（统一使用小写连字符 `kebab-case` 命名，且目录名与 `SKILL.md` 中的 `name:` 字段保持一致）。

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

可选子目录约定：
- `references/`：方法论、提示词模板、速查卡与实战案例
- `scripts/`：可自动执行的 Python / Shell / Blender / FFmpeg 脚本
- `templates/`：配套 Excel / CSV 工作表
- `assets/`：LUT、片名卡等轻量静态素材
- `standalone/SKILL.md`：适合网页对话直接拖入的单文件合并版

## 2. 同步登记：`catalog.json`

上架新案例（例如 `N°17`）时，在根目录 `catalog.json` 的 `cases` 数组头部追加一条记录，供 [miliagent.com/library](https://miliagent.com/library/) 与 GitHub 保持同源同步：

```json
{
  "case_no": "N°17",
  "id": "your-case-id",
  "series": "v2-cinema",
  "title": "中文显示名",
  "summary": "一句话亮点介绍",
  "tags": ["一人电影工业"],
  "date": "2026-12-30",
  "type": "skill",
  "skills": ["skills/your-skill-name"],
  "resource_path": null,
  "website_url": "https://miliagent.com/library/",
  "download_url": "https://miliagent.com/library/your-case.zip"
}
```

## 3. 上架前脱敏自查

- 不包含任何 API Key、Cookie、Webhook URL、私有本地绝对路径或未授权商业素材；
- 不提交 `.DS_Store`、`__MACOSX` 或重复的嵌套 `.zip` 压缩包；
- 推送前 CI 会自动执行 `validate-skills.yml` 进行结构校验与敏感凭据扫描。
