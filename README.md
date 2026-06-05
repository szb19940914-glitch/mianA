<h1 align="center">TradingAgents-Astock</h1>

<p align="center">
  A 股多 Agent 投研与短线盯盘系统<br>
  基于 <a href="https://github.com/TauricResearch/TradingAgents">TauricResearch/TradingAgents</a> 深度特化 · Web/CLI 双入口 · 中文报告 · 历史记录 · 持仓评估
</p>

<p align="center">
  <b>⚠️ 免责声明：本项目仅供学习研究与技术演示，不构成任何投资建议。投资决策请咨询持牌专业机构。</b>
</p>

<p align="center">
  <a href="./LICENSE"><img alt="License" src="https://img.shields.io/badge/License-Apache_2.0-blue"/></a>
  <a href="https://arxiv.org/abs/2412.20138"><img alt="论文" src="https://img.shields.io/badge/论文-arXiv_2412.20138-B31B1B?logo=arxiv"/></a>
  <a href="./CHANGES_FROM_UPSTREAM.md"><img alt="改动记录" src="https://img.shields.io/badge/改动记录-CHANGES-orange"/></a>
</p>

---

## 目录

- [项目简介](#项目简介)
- [核心能力](#核心能力)
- [系统架构](#系统架构)
- [9 个 Analyst 角色](#9-个-analyst-角色)
- [数据源](#数据源)
- [快速开始](#快速开始)
- [Web UI](#web-ui)
- [配置说明](#配置说明)
- [历史记录与持仓评估](#历史记录与持仓评估)
- [项目结构](#项目结构)
- [开发与测试](#开发与测试)
- [许可证与免责声明](#许可证与免责声明)

---

## 项目简介

TradingAgents-Astock 是一个面向 A 股市场的多 Agent 投研框架。它基于原版 TradingAgents 改造，但不只是把美股提示词翻译成中文，而是围绕 A 股交易制度、题材轮动、政策驱动、游资生态、解禁减持、短线水位线等特点重构分析链路。

系统会先由多个 Analyst 生成研报，再进入多空辩论、交易方案、三方风险辩论和最终组合经理决策，最后输出完整中文报告、Buy/Hold/Sell 信号、持仓操作建议和历史记录。

当前本地版本额外加入了：

- `3-5天短线操作分析师`：默认排在分析师首位，输出短线水位线与明日盘中盯盘清单。
- `近20年牛熊周期分析师`：对照 A 股近20年牛熊开启节点，判断当前市场周期位置。
- `持仓评估模块`：输入买入价、当前价、持仓数量和风险偏好，输出减持/加仓/保持建议。
- `历史记录增强`：同股票同日期多次分析不覆盖，默认只保留最新 10 条。

---

## 核心能力

| 能力 | 说明 |
|------|------|
| 多 Agent 投研 | 9 个 Analyst 从短线、技术、情绪、新闻、基本面、政策、游资、解禁、周期多维分析 |
| 短线操作水位线 | 输出观察线、突破买入线、回踩低吸线、加仓线、止损线、第一/第二止盈线 |
| 明日盘中盯盘清单 | 给出盘前看什么、开盘 30 分钟怎么判断、盘中什么时候加/减仓 |
| 牛熊周期判断 | 参考近20年 A 股牛市/熊市开启节点，归纳当前市场阶段 |
| A 股特色数据 | 支持 mootdx、东方财富、腾讯财经、新浪、同花顺、财联社等免费直连数据源 |
| 持仓评估 | 基于用户成本价、当前价、持仓数量和风险偏好给出操作建议 |
| Web 可视化 | Streamlit 页面支持输入股票、模型配置、进度查看、报告下载和历史查看 |
| 报告导出 | 支持 Markdown 和 PDF 导出，PDF 自动适配常见中文字体 |
| 历史留存 | 自动保存历史分析，支持同股票同日期多次运行不覆盖 |

---

## 系统架构

```text
┌──────────────────────────────────────────────────────────────┐
│                     9 Analyst 研报生成                         │
│  Short-term → Market → Social → News → Fundamentals           │
│  → Policy → Hot Money → Lockup → Market Cycle                 │
│            每个 Analyst 可调用专属数据工具                       │
├──────────────────────────────────────────────────────────────┤
│                       数据质量门控                              │
│         硬检查 + LLM 复审，识别报告缺失和数据质量问题              │
├──────────────────────────────────────────────────────────────┤
│                    Bull vs Bear 投研辩论                         │
│            多方研究员 ←→ 空方研究员 → Research Manager            │
├──────────────────────────────────────────────────────────────┤
│                         Trader 交易方案                          │
│             按 A 股 T+1、涨跌停、手数约束输出交易计划               │
├──────────────────────────────────────────────────────────────┤
│                      三方风险辩论                                 │
│             Aggressive ←→ Conservative ←→ Neutral                │
├──────────────────────────────────────────────────────────────┤
│                    Portfolio Manager 最终决策                     │
│                  输出最终 Buy / Hold / Sell 信号                  │
└──────────────────────────────────────────────────────────────┘
```

双 LLM 设计：

- `quick_think_llm`：Analyst、Researcher、Trader、Risk Debater。
- `deep_think_llm`：Research Manager 和 Portfolio Manager。

---

## 9 个 Analyst 角色

默认执行顺序如下，`3-5天短线操作分析师` 已放在首位：

| 顺序 | Key | 角色 | 输出字段 | 重点 |
|------|-----|------|----------|------|
| 1 | `short_term` | 3-5天短线操作分析师 | `short_term_report` | 市场热度、价格水位线、主力动线、明日盯盘清单 |
| 2 | `market` | 技术分析师 | `market_report` | K 线、均线、技术指标、量价结构 |
| 3 | `social` | 情绪分析师 | `sentiment_report` | 市场情绪、舆论热度、散户关注度 |
| 4 | `news` | 新闻舆情分析师 | `news_report` | 公司新闻、行业消息、公告和宏观事件 |
| 5 | `fundamentals` | 基本面分析师 | `fundamentals_report` | 财报三表、估值、盈利能力、行业对比 |
| 6 | `policy` | 政策分析师 | `policy_report` | 宏观政策、监管政策、产业政策 |
| 7 | `hot_money` | 游资追踪师 | `hot_money_report` | 龙虎榜、资金流、题材热度、主力动向 |
| 8 | `lockup` | 解禁/减持监控师 | `lockup_report` | 限售解禁、减持、股权质押风险 |
| 9 | `market_cycle` | 近20年牛熊周期分析师 | `market_cycle_report` | 牛熊节点、政策底/市场底/盈利底、周期位置 |

### 短线操作分析师输出要求

短线报告必须包含：

- 短线参与结论：适合短线参与 / 只适合观察 / 不适合参与。
- 市场热度判断：热点扩散、题材强度、成交活跃度。
- 价格结构判断：支撑、压力、突破/回踩条件。
- 主力动线判断：主力资金、龙虎榜/大单、北向或行业资金。
- 3-5天价格水位线表：观察线、突破买入线、回踩低吸线、加仓线、止损线、第一止盈线、第二止盈线。
- 明日盘中盯盘清单：盘前看什么、开盘 30 分钟怎么判断、盘中什么时候加/减仓。

### 牛熊周期分析师输出要求

周期报告必须包含：

- A 股近20年牛熊节点对照。
- 当前市场所处阶段判断。
- 与至少 3 个历史阶段的相似点和差异点。
- 牛市开启条件满足度、熊市风险触发点。
- 对目标股票操作节奏的影响。

---

## 数据源

项目尽量使用免费直连数据源，不依赖 Tushare 积分墙、Alpha Vantage 或 Yahoo Finance。

| 来源 | 协议 | 主要数据 |
|------|------|----------|
| mootdx | TCP 7709 | OHLCV K 线、财务快照、F10 文本 |
| 腾讯财经 | HTTP | PE/PB/市值/换手率等实时指标 |
| 东方财富 | HTTP | 龙虎榜、限售解禁、板块行情、个股信息、资金流 |
| 新浪财经 | HTTP | K 线历史、财报三表 |
| 同花顺 | HTTP | EPS 一致预期、热股题材 |
| 财联社 | HTTP | 全球财经快讯 |
| 百度股市通 | HTTP | 概念板块归属 |

东方财富请求统一走 `_em_get()` 做节流，避免多 Agent 并发分析时触发风控。批量分析时可设置：

```bash
export EM_MIN_INTERVAL=1.5
```

---

## 快速开始

### 1. 克隆项目

```bash
git clone https://github.com/simonlin1212/tradingagents-astock.git
cd tradingagents-astock
```

当前本地工作区路径：

```bash
cd /Users/shenzhenbin/ComateProjects/mianA/TradingAgents-astock
```

### 2. 创建环境

要求 Python `>=3.10`，推荐 Python 3.12。

```bash
python3.12 -m venv .venv
source .venv/bin/activate
pip install --upgrade pip setuptools wheel
pip install -e .
```

如需 Google Gemini 模型：

```bash
pip install -e ".[google]"
```

### 3. 配置 LLM

在项目根目录创建 `.env`，按供应商填写 API Key。示例：

```env
# OpenAI / OpenAI-compatible
OPENAI_API_KEY=sk-xxx
BACKEND_URL=https://your-proxy.example.com/v1

# MiniMax
MINIMAX_API_KEY=sk-xxx

# DeepSeek
DEEPSEEK_API_KEY=sk-xxx

# 通义千问 Qwen
DASHSCOPE_API_KEY=sk-xxx

# 智谱 GLM
ZHIPU_API_KEY=xxx

# Anthropic
ANTHROPIC_API_KEY=sk-ant-xxx
```

`.env` 属于本地敏感文件，不要提交到 Git。

### 4. 启动 Web

```bash
python -m streamlit run web/app.py --server.headless true --browser.gatherUsageStats false
```

浏览器访问：

```text
http://localhost:8501
```

也可以使用脚本入口：

```bash
tradingagents-web
```

### 5. CLI 分析

```bash
tradingagents
```

或在代码中调用：

```python
from tradingagents.graph.trading_graph import TradingAgentsGraph

config = {
    "llm_provider": "openai",
    "quick_think_llm": "gpt-4o-mini",
    "deep_think_llm": "gpt-4o",
    "backend_url": "https://your-proxy.example.com/v1",
    "output_language": "Chinese",
}

graph = TradingAgentsGraph(debug=True, config=config)
final_state, decision = graph.propagate("000001", "2026-06-04")
print(decision)
```

---

## Web UI

Web 页面提供：

- 股票代码/中文股票名输入。
- 分析日期选择。
- LLM 供应商、模型和 Base URL 配置。
- 持仓评估输入：买入价、当前价、持仓数量、风险偏好。
- 实时进度面板：短线操作分析师排在第一位。
- 完整报告展示：短线报告和牛熊周期报告默认展开。
- Markdown/PDF 下载。
- 历史记录列表。

如果页面看不到新增功能，通常是旧 Streamlit 进程还在运行。检查并重启：

```bash
ps aux | grep -E 'streamlit|web/app.py|tradingagents-web' | grep -v grep
kill <pid>
python -m streamlit run web/app.py --server.headless true --browser.gatherUsageStats false
```

---

## 配置说明

常用配置项：

| 参数 | 默认值 | 说明 |
|------|--------|------|
| `llm_provider` | `minimax` | 模型供应商：MiniMax / DeepSeek / Qwen / GLM / OpenAI / Anthropic / Google / xAI / Ollama |
| `quick_think_llm` | `MiniMax-M2.7-highspeed` | Analyst、Trader、Risk Debater 使用 |
| `deep_think_llm` | `MiniMax-M2.7` | Research Manager、Portfolio Manager 使用 |
| `backend_url` | `None` | 第三方网关或 OpenAI-compatible Base URL |
| `output_language` | `Chinese` | 用户可见报告输出语言 |
| `max_debate_rounds` | `1` | 多空辩论轮数 |
| `max_risk_discuss_rounds` | `1` | 风险辩论轮数 |
| `checkpoint_enabled` | `False` | 是否启用 SQLite 断点续跑 |
| `history_max_entries` | `10` | Web 历史最多保留条数 |

---

## 历史记录与持仓评估

### 历史记录

历史文件保存在：

```text
~/.tradingagents/logs/<ticker>/TradingAgentsStrategy_logs/
```

文件名格式：

```text
full_states_log_<trade_date>_<timestamp>.json
```

特点：

- 同股票同日期重复分析不会覆盖。
- 默认只保留最新 10 条。
- 新历史会保存 `short_term_report`、`market_cycle_report`、`position_context`、`position_advice`。
- 旧历史不会自动补充新增报告字段，需要重新分析生成。

### 持仓评估

用户填写买入价、当前价、持仓数量、风险偏好后，系统会结合最终交易信号输出：

- 购入或加仓
- 适度加仓
- 谨慎补仓
- 保持
- 保持，考虑分批止盈
- 减持
- 减持或清仓

相关文件：

- `tradingagents/agents/utils/position_evaluator.py`
- `web/components/sidebar.py`
- `web/components/report_viewer.py`
- `web/history.py`

---

## 项目结构

```text
TradingAgents-Astock/
├── tradingagents/
│   ├── agents/
│   │   ├── analysts/
│   │   │   ├── short_term_analyst.py       # 3-5天短线操作分析师
│   │   │   ├── market_analyst.py           # 技术分析师
│   │   │   ├── social_media_analyst.py     # 情绪分析师
│   │   │   ├── news_analyst.py             # 新闻分析师
│   │   │   ├── fundamentals_analyst.py     # 基本面分析师
│   │   │   ├── policy_analyst.py           # 政策分析师
│   │   │   ├── hot_money_tracker.py        # 游资追踪师
│   │   │   ├── lockup_watcher.py           # 解禁/减持监控师
│   │   │   └── market_cycle_analyst.py     # 近20年牛熊周期分析师
│   │   ├── researchers/                    # Bull / Bear 研究员
│   │   ├── risk_mgmt/                      # 激进 / 保守 / 中立风险辩手
│   │   ├── managers/                       # Research Manager / Portfolio Manager
│   │   ├── trader/                         # Trader 交易方案
│   │   └── utils/                          # 状态、工具、持仓评估
│   ├── dataflows/
│   │   ├── a_stock.py                      # A 股数据 vendor
│   │   ├── interface.py                    # 数据接口路由
│   │   └── utils.py                        # ticker 安全和中文名解析
│   └── graph/
│       ├── trading_graph.py                # 主入口 TradingAgentsGraph
│       ├── setup.py                        # LangGraph 拓扑
│       ├── propagation.py                  # 初始状态
│       ├── conditional_logic.py            # 条件路由
│       ├── signal_processing.py            # 信号处理
│       └── reflection.py                   # 交易反思
├── web/
│   ├── app.py                              # Streamlit 主入口
│   ├── runner.py                           # 后台分析线程
│   ├── progress.py                         # pipeline 阶段定义
│   ├── history.py                          # 历史记录
│   ├── pdf_export.py                       # Markdown/PDF 导出
│   ├── launch.py                           # Web CLI 启动器
│   └── components/
│       ├── sidebar.py                      # 输入、模型配置、历史列表
│       ├── progress_panel.py               # 实时进度
│       └── report_viewer.py                # 报告展示
├── cli/                                    # 交互式 CLI
├── tests/                                  # 单元测试与回归测试
├── assets/                                 # 图片资源
├── pyproject.toml                          # 依赖与入口
├── CLAUDE.md                               # 给 coding agent 的项目上下文
├── CHANGELOG.md
├── CHANGES_FROM_UPSTREAM.md
├── LICENSE
└── README.md
```

---

## 开发与测试

### 常用测试

```bash
python -m pytest tests/test_short_term_agent.py tests/test_market_cycle_agent.py -q
python -m pytest tests/test_history_files.py tests/test_history_position_advice.py tests/test_position_evaluator.py -q
```

### 编译检查

```bash
python -m py_compile \
  web/progress.py \
  web/runner.py \
  web/components/report_viewer.py \
  web/components/progress_panel.py \
  web/pdf_export.py \
  tradingagents/graph/setup.py \
  tradingagents/graph/trading_graph.py \
  tradingagents/agents/analysts/short_term_analyst.py \
  tradingagents/agents/analysts/market_cycle_analyst.py
```

### 提交到用户远端

```bash
git status --short --branch
git add <files>
git commit -m "feat: 描述改动"
git push mianA main
```

---

## 常见问题

### 页面没有显示新增分析师

通常是 Streamlit 旧进程未重启，或正在查看旧历史记录。处理方式：

1. 停止旧进程并重启 Web。
2. 刷新浏览器页面。
3. 重新发起分析，旧历史不会自动补出新增字段。

### PDF 生成失败

PDF 依赖本机中文字体。若字体不可用，可使用 Markdown 下载。PDF 失败不应影响报告页展示。

### 数据接口偶发失败

A 股免费数据源存在网络波动、限流或页面结构变化。系统会尽量 fallback，但个别字段可能显示缺失。东财接口批量场景建议增大 `EM_MIN_INTERVAL`。

---

## 许可证与免责声明

本项目基于 TauricResearch/TradingAgents 改造，继承 Apache License 2.0。详见：

- [LICENSE](./LICENSE)
- [NOTICE](./NOTICE)
- [CHANGES_FROM_UPSTREAM.md](./CHANGES_FROM_UPSTREAM.md)

> 本项目仅供学习研究与技术演示，不构成任何投资建议。系统输出由 AI 自动生成，可能存在错误或偏差。投资决策请咨询持牌专业机构，使用本工具产生的任何投资损失由使用者自行承担。
