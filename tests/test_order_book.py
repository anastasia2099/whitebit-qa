import pytest

from framework.market_data_checks import ORDER_BOOK_FIELDS, assert_order_book_levels
from framework.response_checks import (
    assert_json_response,
    assert_required_fields,
    assert_validation_error,
)
from framework.settings import UNKNOWN_MARKET


ORDER_BOOK_ENTRY_POINT = "GET /api/v4/public/orderbook/{market}"


@pytest.mark.parametrize(("limit", "expected_depth"), [
    pytest.param(1, 1, id="one-level-per-side"),
    pytest.param(10, 10, id="ten-levels-per-side"),
    pytest.param(100, 100, id="maximum-depth"),
    pytest.param(0, 100, id="zero-uses-default-depth"),
    pytest.param(None, 100, id="omitted-limit-uses-default-depth"),
])
def test_order_book_returns_sorted_unique_levels_at_requested_depth(
    public_api, market, limit, expected_depth, checks,
):
    checks.start("Validate order book depth and price levels", entry_point=ORDER_BOOK_ENTRY_POINT)
    limit_description = "without a limit" if limit is None else f"with limit={limit}"
    checks.step(f"Request the {market} order book {limit_description}")
    with checks.expect(f"The {market} order book matches the expected schema"):
        book = assert_json_response(public_api.order_book(market, limit=limit))
        assert_required_fields(book, ORDER_BOOK_FIELDS)
        assert book["ticker_id"] == market
        assert book["timestamp"] > 0

    checks.step("Inspect the depth, prices and amounts on both sides")
    actual_depth = {"asks": len(book["asks"]), "bids": len(book["bids"])}
    expected_depth_by_side = {"asks": expected_depth, "bids": expected_depth}
    checks.deep_equal(actual_depth, expected_depth_by_side, f"Both sides of the order book have depth {expected_depth}")

    with checks.expect("Prices are sorted and unique, and all levels have positive amounts"):
        ask_prices = assert_order_book_levels(book["asks"], descending=False)
        bid_prices = assert_order_book_levels(book["bids"], descending=True)

    best_bid = bid_prices[0]
    best_ask = ask_prices[0]
    checks.less_than(best_bid, best_ask, "The best bid is below the best ask")


def test_order_book_rejects_unknown_market(public_api, checks):
    checks.start("Reject an order book request for an unknown market", entry_point=ORDER_BOOK_ENTRY_POINT)
    checks.step(f"Request the order book for {UNKNOWN_MARKET}")
    with checks.expect("The order book rejects an unknown market with HTTP 422"):
        assert_validation_error(public_api.order_book(UNKNOWN_MARKET), "market")


def test_order_book_rejects_non_integer_depth_limit(public_api, market, checks):
    checks.start("Reject a non-integer order book depth", entry_point=ORDER_BOOK_ENTRY_POINT)
    checks.step(f"Request the {market} order book with limit=abc")
    with checks.expect("The order book rejects a non-integer limit with HTTP 422"):
        assert_validation_error(public_api.order_book(market, limit="abc"), "limit")
