import logging

import pytest
import requests

from framework.checks import Checks
from framework.settings import REFERENCE_MARKET, STREAM_DEPTH
from framework.whitebit.order_book import OrderBook
from framework.whitebit.public_api import PublicMarketAPI


@pytest.fixture
def checks():
    return Checks(logging.getLogger("whitebit.tests").info)


@pytest.fixture(scope="session")
def market():
    return REFERENCE_MARKET


@pytest.fixture
def public_api():
    with requests.Session() as session:
        yield PublicMarketAPI(session)


@pytest.fixture
def local_order_book():
    return OrderBook(STREAM_DEPTH)


@pytest.fixture
def order_book_updates():
    return {
        "initial_snapshot": {
            "update_id": 10,
            "asks": [["12", "2"], ["13", "1"]],
            "bids": [["10", "1"]],
        },
        "next_update": {
            "past_update_id": 10,
            "update_id": 15,
            "asks": [["12", "0"], ["13", "3"], ["11", "2"]],
            "bids": [[str(price), "2"] for price in range(1, 11)],
        },
        "out_of_sequence_update": {
            "past_update_id": 16,
            "update_id": 17,
            "asks": [["11", "0"]],
        },
        "recovery_snapshot": {
            "update_id": 18,
            "asks": [["14", "1"]],
        },
    }
