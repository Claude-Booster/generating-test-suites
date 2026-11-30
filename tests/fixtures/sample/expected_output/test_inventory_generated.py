"""Golden example of what the skill generates for inventory.py (pytest style, matching the repo)."""
import pytest

from inventory import Stock, apply_discount, chunk, slugify


# ---- apply_discount ----

def test_apply_discount_bounds_zero_and_hundred_percent():
    # source: docstring (percent in 0-100); confidence: high
    assert apply_discount(80.0, 0) == 80.0
    assert apply_discount(80.0, 100) == 0.0


def test_apply_discount_rounds_to_two_places_characterization():
    # source: characterization (confidence: low). The docstring says nothing about rounding;
    # the 16.99 value is hand-calculated (19.99 * 0.85 = 16.9915) from what the code does.
    assert apply_discount(19.99, 15) == 16.99


@pytest.mark.parametrize("bad", [-0.01, 100.01])
def test_apply_discount_percent_just_outside_range_raises(bad):
    # source: docstring + raise; confidence: high
    with pytest.raises(ValueError, match="out of range"):
        apply_discount(10.0, bad)


# ---- chunk ----

def test_chunk_splits_with_short_final_piece():
    assert chunk([1, 2, 3, 4, 5], 2) == [[1, 2], [3, 4], [5]]


def test_chunk_empty_list_returns_empty():
    assert chunk([], 3) == []


def test_chunk_size_larger_than_list_returns_single_chunk():
    assert chunk([1, 2], 10) == [[1, 2]]


@pytest.mark.parametrize("bad", [0, -1])
def test_chunk_size_below_one_raises(bad):
    with pytest.raises(ValueError, match="positive"):
        chunk([1], bad)


# ---- slugify ----

def test_slugify_collapses_whitespace_and_lowercases_unicode():
    assert slugify("  Café   Menu\n2026 ") == "café-menu-2026"


def test_slugify_empty_string_returns_empty():
    assert slugify("") == ""


# ---- Stock ----

def test_stock_init_defaults_to_zero():
    # source: signature default; confidence: medium
    assert Stock().quantity == 0


def test_stock_remove_reduces_and_returns_quantity():
    assert Stock(5).remove(2) == 3


def test_stock_remove_exact_amount_reaches_zero():
    assert Stock(2).remove(2) == 0


def test_stock_remove_insufficient_raises_and_leaves_quantity():
    s = Stock(1)
    with pytest.raises(ValueError, match="insufficient"):
        s.remove(2)
    assert s.quantity == 1


# suspected-defect: the docstring promises removal of `count` units, so a negative count
# should be rejected, but the code raises nothing and INCREASES stock. the xfail marker
# is applied in this golden copy; in real runs it needs user approval (human gate) first.
@pytest.mark.xfail(strict=True, reason="suspected defect: negative count increases stock")
def test_stock_remove_negative_count_should_raise():
    with pytest.raises(ValueError):
        Stock(5).remove(-5)
