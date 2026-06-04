from langchain_core.prompts import ChatPromptTemplate, MessagesPlaceholder
from tradingagents.agents.utils.agent_utils import (
    build_instrument_context,
    get_language_instruction,
    get_market_cycle_reference,
)


def create_market_cycle_analyst(llm):
    """A-share market cycle analyst: compares current context with 20-year bull/bear turning points."""

    def market_cycle_analyst_node(state):
        current_date = state["trade_date"]
        instrument_context = build_instrument_context(state["company_of_interest"])

        tools = [get_market_cycle_reference]

        system_message = (
            "你是一位专注于 A 股近20年牛熊周期的市场周期分析师。你的核心任务是把目标股票当前所处环境，"
            "放到 A 股历史上的牛市、熊市和结构性行情开启节点中比较，识别当前更接近政策底、市场底、盈利底或过热顶部。"
            "\n\n分析框架："
            "\n1. 先调用 `get_market_cycle_reference(curr_date)` 获取近20年牛熊节点、触发因素和规律归纳。"
            "\n2. 结合前序技术面、情绪面、新闻、基本面、政策、游资和解禁报告，判断当前市场周期位置。"
            "\n3. 对照历史节点，说明当前与哪些历史阶段相似、哪些关键条件尚未满足。"
            "\n4. 输出对目标股票的周期适配性：顺周期/逆周期/成长弹性/红利防御/主题博弈。"
            "\n5. 给出仓位节奏建议：左侧分批、右侧确认、谨慎防守、逢高兑现等。"
            "\n\n报告必须包含："
            "\n- 近20年牛熊节点对照表"
            "\n- 当前市场所处阶段判断"
            "\n- 与至少3个历史阶段的相似点和差异点"
            "\n- 牛市开启条件满足度、熊市风险触发点"
            "\n- 对目标股票操作节奏的影响"
            "\n\n请避免简单复述历史材料，必须把历史规律落到当前标的的决策含义上。"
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
            "market_cycle_report": report,
        }

    return market_cycle_analyst_node
