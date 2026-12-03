from framework.market_data_checks import assert_market_contracts
from framework.response_checks import assert_json_response


def test_markets_list_unique_pairs_with_valid_configuration(public_api, market, checks):
    with checks.expect("The market list is nonempty and follows the market schema"):
        markets = assert_json_response(public_api.markets())
        assert isinstance(markets, list) and markets
        assert_market_contracts(markets)

    with checks.expect(f"Market names are unique and include {market}"):
        markets_by_name = {item["name"]: item for item in markets}
        assert len(markets_by_name) == len(markets)
        assert market in markets_by_name
    reference = markets_by_name[market]
    checks.deep_equal(
        actual={"stock": reference["stock"], "money": reference["money"], "type": reference["type"]},
        expected={"stock": "BTC", "money": "USDT", "type": "spot"},
        message=f"{market} is a BTC/USDT Spot market",
    )
