from contextlib import contextmanager


class Checks:
    def __init__(self, log):
        self._log = log
        self._step_number = 0

    def start(self, title, *, entry_point):
        self._log(f"Test: {title}")
        self._log(f"Entry point: {entry_point}")

    def step(self, action):
        self._step_number += 1
        self._log(f"Step {self._step_number}: {action}")

    @contextmanager
    def expect(self, message):
        """Log an expectation and include it in any assertion failure."""
        self._log(f"Expected: {message}")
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
