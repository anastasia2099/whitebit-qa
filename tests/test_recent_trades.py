import pytest

from framework.market_data_checks import assert_trade_contracts
from framework.response_checks import assert_json_response, assert_validation_error
from framework.settings import UNKNOWN_MARKET


RECENT_TRADES_ENTRY_POINT = "GET /api/v4/public/trades/{market}"


@pytest.mark.parametrize("side", [
    pytest.param(None, id="unfiltered"),
    pytest.param("buy", id="buy-only"),
    pytest.param("sell", id="sell-only"),
])
def test_recent_trades_return_valid_unique_fills_for_requested_side(
    public_api, market, side, checks,
):
    checks.start("Validate recent trades and their side filter", entry_point=RECENT_TRADES_ENTRY_POINT)
    side_description = "without a side filter" if side is None else f"with type={side}"
    checks.step(f"Request recent trades for {market} {side_description}")
    with checks.expect(f"Recent trades for {market} meet the schema and have unique IDs"):
        trades = assert_json_response(public_api.recent_trades(market, side=side))
        assert isinstance(trades, list) and 1 <= len(trades) <= 100
        assert_trade_contracts(trades)
        assert len({trade["tradeID"] for trade in trades}) == len(trades)

    if side is not None:
        checks.step("Inspect the trade side in the response")
        actual_sides = {trade["type"] for trade in trades}
        expected_sides = {side}
        checks.deep_equal(actual_sides, expected_sides, f"The trade filter returns only {side} trades")


def test_recent_trades_reject_unknown_market(public_api, checks):
    checks.start("Reject a recent trades request for an unknown market", entry_point=RECENT_TRADES_ENTRY_POINT)
    checks.step(f"Request recent trades for {UNKNOWN_MARKET}")
    with checks.expect("The recent trades endpoint rejects an unknown market with HTTP 422"):
        assert_validation_error(public_api.recent_trades(UNKNOWN_MARKET), "market")


def test_recent_trades_reject_unsupported_side(public_api, market, checks):
    checks.start("Reject an unsupported trade side", entry_point=RECENT_TRADES_ENTRY_POINT)
    checks.step(f"Request recent trades for {market} with type=hold")
    with checks.expect("The recent trades endpoint rejects an unsupported trade side with HTTP 422"):
        assert_validation_error(public_api.recent_trades(market, side="hold"), "type")
