# Mixed human + AI code — attribution is recorded only for AI-accepted blocks.


def validate_input(data: dict) -> bool:
    """Human-written."""
    return bool(data.get("user_id"))


def fetch_orders(user_id: str) -> list:
    """AI-generated block (blk captured by IDE hook)."""
    # Copilot suggested this API call — may be hallucinated
    return orders.getAllV2(user_id)  # noqa: F821


def calculate_tax(amount: float, rate: float) -> float:
    """AI-generated block (blk captured by IDE hook)."""
    return round(amount * rate, 2)
