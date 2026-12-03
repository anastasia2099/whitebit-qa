from decimal import Decimal


def test_order_book_updates_price_levels_and_recovers_after_a_sequence_gap(
    local_order_book, order_book_updates, checks,
):
    book = local_order_book
    with checks.expect("The order book accepts the initial snapshot and the next update"):
        assert book.apply(True, order_book_updates["initial_snapshot"])
        assert book.apply(False, order_book_updates["next_update"])
    checks.deep_equal(
        actual={
            "asks": list(book.levels["asks"].items()),
            "bid_prices": list(book.levels["bids"]),
        },
        expected={
            "asks": [(Decimal(11), Decimal(2)), (Decimal(13), Decimal(3))],
            "bid_prices": list(range(10, 0, -1)),
        },
        message="The updated price levels have the expected order and values",
    )

    with checks.expect("The order book rejects an out-of-sequence update"):
        assert not book.apply(False, order_book_updates["out_of_sequence_update"])
    checks.deep_equal(
        actual={"update_id": book.update_id, "ask_at_11_exists": Decimal(11) in book.levels["asks"]},
        expected={"update_id": 15, "ask_at_11_exists": True},
        message="The rejected update leaves the last update ID and price level intact",
    )

    with checks.expect("The order book accepts a new snapshot after a sequence gap"):
        assert book.apply(True, order_book_updates["recovery_snapshot"])
    checks.deep_equal(
        actual=book.levels,
        expected={"asks": {Decimal(14): Decimal(1)}, "bids": {}},
        message="The recovery snapshot replaces the local order book",
    )
