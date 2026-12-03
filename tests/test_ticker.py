from framework.market_data_checks import TICKER_FIELDS, assert_ticker_field_types
from framework.response_checks import (
    assert_json_response,
    assert_required_fields,
    decimal_value,
)


def test_ticker_reports_valid_price_volume_and_change_for_reference_market(
    public_api, market, checks,
):
    checks.start("Validate ticker price, volumes and price change", entry_point="GET /api/v4/public/ticker")
    checks.step("Request tickers for all markets")
    with checks.expect(f"The ticker response includes {market} and uses the documented field types"):
        tickers = assert_json_response(public_api.tickers())
        assert isinstance(tickers, dict) and market in tickers
        assert_ticker_field_types(tickers)

    checks.step(f"Inspect the values in the {market} ticker")
    with checks.expect(f"The {market} ticker has a positive price, nonnegative volumes and a numeric change"):
        reference = tickers[market]
        assert_required_fields(reference, TICKER_FIELDS)
        assert decimal_value(reference["last_price"]) > 0
        assert decimal_value(reference["quote_volume"]) >= 0
        assert decimal_value(reference["base_volume"]) >= 0
        decimal_value(reference["change"])
