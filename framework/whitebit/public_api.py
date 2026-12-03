import requests

from framework.settings import HTTP_TIMEOUT, PUBLIC_API_URL


class PublicMarketAPI:
    """Expose WhiteBIT public endpoints as market-data operations."""

    def __init__(self, session: requests.Session):
        self._session = session

    def markets(self):
        return self._get("markets")

    def tickers(self):
        return self._get("ticker")

    def order_book(self, market, *, limit=None, aggregation=None):
        return self._get(f"orderbook/{market}", limit=limit, level=aggregation)

    def recent_trades(self, market, *, side=None):
        return self._get(f"trades/{market}", type=side)

    def _get(self, path, **params):
        return self._session.get(
            f"{PUBLIC_API_URL}/{path}",
            params={key: value for key, value in params.items() if value is not None},
            headers={"Accept": "application/json"},
            timeout=HTTP_TIMEOUT,
        )
