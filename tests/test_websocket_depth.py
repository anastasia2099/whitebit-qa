import pytest

from framework.depth_comparison import assert_live_top_levels_match


@pytest.mark.websocket
def test_rest_and_websocket_agree_on_top_ten_price_levels(public_api, market, checks):
    checks.start(
        "Compare the top 10 order book levels across WebSocket and REST",
        entry_point="WebSocket depth_subscribe and GET /api/v4/public/orderbook/{market}",
    )
    checks.step(f"Subscribe to depth updates and request the REST order book for {market}")
    with checks.expect(f"REST and WebSocket agree on the top 10 prices and amounts for {market}"):
        assert_live_top_levels_match(public_api, market)
