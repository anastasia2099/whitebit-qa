import pytest

from framework.depth_comparison import assert_live_top_levels_match


@pytest.mark.websocket
def test_rest_and_websocket_agree_on_top_ten_price_levels(public_api, market, checks):
    with checks.expect(f"REST and WebSocket agree on the top 10 prices and amounts for {market}"):
        assert_live_top_levels_match(public_api, market)
