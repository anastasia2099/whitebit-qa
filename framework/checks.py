from contextlib import contextmanager


class Checks:
    def __init__(self, log):
        self._log = log

    @contextmanager
    def expect(self, message):
        """Log an expectation and include it in any assertion failure."""
        self._log(message)
        try:
            yield
        except AssertionError as error:
            error.args = (f"{message}\n{error}".rstrip(),)
            raise

    def deep_equal(self, actual, expected, message):
        with self.expect(message):
            assert actual == expected

    def less_than(self, actual, limit, message):
        with self.expect(message):
            assert actual < limit
