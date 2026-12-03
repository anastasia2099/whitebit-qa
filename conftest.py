from pytest import register_assert_rewrite


pytest_plugins = ("framework.fixtures",)

register_assert_rewrite(
    "framework.checks",
    "framework.response_checks",
    "framework.market_data_checks",
    "framework.depth_comparison",
)
