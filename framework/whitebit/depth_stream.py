import json
from time import monotonic

from websockets.sync.client import connect

from framework.settings import DEPTH_STREAM_URL, WEBSOCKET_CLOSE_TIMEOUT, WEBSOCKET_OPEN_TIMEOUT


class DepthStream:
    """Handle the WhiteBIT depth subscription and its wire format."""

    def __init__(self, market, depth):
        self.market = market
        self.depth = depth

    def __enter__(self):
        self._socket = connect(
            DEPTH_STREAM_URL,
            open_timeout=WEBSOCKET_OPEN_TIMEOUT,
            close_timeout=WEBSOCKET_CLOSE_TIMEOUT,
        )
        return self

    def __exit__(self, *_):
        self._socket.close()

    def subscribe(self, request_id):
        self._socket.send(json.dumps({
            "id": request_id,
            "method": "depth_subscribe",
            "params": [self.market, self.depth, "0", True],
        }))

    def receive_update(self, deadline):
        while (remaining := deadline - monotonic()) > 0:
            message = json.loads(self._socket.recv(timeout=remaining))
            if message.get("error"):
                raise RuntimeError(f"Depth subscription failed: {message}")
            if message.get("method") == "depth_update":
                full, update, market = message["params"]
                if market != self.market:
                    raise RuntimeError(f"Expected depth update for {self.market}, received {market}")
                return full, update
        raise TimeoutError("No depth_update before deadline")
