# OpenClaw 在本项目中的角色

本目录展示 **OpenClaw** 作为本地 AI Agent 工作区的使用方式，与 MediClaw 业务逻辑配合，属于简历中的**工具链技能**补充。

## 做了什么

- 将 OpenClaw 工作区作为「医学复习」任务的持久化上下文（`AGENTS.md`、`memory/`、`prompts/`）。
- 通过 Gateway 连接 Kimi Code 做长文档预处理，本地 Ollama 做查询侧推理（设计目标）。
- 使用 Skill 机制扩展 PDF/PPT 处理能力（见 `docs/skills/`）。

## 本仓库包含的 OpenClaw 相关文件

| 文件 | 说明 |
|------|------|
| `AGENTS.md` | Agent 每会话必读规则（工作区约定） |
| `MIGRATION.md` | 工作区迁移记录（路径已脱敏可读） |

## 未包含（勿在公开仓库寻找）

- `openclaw.json`、设备私钥、飞书 appSecret
- `agents/**/*.jsonl` 会话全文
- 完整 Gateway 运行时与飞书联调配置

## 技能表述（简历用）

> 使用 OpenClaw 搭建本地 Agent 工作流，管理医学复习项目的 Prompt、记忆与文件操作边界；结合 Kimi Code 与 Ollama 完成「资料预处理 + 章节生成」实验，并明确区分 Agent 编排层与业务知识库层。

详见仓库根目录 `README.md` 中的「项目反思」。
