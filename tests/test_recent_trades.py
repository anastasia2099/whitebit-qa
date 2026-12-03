import pytest

from framework.market_data_checks import assert_trade_contracts
from framework.response_checks import assert_json_response, assert_validation_error
from framework.settings import UNKNOWN_MARKET


@pytest.mark.parametrize("side", [
    pytest.param(None, id="unfiltered"),
    pytest.param("buy", id="buy-only"),
    pytest.param("sell", id="sell-only"),
])
def test_recent_trades_return_valid_unique_fills_for_requested_side(
    public_api, market, side, checks,
):
    with checks.expect(f"Recent trades for {market} meet the schema and have unique IDs"):
        trades = assert_json_response(public_api.recent_trades(market, side=side))
        assert isinstance(trades, list) and 1 <= len(trades) <= 100
        assert_trade_contracts(trades)
        assert len({trade["tradeID"] for trade in trades}) == len(trades)

    if side is not None:
        checks.deep_equal(
            actual={trade["type"] for trade in trades},
            expected={side},
            message=f"The trade filter returns only {side} trades",
        )


def test_recent_trades_reject_unknown_market(public_api, checks):
    with checks.expect("The recent trades endpoint rejects an unknown market with HTTP 422"):
        assert_validation_error(public_api.recent_trades(UNKNOWN_MARKET), "market")


def test_recent_trades_reject_unsupported_side(public_api, market, checks):
    with checks.expect("The recent trades endpoint rejects an unsupported trade side with HTTP 422"):
        assert_validation_error(public_api.recent_trades(market, side="hold"), "type")
