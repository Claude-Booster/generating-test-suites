from inventory import apply_discount, slugify


def test_apply_discount_happy():
    assert apply_discount(100.0, 10) == 90.0


def test_slugify_happy():
    assert slugify("Hello World") == "hello-world"
