from framework.response_checks import assert_field_types, assert_required_fields, decimal_value


MARKET_FIELDS = {
    **dict.fromkeys(
        (
            "name", "stock", "money", "stockPrec", "moneyPrec", "feePrec",
            "makerFee", "takerFee", "minAmount", "minTotal", "maxTotal",
            "type", "tickSize", "stepSize",
        ),
        str,
    ),
    **dict.fromkeys(("tradesEnabled", "isCollateral", "isTradFiFutures"), bool),
}
TICKER_FIELDS = {
    "base_id": int, "quote_id": int, "last_price": str, "quote_volume": str,
    "base_volume": str, "isFrozen": bool, "change": str,
}
ORDER_BOOK_FIELDS = {"ticker_id": str, "timestamp": int, "asks": list, "bids": list}
TRADE_FIELDS = {
    "tradeID": int, "price": str, "quote_volume": str, "base_volume": str,
    "trade_timestamp": int, "type": str, "rpi": bool,
}


def assert_market_contracts(markets):
    for market in markets:
        assert_required_fields(market, MARKET_FIELDS)
        assert "delistedAt" in market, market
        assert market["delistedAt"] is None or type(market["delistedAt"]) is int, market
        for field in ("stockPrec", "moneyPrec", "feePrec"):
            digits = market[field].removeprefix("-")
            assert digits.isascii() and digits.isdigit(), (market["name"], field, market[field])


def assert_ticker_field_types(tickers):
    for ticker in tickers.values():
        assert_field_types(ticker, TICKER_FIELDS)


def assert_order_book_levels(levels, *, descending):
    prices = []
    for level in levels:
        assert isinstance(level, list) and len(level) == 2, level
        price, amount = map(decimal_value, level)
        assert price > 0 and amount > 0, level
        prices.append(price)

    assert prices == sorted(set(prices), reverse=descending), prices
    return prices


def assert_trade_contracts(trades):
    for trade in trades:
        assert_required_fields(trade, TRADE_FIELDS)
        assert trade["type"] in ("buy", "sell"), trade
        assert trade["tradeID"] > 0 and trade["trade_timestamp"] > 0, trade
        for field in ("price", "quote_volume", "base_volume"):
            assert decimal_value(trade[field]) > 0, (field, trade)
