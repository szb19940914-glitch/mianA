from unittest.mock import MagicMock

from tradingagents.agents.analysts.market_cycle_analyst import create_market_cycle_analyst
from tradingagents.agents.utils.signal_data_tools import get_market_cycle_reference
from tradingagents.graph.conditional_logic import ConditionalLogic
from tradingagents.graph.propagation import Propagator


def test_market_cycle_reference_includes_bull_bear_nodes():
    report = get_market_cycle_reference.invoke({"curr_date": "2026-06-04"})

    assert "A股近20年牛熊周期参考" in report
    assert "2005-2007 大牛市" in report
    assert "2018 熊市" in report
    assert "牛市开启节点共性" in report
    assert "熊市开启节点共性" in report


def test_market_cycle_agent_writes_report_when_no_tool_calls():
    response = MagicMock(content="## 近20年牛熊周期报告", tool_calls=[])
    llm = MagicMock()
    llm.bind_tools.return_value = lambda _: response

    analyst = create_market_cycle_analyst(llm)
    result = analyst(
        {
            "company_of_interest": "000001",
            "trade_date": "2026-06-04",
            "messages": [("human", "000001")],
        }
    )

    assert result["market_cycle_report"] == "## 近20年牛熊周期报告"
    assert result["messages"] == [response]
    tools = llm.bind_tools.call_args.args[0]
    assert [tool.name for tool in tools] == ["get_market_cycle_reference"]


def test_market_cycle_state_and_routing_defaults():
    state = Propagator().create_initial_state("000001", "2026-06-04")
    assert state["market_cycle_report"] == ""

    logic = ConditionalLogic()
    no_tool_message = MagicMock(tool_calls=[])
    assert logic.should_continue_market_cycle({"messages": [no_tool_message]}) == "Msg Clear Market_cycle"

    tool_message = MagicMock(tool_calls=[{"name": "get_market_cycle_reference"}])
    assert logic.should_continue_market_cycle({"messages": [tool_message]}) == "tools_market_cycle"
