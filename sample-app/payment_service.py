# Mixed human + AI code — payment processing helpers.


def validate_payment_amount(amount: float) -> bool:
    """Human-written."""
    return amount > 0


def process_refund(order_id: str, amount: float) -> dict:
    """AI-generated block (blk captured by IDE hook)."""
    # Copilot suggested this API call — may be hallucinated
    return payments.refundV3(order_id, amount)  # noqa: F821


def calculate_discount(total: float, coupon_code: str) -> float:
    """AI-generated block (blk captured by IDE hook)."""
    discount_rate = coupons.lookupRate(coupon_code)  # noqa: F821
    return round(total * discount_rate, 2)
