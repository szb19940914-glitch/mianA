from unittest.mock import MagicMock

from tradingagents.agents.analysts.short_term_analyst import create_short_term_analyst
from tradingagents.agents.utils.signal_data_tools import get_short_term_trade_framework
from tradingagents.graph.conditional_logic import ConditionalLogic
from tradingagents.graph.propagation import Propagator
from web.components.report_viewer import _ANALYST_SECTIONS
from web.pdf_export import _REPORT_SECTIONS
from web.progress import PIPELINE_STAGES


def test_short_term_framework_includes_price_waterlines():
    report = get_short_term_trade_framework.invoke({"curr_date": "2026-06-04"})

    assert "A股3-5天短线操作框架" in report
    assert "市场热度" in report
    assert "主力动线" in report
    assert "突破买入线" in report
    assert "止损线" in report
    assert "第二止盈线" in report
    assert "明日盘中盯盘清单" in report
    assert "盘前看什么" in report
    assert "开盘30分钟怎么判断" in report
    assert "盘中什么时候加/减仓" in report


def test_short_term_is_first_analyst_surface():
    assert PIPELINE_STAGES[0]["id"] == "short_term"
    assert _ANALYST_SECTIONS[0][0] == "short_term_report"
    assert _REPORT_SECTIONS[0][0] == "short_term_report"


def test_short_term_agent_writes_report_when_no_tool_calls():
    response = MagicMock(content="## 3-5天短线操作报告", tool_calls=[])
    llm = MagicMock()
    llm.bind_tools.return_value = lambda _: response

    analyst = create_short_term_analyst(llm)
    result = analyst(
        {
            "company_of_interest": "000001",
            "trade_date": "2026-06-04",
            "messages": [("human", "000001")],
        }
    )

    assert result["short_term_report"] == "## 3-5天短线操作报告"
    assert result["messages"] == [response]
    tool_names = [tool.name for tool in llm.bind_tools.call_args.args[0]]
    assert "get_short_term_trade_framework" in tool_names
    assert "get_fund_flow" in tool_names
    assert "get_hot_stocks" in tool_names


def test_short_term_state_and_routing_defaults():
    state = Propagator().create_initial_state("000001", "2026-06-04")
    assert state["short_term_report"] == ""

    logic = ConditionalLogic()
    no_tool_message = MagicMock(tool_calls=[])
    assert logic.should_continue_short_term({"messages": [no_tool_message]}) == "Msg Clear Short_term"

    tool_message = MagicMock(tool_calls=[{"name": "get_short_term_trade_framework"}])
    assert logic.should_continue_short_term({"messages": [tool_message]}) == "tools_short_term"
