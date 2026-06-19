# MediClaw — 医学复习知识库架构探索（未完成）

> 追随 Karpathy Wiki 分层与 OpenClaw Agent 工作流的前沿尝试 · **状态：架构设计完成，工程实现暂停**

## 项目定位

MediClaw 是我在医学生复习场景下设计的知识库方案，目标是实现 **"原始资料 → 编译摘要 → 关联索引 → 问答"** 的 Wiki 式分层架构。

**本项目为前沿探索记录，工程实现已暂停。** 保留架构设计、Prompt 合同与实验脚本，作为对 Karpathy Wiki、OpenClaw Agent 工作流等前沿方向的学习与实践痕迹。

---

## 为什么暂停？

| 原因 | 说明 |
|------|------|
| 与 Karpathy 路径不一致 | Karpathy 的 Wiki 面向个人知识管理，MediClaw 面向医学考试复习，场景差异导致分层设计难以直接套用 |
| 数据处理成本过高 | 医学教材 PDF（人卫第10版）体积大、排版复杂，PDF→Markdown 的提取质量不稳定，需要大量人工校对 |
| 维护成本不可持续 | 医学知识更新快（教材版本迭代），知识库维护工作量超出个人能承担的范畴 |
| 飞书渠道未联调 | OpenClaw Gateway 的飞书机器人接入需要额外的服务端部署，未投入足够时间 |
| 单章 CLI 够用但不够优雅 | `run_chapter.py` 能跑通单章，但批量生成质量参差不齐，未达到可直接作为复习资料的标准 |

**结论**：验证了 Wiki 式分层 + Agent 分工（预处理 vs 查询）的可行性，但受限于场景适配、数据质量和维护成本，**选择不继续推进**。

---

## 文件结构详解

### 架构与设计文档（docs/）

| 文件 | 作用 |
|------|------|
| `MediClaw-design-README.md` | **核心架构文档**。阐述 MediClaw 的四层架构：入库 → 拆分 → 编译 → 关联 → 查询，以及 OpenClaw / Kimi Code / Ollama 的分工设计 |
| `mediclaw_plan.md` | 项目计划与里程碑。记录从需求分析到技术选型的完整思考过程 |
| `ADMIN_GUIDE.md` | 管理员操作指南。OpenClaw 工作区的使用约定 |
| `workflow-notes.md` | 工作流备忘。实际运行中的经验记录 |
| `progress-notes.md` | 进度备忘。各学科的处理状态 |
| `memory-medical.md` | **脱敏工作记忆**。从 OpenClaw MEMORY.md 中提取的医学项目相关段落，已删除 API Key 和本机路径 |
| `内科学第10版目录结构.md` | 内科学教材的目录拆解方案，用于指导批量生成脚本 |
| `内科学章节设计方案.md` / `内科学篇章结构方案.md` | 单章内容的七大板块设计（核心考点、重要考点、了解内容、英文对照、知识框架、重点辨析、思考题） |
| `学科复习-README.md` | 跨学科复习的统一规范 |
| `ppt分类映射.md` | PPT 课件与教材章节的映射关系 |
| `skills/pdf-smart-tool-cn-SKILL.md` | PDF 解析 Skill 的设计说明 |

### Prompt 合同（prompts/）

| 文件 | 作用 |
|------|------|
| `summary_generator.md` | **摘要生成 Prompt**。指导模型将教材文本转换为结构化复习摘要的完整提示词模板 |
| `query_responder.md` | **问答响应 Prompt**。指导模型基于已生成的摘要和关联索引回答用户提问的提示词模板 |

### 实验脚本（scripts/）

| 文件 | 作用 |
|------|------|
| `run_chapter.py` | **单章 CLI 入口**。支持两种模式：`compile`（主 Markdown → 摘要）和 `ask`（问答）。优先使用 KIMI_API_KEY，否则回退到 Ollama |
| `pdf_to_md.py` | PDF → Markdown 拆分脚本。将大部头教材按章节拆分为多段 Markdown |
| `extract_pdf.py` | PDF 文本提取。使用 PyMuPDF 提取 PDF 内容 |
| `extract_ppt.py` | PPT 内容提取。提取课件中的文本和结构 |
| `generate_study_doc.py` | 生成复习文档。按七大板块模板生成结构化复习资料 |
| `generate_daolun_doc_v2.py` | 导论章节专用生成脚本 |
| `batch_chapters_02_06.py` | 批量生成第 2-6 章复习稿 |
| `revise_all_chapters.py` | 批量修订已生成的章节 |
| `analyze_structure.py` | 分析教材目录结构 |
| `paths.py` | 路径约定模块。所有脚本统一使用相对路径 |

### OpenClaw 工作区（openclaw/）

| 文件 | 作用 |
|------|------|
| `README.md` | OpenClaw 工作区的使用说明 |
| `AGENTS.md` | Agent 角色定义与分工 |
| `MIGRATION.md` | 迁移指南 |

### 配置示例（config/）

| 文件 | 作用 |
|------|------|
| `config.example.yaml` | YAML 配置模板 |
| `project.example.json` | 项目配置模板 |

### 样例输出（examples/）

| 文件 | 作用 |
|------|------|
| `01_导论_复习资料_优化版.md` | 导论章节的自动生成复习稿样例（需人工审核） |
| `儿科学复习资料.md` / `儿科学第10版_知识框架.md` | 儿科学的样例输出 |

---

## 核心流程（设计目标）

```
本地教材 PDF/PPT（不提交 Git）
  ↓
scripts/pdf_to_md.py → 拆分为章节 Markdown
  ↓
prompts/summary_generator.md + KIMI_API_KEY → 生成带页码溯源的 Summary
  ↓
维护 Link JSON → 跨学科概念关联索引
  ↓
prompts/query_responder.md + Ollama 本地模型 → 只读问答
```

---

## 技术栈

| 层级 | 技术 |
|------|------|
| Agent 编排 | OpenClaw / OneClaw Gateway（设计） |
| 预处理 LLM | Kimi Code API |
| 查询 LLM | Ollama（本地，如 qwen3:8b） |
| 文档处理 | Python（PyMuPDF、python-pptx） |
| 知识形态 | Markdown Summary + JSON Link（设计目标） |
| 可选渠道 | 飞书机器人（未联调） |

---

## 可运行路径

```bash
cd mediclaw-exploration

pip install -r requirements.txt

# 问答（使用已有 Summary 样例，需本机 Ollama + qwen3:8b）
python scripts/run_chapter.py ask \
  --summary examples/01_导论_复习资料_优化版.md \
  --question "什么是阴阳学说？"

# 编译（Main md → Summary，优先 KIMI_API_KEY，否则 Ollama）
python scripts/run_chapter.py compile \
  --main "path/to/part1.md" \
  --out data/summary/part1.md
```

**注意**：完整链路需要本地放置教材 PDF（已由 `.gitignore` 排除，不进入仓库）。

---

## 学到了什么

- **Wiki 式分层架构**：验证了 "原始资料 → 编译摘要 → 关联索引 → 问答" 四层结构在垂直领域的可行性
- **Prompt 工程**：积累了 Summary Generator 和 Query Responder 的完整 Prompt 合同
- **Agent 工作流**：实践了 OpenClaw 的 Skill、Memory、Agent 分工模式
- **PDF/PPT 提取**：积累了医学教材的自动化提取经验（质量不稳定是主要瓶颈）
- **工程决策**：学会了在"能做"和"值得做"之间做取舍

---

## 为什么不继续？

1. **场景不匹配**：Karpathy 的 Wiki 面向个人知识管理（笔记→总结→关联），MediClaw 面向考试复习（教材→考点→记忆），分层逻辑不同
2. **数据质量问题**：PDF 提取的文本排版错乱、表格丢失，人工校对成本高于直接从零整理
3. **维护不可持续**：医学教材每几年更新一版，知识库需要持续迭代，个人精力有限
4. **已有替代方案**：Anki、Quizlet 等成熟工具已能很好地满足医学考试的记忆需求

---

## License

MIT
