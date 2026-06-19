# Workspace Migration Log（脱敏版）

## 2026-03-03

### 操作摘要

1. 将 OpenClaw 工作区从系统盘迁移到数据盘，合并 Agent 约定文件（`AGENTS.md`、`SOUL.md`、`USER.md` 等）与既有脚本。
2. 同步 agents、canvas、config-backups、cron、devices、logs 等运行时目录（**公开仓库不包含这些目录**）。
3. 切换默认工作区至新路径，旧路径仅作本地备份。

### 说明

- 具体本机路径已省略，避免在 Git 中暴露用户名与盘符。
- 医学复习业务文件与 MediClaw 设计稿见仓库 `docs/` 与 `examples/`。
