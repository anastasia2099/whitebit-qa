from decimal import Decimal


BOOK_SIDES = ("asks", "bids")


class OrderBook:
    """Maintain the subscribed price levels and track update continuity."""

    def __init__(self, depth):
        self.depth = depth
        self.update_id = None
        self.levels = {side: {} for side in BOOK_SIDES}

    def apply(self, full, update):
        if full:
            self.levels = {side: {} for side in BOOK_SIDES}
        elif self.update_id is None or update["past_update_id"] != self.update_id:
            return False

        for side in BOOK_SIDES:
            levels = self.levels[side]
            for price, amount in update.get(side, ()):
                price, amount = Decimal(price), Decimal(amount)
                if amount == 0:
                    levels.pop(price, None)
                else:
                    levels[price] = amount
            self.levels[side] = dict(sorted(levels.items(), reverse=side == "bids")[:self.depth])
        self.update_id = update["update_id"]
        return True
