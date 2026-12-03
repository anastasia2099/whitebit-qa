from decimal import Decimal
from time import monotonic

import pytest

from framework.response_checks import assert_json_response
from framework.settings import COMPARISON_ATTEMPTS, COMPARISON_WINDOW, SNAPSHOT_TIMEOUT, STREAM_DEPTH
from framework.whitebit.depth_stream import DepthStream
from framework.whitebit.order_book import BOOK_SIDES, OrderBook


def assert_live_top_levels_match(public_api, market):
    matched, stable_mismatch = compare_live_top_levels(public_api, market)
    assert stable_mismatch is None, f"REST differs from a stable WebSocket top 10: {stable_mismatch}"
    if not matched:
        pytest.skip("No comparable REST and WebSocket snapshot during the live window")


def compare_live_top_levels(public_api, market):
    """Report a match, a stable mismatch, or an inconclusive comparison window."""
    book = OrderBook(STREAM_DEPTH)
    stable_mismatch = None

    with DepthStream(market, STREAM_DEPTH) as stream:
        for attempt in range(1, COMPARISON_ATTEMPTS + 1):
            if book.update_id is None:
                stream.subscribe(attempt)
                full, update = stream.receive_update(monotonic() + SNAPSHOT_TIMEOUT)
                assert full, "Depth subscription must start with a full snapshot"
                book.apply(full, update)

            data = assert_json_response(public_api.order_book(
                market, limit=STREAM_DEPTH, aggregation=0,
            ))
            assert data["ticker_id"] == market
            assert all(len(data[side]) == STREAM_DEPTH for side in BOOK_SIDES), data
            rest_levels = {
                side: {Decimal(price): Decimal(amount) for price, amount in data[side]}
                for side in BOOK_SIDES
            }
            before = {side: levels.copy() for side, levels in book.levels.items()}
            if before == rest_levels:
                return True, None

            deadline = monotonic() + COMPARISON_WINDOW
            changed = False
            while True:
                try:
                    full, update = stream.receive_update(deadline)
                except TimeoutError:
                    if not changed:
                        stable_mismatch = {"websocket": before, "rest": rest_levels}
                    break
                if not book.apply(full, update):
                    book = OrderBook(STREAM_DEPTH)
                    break
                changed |= book.levels != before
                if book.levels == rest_levels:
                    return True, None

    return False, stable_mismatch
