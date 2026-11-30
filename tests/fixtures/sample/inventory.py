"""Tiny inventory helpers used as the worked example."""


def apply_discount(price: float, percent: float) -> float:
    """Return price reduced by percent (0-100). Raises ValueError if percent is outside 0-100."""
    if percent < 0 or percent > 100:
        raise ValueError("percent out of range")
    return round(price * (1 - percent / 100), 2)


def chunk(items: list, size: int) -> list:
    """Split items into lists of at most size elements. Raises ValueError if size < 1."""
    if size < 1:
        raise ValueError("size must be positive")
    return [items[i:i + size] for i in range(0, len(items), size)]


def slugify(title: str) -> str:
    """Lowercase title and join words with hyphens."""
    return "-".join(title.lower().split())


def _internal_helper(x):
    return x


class Stock:
    """Mutable stock counter."""

    def __init__(self, quantity: int = 0):
        self.quantity = quantity

    def remove(self, count: int) -> int:
        """Remove count units; raises KeyError-free ValueError when stock is insufficient."""
        if count > self.quantity:
            raise ValueError("insufficient stock")
        self.quantity -= count
        return self.quantity
