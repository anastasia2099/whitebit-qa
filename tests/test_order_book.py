import pytest

from framework.market_data_checks import ORDER_BOOK_FIELDS, assert_order_book_levels
from framework.response_checks import (
    assert_json_response,
    assert_required_fields,
    assert_validation_error,
)
from framework.settings import UNKNOWN_MARKET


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
    with checks.expect(f"The {market} order book has the expected schema with limit={limit}"):
        book = assert_json_response(public_api.order_book(market, limit=limit))
        assert_required_fields(book, ORDER_BOOK_FIELDS)
        assert book["ticker_id"] == market
        assert book["timestamp"] > 0

    checks.deep_equal(
        actual={"asks": len(book["asks"]), "bids": len(book["bids"])},
        expected={"asks": expected_depth, "bids": expected_depth},
        message=f"Both sides of the order book have depth {expected_depth}",
    )

    with checks.expect("Prices are sorted and unique, and all levels have positive amounts"):
        ask_prices = assert_order_book_levels(book["asks"], descending=False)
        bid_prices = assert_order_book_levels(book["bids"], descending=True)

    checks.less_than(bid_prices[0], ask_prices[0], "The best bid is below the best ask")


def test_order_book_rejects_unknown_market(public_api, checks):
    with checks.expect("The order book rejects an unknown market with HTTP 422"):
        assert_validation_error(public_api.order_book(UNKNOWN_MARKET), "market")


def test_order_book_rejects_non_integer_depth_limit(public_api, market, checks):
    with checks.expect("The order book rejects a non-integer limit with HTTP 422"):
        assert_validation_error(public_api.order_book(market, limit="abc"), "limit")
