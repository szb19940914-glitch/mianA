from langchain_core.tools import tool
from typing import Annotated
from tradingagents.dataflows.interface import route_to_vendor


@tool
def get_profit_forecast(
    ticker: Annotated[str, "A-stock code (e.g. 688017)"],
) -> str:
    """
    Retrieve consensus EPS forecasts with forward valuation metrics.
    Returns analyst coverage count, EPS range, forward PE, PEG, and PE digestion time.
    Uses the configured signal_data vendor.
    Args:
        ticker (str): A-stock code
    Returns:
        str: Consensus forecast report with valuation metrics
    """
    return route_to_vendor("get_profit_forecast", ticker)


@tool
def get_hot_stocks(
    curr_date: Annotated[str, "Date in YYYY-MM-DD format, empty for today"] = "",
) -> str:
    """
    Retrieve today's strong stocks with topic attribution reason tags.
    Shows WHY stocks surged (e.g. '算力租赁+AI政务'), curated by 同花顺 editorial team.
    Includes theme frequency analysis.
    Uses the configured signal_data vendor.
    Args:
        curr_date (str): Date in YYYY-MM-DD format, empty string for today
    Returns:
        str: Hot stocks list with reason tags and theme frequency
    """
    return route_to_vendor("get_hot_stocks", curr_date)


@tool
def get_northbound_flow(
    curr_date: Annotated[str, "Date in YYYY-MM-DD format"],
    include_history: Annotated[
        bool, "Include historical daily data (last 20 trading days)"
    ] = False,
) -> str:
    """
    Retrieve northbound capital flow (沪深股通) data.
    Realtime: minute-level cumulative net buying for HGT + SGT.
    History (optional): daily-level data for trend analysis.
    Uses the configured signal_data vendor.
    Args:
        curr_date (str): Date in YYYY-MM-DD format
        include_history (bool): Whether to include historical daily data
    Returns:
        str: Northbound capital flow report with bullish/bearish signal
    """
    return route_to_vendor("get_northbound_flow", curr_date, include_history)


@tool
def get_concept_blocks(
    ticker: Annotated[str, "A-stock code (e.g. 688017)"],
) -> str:
    """
    Retrieve concept/sector/region blocks that a stock belongs to.
    Shows industry (申万), concept themes (e.g. 机器人概念, 减速器), and region.
    Each block includes current day's change percentage.
    Uses the configured signal_data vendor.
    Args:
        ticker (str): A-stock code
    Returns:
        str: Concept and sector block membership with daily changes
    """
    return route_to_vendor("get_concept_blocks", ticker)


@tool
def get_fund_flow(
    ticker: Annotated[str, "A-stock code"],
    curr_date: Annotated[str, "Date in YYYY-MM-DD format"],
    include_history: Annotated[
        bool, "Include historical daily fund flow (last 20 days)"
    ] = True,
) -> str:
    """
    Retrieve individual stock fund flow (main force vs retail investor).
    Realtime: minute-level super/large/medium/small order flow.
    History: daily net inflow by order size for 20 trading days.
    Uses the configured signal_data vendor.
    Args:
        ticker (str): A-stock code
        curr_date (str): Date in YYYY-MM-DD format
        include_history (bool): Include 20-day historical daily flow
    Returns:
        str: Fund flow report with main force signal
    """
    return route_to_vendor("get_fund_flow", ticker, curr_date, include_history)


@tool
def get_dragon_tiger_board(
    ticker: Annotated[str, "A-stock code (e.g. 000858)"],
    curr_date: Annotated[str, "Date in YYYY-MM-DD format"],
    look_back_days: Annotated[int, "Days to look back (default 30)"] = 30,
) -> str:
    """
    Retrieve dragon-tiger board (龙虎榜) data for a stock.
    Shows recent LHB appearances, top buyer/seller seats (营业部),
    and institutional involvement. Key signal for hot money tracking.
    Args:
        ticker (str): A-stock code
        curr_date (str): Date in YYYY-MM-DD format
        look_back_days (int): How many days back to search
    Returns:
        str: LHB appearances with seat details and institutional activity
    """
    return route_to_vendor("get_dragon_tiger_board", ticker, curr_date, look_back_days)


@tool
def get_lockup_expiry(
    ticker: Annotated[str, "A-stock code (e.g. 000858)"],
    curr_date: Annotated[str, "Date in YYYY-MM-DD format"],
    forward_days: Annotated[int, "Days forward to check (default 90)"] = 90,
) -> str:
    """
    Retrieve lockup expiry (限售解禁) schedule for a stock.
    Shows historical unlock records and upcoming expiry calendar
    with impact metrics (unlock quantity, market cap ratio).
    Args:
        ticker (str): A-stock code
        curr_date (str): Date in YYYY-MM-DD format
        forward_days (int): How many days forward to check
    Returns:
        str: Lockup expiry schedule with impact assessment
    """
    return route_to_vendor("get_lockup_expiry", ticker, curr_date, forward_days)


@tool
def get_industry_comparison(
    ticker: Annotated[str, "A-stock code (e.g. 000858)"],
    curr_date: Annotated[str, "Date in YYYY-MM-DD format"],
) -> str:
    """
    Retrieve industry sector performance comparison (行业横向对比).
    Shows all 90 THS industries ranked by performance with turnover,
    net capital flow, and leading stocks. Useful for sector rotation analysis.
    Args:
        ticker (str): A-stock code (used to identify relevant sector)
        curr_date (str): Date in YYYY-MM-DD format
    Returns:
        str: Industry performance ranking with key metrics
    """
    return route_to_vendor("get_industry_comparison", ticker, curr_date)


@tool
def get_short_term_trade_framework(
    curr_date: Annotated[str, "Date in YYYY-MM-DD format"],
) -> str:
    """
    Return a deterministic 3-5 trading day A-share short-term trading framework.
    Focuses on market heat, price levels, capital flow, stop-loss, and take-profit bands.
    Args:
        curr_date (str): Date in YYYY-MM-DD format
    Returns:
        str: Short-term trading framework and price waterline rules
    """
    return f"""
# A股3-5天短线操作框架（截至 {curr_date}）

## 短线判断维度
| 维度 | 看多信号 | 看空信号 | 价格水位线含义 |
|---|---|---|---|
| 市场热度 | 热点题材扩散、涨停家数增加、成交额放大 | 热点快速轮动、炸板率高、成交缩量 | 热度高可接受突破买点，热度弱只接受回踩低吸 |
| 价格结构 | 放量突破近5日平台、站上关键均线 | 跌破5日线/前低、冲高回落放量 | 上沿为追涨确认线，下沿为止损防守线 |
| 主力动线 | 主力净流入、龙虎榜机构/活跃席位买入 | 主力连续净流出、大单砸盘 | 资金流入支持加仓，流出要求降仓 |
| 量能配合 | 成交量较前3日温和放大 | 天量滞涨或缩量反弹 | 放量突破有效，缩量冲高谨慎 |
| 风险收益 | 上方空间大于下方止损2倍 | 离压力位近、止损空间过大 | 只做盈亏比不低于2:1的交易 |

## 3-5天价格水位线规则
1. 观察线：当前价附近，不急于交易，等待量价确认。
2. 买入线：放量突破最近3-5日高点，或回踩5日线/前平台支撑不破。
3. 加仓线：突破后1-2日不跌回突破位，且主力资金继续净流入。
4. 止损线：跌破买入线下方3%-5%，或跌破最近重要支撑/5日线且无法收回。
5. 止盈线：短线涨幅达到6%-12%、触及前高/压力位，或出现放量滞涨时分批兑现。

## 明日盘中盯盘清单规则
### 盘前看什么
1. 集合竞价前检查同题材板块热度、隔夜消息、外围市场、目标股公告和龙虎榜/资金面变化。
2. 重点观察竞价量能是否明显放大、竞价涨跌幅是否强于板块、是否有大单抢筹或核按钮。
3. 若竞价低于关键支撑或题材明显退潮，短线策略优先从“进攻”切换为“防守”。

### 开盘30分钟怎么判断
1. 强势确认：高开后不回补缺口、站稳分时均线、成交量放大且板块同步走强。
2. 回踩确认：低开或平开后快速收回关键水位，回踩不破5日线/前平台。
3. 风险信号：高开低走、跌破分时均线无法收回、放量下杀或板块龙头跳水。

### 盘中什么时候加/减仓
1. 加仓条件：突破买入线后回踩不破、主力资金继续净流入、板块至少有2-3只个股同步走强。
2. 减仓条件：冲高到止盈线后量价背离、炸板/冲高回落、主力资金由流入转流出。
3. 止损条件：跌破止损线且10-15分钟无法收回，或板块热度明显退潮。

## 输出要求
- 必须给出买入观察线、突破买入线、回踩低吸线、止损线、第一止盈线、第二止盈线。
- 必须新增“明日盘中盯盘清单”，包含：盘前看什么、开盘30分钟怎么判断、盘中什么时候加/减仓。
- 若无法获取实时价格，应基于当前价字段缺失说明，并用“相对水位”表达：近5日高点、近5日低点、5日均线、前高压力。
- 必须说明适合3-5天短线、还是不适合短线参与。
- 必须结合市场热度、价格结构、主力动线三项给出结论。
""".strip()


@tool
def get_market_cycle_reference(
    curr_date: Annotated[str, "Date in YYYY-MM-DD format"],
) -> str:
    """
    Return a deterministic reference of major A-share bull/bear cycle turning points
    over the last 20 years, plus recurring opening-node patterns.
    Args:
        curr_date (str): Date in YYYY-MM-DD format
    Returns:
        str: Market cycle reference with turning points and pattern summary
    """
    return f"""
# A股近20年牛熊周期参考（截至 {curr_date}）

## 主要牛熊开启节点
| 阶段 | 启动/确认节点 | 代表指数表现 | 主要触发因素 | 结束/反转线索 |
|---|---|---|---|---|
| 2005-2007 大牛市 | 2005年股权分置改革落地、汇率升值、流动性扩张 | 上证综指约从998点上行至6124点 | 制度红利、企业盈利高增、居民资金入市 | 估值泡沫、印花税上调、货币收紧 |
| 2008 熊市 | 2007年10月高点后转弱，2008年全球金融危机确认 | 上证综指跌至1664点附近 | 外部危机、估值压缩、出口压力 | 4万亿刺激、信贷快速投放 |
| 2009 反弹牛 | 2008年11月政策刺激启动，2009年信贷放量 | 上证综指反弹至3478点附近 | 财政扩张、基建地产链修复、流动性宽松 | 信贷边际收紧、政策退出预期 |
| 2010-2013 结构熊 | 2010年地产调控和通胀压力抬头 | 指数震荡下行至1849点附近 | 经济增速换挡、产能过剩、创业板分化 | 货币宽松预期、改革叙事增强 |
| 2014-2015 杠杆牛 | 2014年沪港通、降息、融资余额快速上升 | 上证综指升至5178点 | 无风险利率下行、改革预期、杠杆资金 | 去杠杆、配资清理、成交极端放大 |
| 2015-2016 股灾熊 | 2015年6月高点后流动性踩踏 | 多轮急跌和熔断 | 杠杆出清、风险偏好坍塌 | 政策托底、估值消化 |
| 2016-2017 蓝筹慢牛 | 2016年供给侧改革、外资配置白马 | 沪深300和上证50强于小盘 | 盈利修复、机构化、低估值蓝筹重估 | 金融去杠杆、成长风格估值压力 |
| 2018 熊市 | 2018年去杠杆叠加中美贸易摩擦 | 上证综指跌至2440点附近 | 信用收缩、贸易摩擦、质押风险 | 民企纾困、减税降费、流动性改善 |
| 2019-2021 结构牛 | 2019年初宽信用与外资流入，2020年疫情后宽松 | 消费、医药、新能源、半导体轮动 | 全球流动性、产业景气、基金发行高峰 | 赛道拥挤、估值过高、政策/利率扰动 |
| 2021-2022 结构熊 | 2021年2月核心资产见顶，2022年外部加息与疫情冲击 | 创业板和赛道股大幅回撤 | 利率上行、盈利预期下修、地产信用风险 | 稳增长政策、疫情防控优化 |
| 2023-2024 弱修复震荡 | 2023年疫后修复不及预期，2024年政策托底强化 | 指数低位反复，红利资产占优 | 需求修复偏弱、地产调整、风险偏好低 | 政策组合拳、估值处历史低位、增量资金预期 |
| 2024-2026 政策修复观察期 | 2024年9月后货币/资本市场政策密集落地 | 市场由极端低估转向修复和分化 | 降准降息、并购重组、长期资金入市预期 | 需验证盈利周期、成交持续性和政策兑现 |

## 牛市开启节点共性
1. 政策底领先市场底：降准降息、财政扩张、资本市场改革、地产/信用风险缓释通常先出现。
2. 流动性拐点明确：社融、信贷、融资余额、北向/长期资金流入出现连续改善。
3. 估值处低位：指数市盈率/市净率进入历史低分位，破净和低成交常伴随底部区域。
4. 盈利或景气预期改善：PMI、工业利润、库存周期、行业景气开始从低位回升。
5. 成交确认：从缩量阴跌转为放量上涨，热点从防御扩散到成长/周期/券商等弹性板块。

## 熊市开启节点共性
1. 政策或流动性边际收紧：监管去杠杆、利率上行、信贷收缩或资金面从宽松转中性。
2. 估值过热：热门板块估值处高分位，基金发行和融资交易过热。
3. 盈利预期转弱：宏观需求、行业景气或公司盈利无法支撑高估值。
4. 交易结构脆弱：杠杆、拥挤持仓、单一赛道过度一致，容易引发踩踏。
5. 外部冲击放大：全球金融危机、海外加息、贸易摩擦、地缘风险等常成为加速器。

## 当前分析使用建议
- 把目标股票映射到所处风格：红利/周期/成长/消费/金融/科技。
- 判断当前更接近“政策底、市场底、盈利底”中的哪一阶段。
- 若政策底已出现但盈利未确认，应降低仓位确定性，用分批和止损替代一次性重仓。
- 若成交持续放大且行业景气同步改善，可提高对中期趋势的权重。
""".strip()
