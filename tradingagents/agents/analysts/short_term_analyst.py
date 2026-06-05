from langchain_core.prompts import ChatPromptTemplate, MessagesPlaceholder
from tradingagents.agents.utils.agent_utils import (
    build_instrument_context,
    get_concept_blocks,
    get_dragon_tiger_board,
    get_fund_flow,
    get_hot_stocks,
    get_indicators,
    get_language_instruction,
    get_news,
    get_northbound_flow,
    get_short_term_trade_framework,
    get_stock_data,
)


def create_short_term_analyst(llm):
    """A-share 3-5 day short-term trading analyst with price waterline guidance."""

    def short_term_analyst_node(state):
        current_date = state["trade_date"]
        ticker = state["company_of_interest"]
        instrument_context = build_instrument_context(ticker)

        tools = [
            get_stock_data,
            get_indicators,
            get_hot_stocks,
            get_northbound_flow,
            get_concept_blocks,
            get_fund_flow,
            get_dragon_tiger_board,
            get_news,
            get_short_term_trade_framework,
        ]

        system_message = (
            "你是一位专注 A 股3-5个交易日节奏的短线操作分析师。你的任务不是给长期投资结论，"
            "而是根据当前市场热度、价格结构、成交量、主力资金动线、题材强度和风险收益比，"
            "为用户提供短线买入/卖出的价格水位线提示。"
            "\n\n必须优先调用工具获取："
            "\n- `get_short_term_trade_framework(curr_date)`：3-5天短线水位线框架"
            "\n- `get_stock_data(ticker, curr_date)` 与 `get_indicators(ticker, curr_date, indicators)`：价格、均线、技术结构"
            "\n- `get_fund_flow(ticker, curr_date, include_history=True)`：主力资金动线"
            "\n- `get_hot_stocks(curr_date)`、`get_concept_blocks(ticker)`：市场热度和题材强度"
            "\n- 需要时使用 `get_dragon_tiger_board`、`get_northbound_flow`、`get_news` 补充游资、北向和催化信息"
            "\n\n报告必须包含以下固定结构："
            "\n1. 短线参与结论：适合短线参与/只适合观察/不适合参与。"
            "\n2. 市场热度判断：热点扩散、成交活跃度、题材强度。"
            "\n3. 价格结构判断：支撑、压力、突破/回踩条件。"
            "\n4. 主力动线判断：主力资金、龙虎榜/大单、北向或行业资金。"
            "\n5. 3-5天价格水位线表：观察线、突破买入线、回踩低吸线、加仓线、止损线、第一止盈线、第二止盈线。"
            "\n6. 明日盘中盯盘清单：盘前看什么、开盘30分钟怎么判断、盘中什么时候加/减仓。"
            "\n7. 操作剧本：强势突破、回踩确认、冲高回落三种情景分别怎么做。"
            "\n\n水位线必须尽量给出明确价格；若工具没有返回实时/历史价格，使用相对水位表达，例如“近5日高点上方放量确认”“5日线不破低吸”“前低跌破止损”。"
            "所有建议必须注明只针对3-5个交易日短线，不构成投资建议。"
            + get_language_instruction()
        )

        prompt = ChatPromptTemplate.from_messages(
            [
                (
                    "system",
                    "You are a helpful AI assistant, collaborating with other assistants."
                    " Use the provided tools to progress towards answering the question."
                    " If you are unable to fully answer, that's OK; another assistant with different tools"
                    " will help where you left off. Execute what you can to make progress."
                    " If you or any other assistant has the FINAL TRANSACTION PROPOSAL: **BUY/HOLD/SELL** or deliverable,"
                    " prefix your response with FINAL TRANSACTION PROPOSAL: **BUY/HOLD/SELL** so the team knows to stop."
                    " You have access to the following tools: {tool_names}.\n{system_message}"
                    "For your reference, the current date is {current_date}. {instrument_context}",
                ),
                MessagesPlaceholder(variable_name="messages"),
            ]
        )

        prompt = prompt.partial(system_message=system_message)
        prompt = prompt.partial(tool_names=", ".join([tool.name for tool in tools]))
        prompt = prompt.partial(current_date=current_date)
        prompt = prompt.partial(instrument_context=instrument_context)

        chain = prompt | llm.bind_tools(tools)
        result = chain.invoke(state["messages"])

        report = ""
        if len(result.tool_calls) == 0:
            report = result.content

        return {
            "messages": [result],
            "short_term_report": report,
        }

    return short_term_analyst_node
