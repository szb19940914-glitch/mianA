# TradingAgents-Astock

## 项目概述
基于 [TauricResearch/TradingAgents](https://github.com/TauricResearch/TradingAgents) 的 A 股深度特化 fork。项目通过多 Analyst 研报、Bull/Bear 投研辩论、Trader 交易方案、三方风险辩论和 Portfolio Manager 最终决策，生成面向 A 股市场的中文投研报告。

- **仓库**: https://github.com/simonlin1212/TradingAgents-astock
- **用户远端**: https://github.com/szb19940914-glitch/mianA.git (`mianA` remote)
- **协议**: Apache 2.0
- **Python**: >=3.10
- **当前版本**: 0.2.11
- **Web 入口**: `web/app.py`
- **CLI 入口**: `cli/main.py`

## 本地运行

### 环境
```bash
cd /Users/shenzhenbin/ComateProjects/mianA/TradingAgents-astock
source .venv/bin/activate
```

### 安装依赖
```bash
pip install -e .
```

### 启动 Web
```bash
python -m streamlit run web/app.py --server.headless true --browser.gatherUsageStats false
```

### CLI
```bash
tradingagents
```

### 测试
常用针对性测试：
```bash
python -m pytest tests/test_short_term_agent.py tests/test_market_cycle_agent.py tests/test_history_files.py tests/test_history_position_advice.py tests/test_position_evaluator.py -q
```

语法检查：
```bash
python -m py_compile tradingagents/agents/analysts/short_term_analyst.py tradingagents/agents/analysts/market_cycle_analyst.py tradingagents/agents/utils/signal_data_tools.py tradingagents/graph/setup.py tradingagents/graph/trading_graph.py tradingagents/graph/conditional_logic.py web/runner.py web/progress.py web/components/report_viewer.py web/components/progress_panel.py web/pdf_export.py
```

## 配置

### `.env`
本地 `.env` 不应提交。常用字段：
```env
OPENAI_API_KEY=...
BACKEND_URL=https://oneapi-comate.baidu-int.com/v1
```

注意：用户曾在会话中暴露过 API Key，后续应提醒轮换密钥。

### 默认配置
- `tradingagents/default_config.py`
- 历史记录默认最多保存 10 条：`TRADINGAGENTS_HISTORY_MAX_ENTRIES`
- 数据 vendor 默认在 Web 中设置为 A 股数据源：`a_stock`

## 架构

### 数据层
| 来源 | 协议 | 数据 |
|------|------|------|
| mootdx | TCP 7709 | OHLCV K线、财务快照、F10 文本 |
| 腾讯财经 | HTTP | PE/PB/市值/换手率 |
| 东方财富 | HTTP | 龙虎榜、限售解禁、板块行情、资金流 |
| 新浪财经 | HTTP | K线历史、财报三表 |
| 同花顺 | HTTP | EPS 一致预期、热股题材 |
| 财联社 | HTTP | 全球财经快讯 |
| 百度股市通 | HTTP | 概念板块归属 |

关键文件：
- `tradingagents/dataflows/a_stock.py` — A 股数据 vendor
- `tradingagents/dataflows/interface.py` — vendor 路由入口
- `tradingagents/dataflows/utils.py` — ticker 安全与中文股票名解析

### Analyst 角色（当前 9 个）
默认执行顺序中，**3-5天短线操作分析师排在首位**：

1. `short_term` — 3-5天短线操作分析师，输出 `short_term_report`
2. `market` — 技术分析师，输出 `market_report`
3. `social` — 情绪分析师，输出 `sentiment_report`
4. `news` — 新闻舆情分析师，输出 `news_report`
5. `fundamentals` — 基本面分析师，输出 `fundamentals_report`
6. `policy` — 政策分析师，输出 `policy_report`
7. `hot_money` — 游资追踪师，输出 `hot_money_report`
8. `lockup` — 解禁/减持监控师，输出 `lockup_report`
9. `market_cycle` — 近20年牛熊周期分析师，输出 `market_cycle_report`

核心接入点：
- `tradingagents/agents/analysts/` — 各 Analyst factory
- `tradingagents/agents/__init__.py` — 导出 factory
- `tradingagents/agents/utils/agent_states.py` — `AgentState` report 字段
- `tradingagents/graph/propagation.py` — 初始 state
- `tradingagents/graph/conditional_logic.py` — tool call 路由
- `tradingagents/graph/setup.py` — Graph node 注册与默认顺序
- `tradingagents/graph/trading_graph.py` — 默认 analyst、ToolNode、日志保存
- `tradingagents/agents/quality_gate.py` — 报告质量门控字段

### 新增短线分析能力
短线分析师文件：
- `tradingagents/agents/analysts/short_term_analyst.py`

工具框架：
- `tradingagents/agents/utils/signal_data_tools.py::get_short_term_trade_framework`

必须输出：
- 3-5天短线参与结论
- 市场热度判断
- 价格结构判断
- 主力动线判断
- 观察线、突破买入线、回踩低吸线、加仓线、止损线、第一止盈线、第二止盈线
- 明日盘中盯盘清单：盘前看什么、开盘30分钟怎么判断、盘中什么时候加/减仓

### 新增牛熊周期能力
周期分析师文件：
- `tradingagents/agents/analysts/market_cycle_analyst.py`

工具框架：
- `tradingagents/agents/utils/signal_data_tools.py::get_market_cycle_reference`

输出重点：
- A 股近20年牛熊开启节点
- 当前市场所处阶段
- 与历史阶段的相似点/差异点
- 牛市开启条件满足度、熊市风险触发点
- 对目标股票操作节奏的影响

## Web UI

关键文件：
- `web/app.py` — Streamlit 主应用
- `web/components/sidebar.py` — 股票输入、模型配置、持仓评估、历史记录
- `web/progress.py` — pipeline 阶段定义，`short_term` 当前排第一
- `web/components/progress_panel.py` — 进度展示，按 `quality_gate` 动态切分分析师区
- `web/runner.py` — 后台执行 Graph、检测阶段完成、保存历史
- `web/components/report_viewer.py` — 最终报告展示，短线报告排第一
- `web/pdf_export.py` — Markdown/PDF 导出章节，短线报告排第一
- `web/history.py` — 历史扫描、加载、排序、裁剪、历史持仓建议恢复

注意：修改 Web/Agent 后，需要重启 Streamlit 进程，否则页面可能仍加载旧代码。

## 历史记录

历史目录：
```text
~/.tradingagents/logs/<ticker>/TradingAgentsStrategy_logs/
```

文件名格式：
```text
full_states_log_<trade_date>_<timestamp>.json
```

历史记录特点：
- 同股票同日期多次分析不会覆盖
- 默认只保留最新 10 条
- 保存 `position_context` / `position_advice`
- 保存新增报告字段：`short_term_report`、`market_cycle_report`

## 持仓评估

工具文件：
- `tradingagents/agents/utils/position_evaluator.py`

Web 输入：
- 买入价
- 当前价
- 持仓数量
- 风险偏好

输出动作包含：
- 购入或加仓
- 适度加仓
- 谨慎补仓
- 保持
- 保持，考虑分批止盈
- 减持
- 减持或清仓

## 已知问题与注意事项

### Streamlit 进程缓存
如果新增功能在页面看不到，优先检查是否运行旧进程：
```bash
ps aux | grep -E 'streamlit|web/app.py|tradingagents-web' | grep -v grep
```
停止旧进程后重启 Web。

### 历史旧记录不会自动补字段
旧历史文件中没有 `short_term_report` 或 `market_cycle_report` 时，页面不会凭空生成。需要重新分析后才会写入新增报告。

### 东财接口防封限流
`a_stock.py` 中所有 `eastmoney.com` 请求应走 `_em_get()`，不要裸用 `requests.get`。批量分析可设置：
```bash
export EM_MIN_INTERVAL=1.5
```

### 模型兼容性
部分模型 tool call 可能返回中文股票名而非 6 位代码。`safe_ticker_component` 已做中文解析兜底，但不同模型表现仍有差异。

### PDF 字体
PDF 生成依赖本机中文字体。失败时页面应允许继续下载 Markdown，不应阻断报告页。

## 开发规范

- 改动前优先确认当前工作树，避免混入无关文件。
- 修改 Agent 时同步更新：state、propagation、conditional、setup、trading_graph、quality_gate、Web 展示、导出、测试。
- 修改 Web 展示顺序时同步更新：`web/progress.py`、`web/runner.py`、`web/components/report_viewer.py`、`web/pdf_export.py`。
- 新增历史字段时同步更新：`trading_graph._log_state()`、`web/history.py`、历史相关测试。
- 不提交 `.env`、缓存、日志、虚拟环境。
- commit 后推送用户远端用：
```bash
git push mianA main
```

## 常用验证命令

```bash
python -m pytest tests/test_short_term_agent.py tests/test_market_cycle_agent.py -q
python -m pytest tests/test_history_files.py tests/test_history_position_advice.py tests/test_position_evaluator.py -q
```

```bash
python -m py_compile web/progress.py web/runner.py web/components/report_viewer.py web/components/progress_panel.py web/pdf_export.py tradingagents/graph/setup.py tradingagents/graph/trading_graph.py
```

## 相关项目
- [a-stock-data](https://github.com/simonlin1212/a-stock-data) — A 股 MCP 数据服务
- [TauricResearch/TradingAgents](https://github.com/TauricResearch/TradingAgents) — 原版框架
