# AI Research Workflow

一个可复用的 AI 辅助科研 / 工程工作流原型，用于把“文献阅读、算法理解、代码生成、实验仿真、结果分析、报告整理”串成半自动化流程。

> 适合用于展示：长文本解析、多轮代码生成、实验日志分析、报告生成、OpenAI-compatible LLM API 接入能力。  
> 默认不依赖商业 API；配置 API Key 后可接入 MiMo、GPT、Claude-compatible Gateway、DeepSeek、Gemini Gateway 等服务。

## 1. 项目目标

技术论文和工程文档通常包含大量公式、伪代码、实验设置、表格和参数说明。人工阅读和复现实验容易出现以下问题：

- 文档较长，关键信息分散；
- 代码复现需要反复理解伪代码和实验指标；
- 实验日志、参数扫描和结果对比整理成本高；
- 报告撰写需要反复从论文、代码和实验结果中抽取信息。

本项目提供一个最小可运行的工作流：

```text
论文/技术文档
   ↓
结构化解析：章节、关键词、伪代码、实验指标
   ↓
可选 LLM 总结：算法流程、关键假设、实验参数
   ↓
代码模板生成：生成可运行的实验脚本
   ↓
实验执行：批量参数扫描，保存 CSV 结果
   ↓
报告生成：Markdown 实验报告草稿
```

## 2. 功能特性

- 支持 TXT / Markdown / PDF 文档读取；
- 自动抽取章节、关键词、公式线索、伪代码线索；
- 支持 OpenAI-compatible Chat Completions API；
- 没有 API Key 时使用本地规则解析，保证项目可运行；
- 内置一个示例实验，用于展示参数扫描和结果统计；
- 自动生成 Markdown 报告；
- 提供 CLI 命令，方便接入 Cursor、Claude Code、OpenCode、Codex 等工具；
- 适合作为 AI Agent / 科研自动化工作流的 GitHub 展示项目。

## 3. 快速开始

### 3.1 创建环境

```bash
python -m venv .venv

# Windows
.venv\Scripts\activate

# macOS / Linux
source .venv/bin/activate
```

### 3.2 安装依赖

```bash
pip install -e .
```

### 3.3 运行完整 Demo

```bash
airw pipeline \
  --input examples/sample_paper.txt \
  --config examples/sample_experiment.yaml \
  --outdir outputs
```

运行后会生成：

```text
outputs/
  paper_summary.md
  generated_experiment.py
  experiment_results.csv
  final_report.md
```

## 4. 可选：接入 MiMo / 其他大模型 API

本项目使用 OpenAI-compatible Chat Completions 格式。请复制 `.env.example` 为 `.env`，然后填写自己的 API 配置。

```bash
cp .env.example .env
```

`.env` 示例：

```env
MIMO_API_KEY=your_api_key_here
MIMO_API_BASE=https://your-openai-compatible-endpoint/v1
MIMO_MODEL=your_model_name
```

之后运行：

```bash
airw pipeline \
  --input examples/sample_paper.txt \
  --config examples/sample_experiment.yaml \
  --outdir outputs \
  --use-llm
```

说明：不同平台的 Base URL 和模型名可能不同，请以官方控制台为准。本项目不内置任何私有密钥。

## 5. CLI 用法

### 解析文档

```bash
airw parse \
  --input examples/sample_paper.txt \
  --output outputs/paper_summary.md
```

### 生成实验代码

```bash
airw generate-code \
  --summary outputs/paper_summary.md \
  --output outputs/generated_experiment.py
```

### 运行实验

```bash
airw experiment \
  --config examples/sample_experiment.yaml \
  --output outputs/experiment_results.csv
```

### 生成报告

```bash
airw report \
  --summary outputs/paper_summary.md \
  --results outputs/experiment_results.csv \
  --output outputs/final_report.md
```

## 6. 项目结构

```text
ai-research-workflow/
├── src/ai_research_workflow/
│   ├── cli.py                 # 命令行入口
│   ├── config.py              # 环境变量和配置读取
│   ├── document_loader.py     # TXT/MD/PDF 读取
│   ├── paper_parser.py        # 文档结构化解析
│   ├── llm_client.py          # OpenAI-compatible LLM 调用
│   ├── code_generator.py      # 实验代码生成
│   ├── experiment_runner.py   # 示例实验与参数扫描
│   ├── report_writer.py       # Markdown 报告生成
│   └── utils.py               # 通用工具
├── examples/
│   ├── sample_paper.txt
│   ├── sample_experiment.yaml
│   └── demo_notes.md
├── docs/
│   └── xiaomi_mimo_application_notes.md
├── tests/
│   ├── test_parser.py
│   └── test_experiment_runner.py
├── .env.example
├── pyproject.toml
└── README.md
```

## 7. 后续计划

- 接入更多文档类型：DOCX、HTML、arXiv PDF；
- 增加多文件代码库理解能力；
- 增加实验日志自动诊断；
- 增加图表生成；
- 增加模型效果对比：MiMo / GPT / Claude / DeepSeek / Gemini；
- 增加 Agent 模式：自动生成实验计划、执行实验、归纳结论。

## 8. 注意事项

本仓库是一个可运行的公开原型，不包含任何真实私钥、付费账单或隐私数据。  
如果用于申请算力 / Token 计划，请上传真实截图、真实调用记录和真实项目进展，不建议夸大示例 Demo 的完成度。
