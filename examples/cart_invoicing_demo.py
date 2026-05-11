"""Demo: a 5-step cart-invoicing pipeline whose first stage iterates a list.

The first stage runs `for item in cart["items"]:` over a TypedDict-typed list,
showing that pathcover can enumerate paths through symbolic loops. Each
distinct list length the loop sees is a different path through the pipeline,
which then composes with the if/else branches downstream.

Note: this module deliberately does NOT use `from __future__ import
annotations`. With PEP 563 stringification, CrossHair stops symbolically
exploring parameterised generic fields like `list[Item]` — it can no longer
resolve the inner element type at exploration time, so the loop collapses to
a single (empty-list) path. Plain TypedDict fields (`int`, `bool`) are
unaffected; see tests/test_future_annotations.py.

Run with::

    conda run -n pathcover --no-capture-output python examples/cart_invoicing_demo.py
"""

from functools import reduce
from typing import TypedDict


class Item(TypedDict):
    qty: int
    unit_price_cents: int


class Cart(TypedDict):
    items: list[Item]
    is_member: bool
    tax_exempt: bool


class WithSubtotal(Cart):
    subtotal_cents: int


class WithDiscount(WithSubtotal):
    discount_cents: int
    after_discount_cents: int


class WithShipping(WithDiscount):
    shipping_cents: int


class WithTax(WithShipping):
    tax_cents: int
    total_cents: int


class Receipt(TypedDict):
    item_count: int
    total_cents: int


def compute_line_totals(cart: Cart) -> WithSubtotal:
    subtotal = 0
    for item in cart["items"]:
        subtotal += item["qty"] * item["unit_price_cents"]
    return {
        "items": cart["items"],
        "is_member": cart["is_member"],
        "tax_exempt": cart["tax_exempt"],
        "subtotal_cents": subtotal,
    }


def apply_membership_discount(x: WithSubtotal) -> WithDiscount:
    if x["is_member"]:  # noqa: SIM108
        discount = x["subtotal_cents"] // 10  # 10% member discount
    else:
        discount = 0
    return {
        "items": x["items"],
        "is_member": x["is_member"],
        "tax_exempt": x["tax_exempt"],
        "subtotal_cents": x["subtotal_cents"],
        "discount_cents": discount,
        "after_discount_cents": x["subtotal_cents"] - discount,
    }


def add_shipping(x: WithDiscount) -> WithShipping:
    if x["after_discount_cents"] < 5_000:  # under $50  # noqa: SIM108
        shipping = 500  # $5 flat
    else:
        shipping = 0  # free shipping
    return {
        "items": x["items"],
        "is_member": x["is_member"],
        "tax_exempt": x["tax_exempt"],
        "subtotal_cents": x["subtotal_cents"],
        "discount_cents": x["discount_cents"],
        "after_discount_cents": x["after_discount_cents"],
        "shipping_cents": shipping,
    }


def apply_tax(x: WithShipping) -> WithTax:
    taxable = x["after_discount_cents"] + x["shipping_cents"]
    if x["tax_exempt"]:  # noqa: SIM108
        tax = 0
    else:
        tax = taxable * 8 // 100  # 8% sales tax
    return {
        "items": x["items"],
        "is_member": x["is_member"],
        "tax_exempt": x["tax_exempt"],
        "subtotal_cents": x["subtotal_cents"],
        "discount_cents": x["discount_cents"],
        "after_discount_cents": x["after_discount_cents"],
        "shipping_cents": x["shipping_cents"],
        "tax_cents": tax,
        "total_cents": taxable + tax,
    }


def summarize(x: WithTax) -> Receipt:
    return {
        "item_count": len(x["items"]),
        "total_cents": x["total_cents"],
    }


PIPELINE = [
    compute_line_totals,
    apply_membership_discount,
    add_shipping,
    apply_tax,
    summarize,
]


def run(record: Cart) -> Receipt:
    return reduce(lambda acc, step: step(acc), PIPELINE, record)


def main() -> None:
    from pathcover import cover

    inputs = cover(PIPELINE)
    print(f"Discovered {len(inputs)} path-covering input(s):\n")
    for i, inp in enumerate(inputs, start=1):
        out = run(inp)
        print(f"[{i}] input  = {dict(inp)}")
        print(f"    output = {dict(out)}")
        print()


if __name__ == "__main__":
    main()
