from decimal import Decimal


def test_order_book_updates_price_levels_and_recovers_after_a_sequence_gap(
    local_order_book, order_book_updates, checks,
):
    checks.start("Update the local order book and recover after a sequence gap", entry_point="OrderBook.apply")
    book = local_order_book
    expected_accepted = True
    expected_rejected = False

    checks.step("Load the initial snapshot")
    initial_snapshot_accepted = book.apply(full=True, update=order_book_updates["initial_snapshot"])
    checks.deep_equal(
        initial_snapshot_accepted,
        expected_accepted,
        "The order book accepts the initial snapshot",
    )

    checks.step("Apply the next depth update and inspect the resulting levels")
    next_update_accepted = book.apply(full=False, update=order_book_updates["next_update"])
    checks.deep_equal(next_update_accepted, expected_accepted, "The order book accepts the next update")

    actual_updated_levels = {
        "asks": list(book.levels["asks"].items()),
        "bid_prices": list(book.levels["bids"]),
    }
    expected_updated_levels = {
        "asks": [(Decimal(11), Decimal(2)), (Decimal(13), Decimal(3))],
        "bid_prices": list(range(10, 0, -1)),
    }
    checks.deep_equal(
        actual_updated_levels,
        expected_updated_levels,
        "The updated price levels have the expected order and values",
    )

    checks.step("Send an update with a gap in its sequence and inspect the existing state")
    out_of_sequence_update_accepted = book.apply(
        full=False, update=order_book_updates["out_of_sequence_update"],
    )
    checks.deep_equal(
        out_of_sequence_update_accepted,
        expected_rejected,
        "The order book rejects an out-of-sequence update",
    )

    actual_state_after_gap = {
        "update_id": book.update_id,
        "ask_at_11_exists": Decimal(11) in book.levels["asks"],
    }
    expected_state_after_gap = {"update_id": 15, "ask_at_11_exists": True}
    checks.deep_equal(
        actual_state_after_gap,
        expected_state_after_gap,
        "The rejected update leaves the last update ID and price level intact",
    )

    checks.step("Load a fresh snapshot to recover from the gap")
    recovery_snapshot_accepted = book.apply(full=True, update=order_book_updates["recovery_snapshot"])
    checks.deep_equal(
        recovery_snapshot_accepted,
        expected_accepted,
        "The order book accepts a new snapshot after a sequence gap",
    )

    actual_recovered_levels = book.levels
    expected_recovered_levels = {"asks": {Decimal(14): Decimal(1)}, "bids": {}}
    checks.deep_equal(
        actual_recovered_levels,
        expected_recovered_levels,
        "The recovery snapshot replaces the local order book",
    )
