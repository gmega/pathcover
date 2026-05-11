"""Demo: a 5-step order-pricing pipeline.

Each step is a self-contained TypedDict-to-TypedDict function. The main body
composes them with `pathcover.cover` to discover one representative input per
reachable execution path, then re-runs the pipeline on each input so you can
see what the path produces.

Run with::

    conda run -n pathcover --no-capture-output python examples/order_pricing_demo.py
"""

from __future__ import annotations

from functools import reduce
from typing import TypedDict


class Order(TypedDict):
    count: int
    unit_price_cents: int
    tax_exempt: bool


class WithSubtotal(Order):
    subtotal_cents: int


class Discounted(WithSubtotal):
    discount_cents: int
    after_discount_cents: int


class Taxed(Discounted):
    tax_cents: int
    total_cents: int


class Categorized(Taxed):
    category: int  # 0 = small, 1 = medium, 2 = large


class FinalReceipt(TypedDict):
    total_cents: int
    category: int


def compute_subtotal(x: Order) -> WithSubtotal:
    return {
        "count": x["count"],
        "unit_price_cents": x["unit_price_cents"],
        "tax_exempt": x["tax_exempt"],
        "subtotal_cents": x["count"] * x["unit_price_cents"],
    }


def apply_volume_discount(x: WithSubtotal) -> Discounted:
    if x["subtotal_cents"] >= 10_000:  # $100+ → 10% off  # noqa: SIM108
        discount = x["subtotal_cents"] // 10
    else:
        discount = 0
    return {
        "count": x["count"],
        "unit_price_cents": x["unit_price_cents"],
        "tax_exempt": x["tax_exempt"],
        "subtotal_cents": x["subtotal_cents"],
        "discount_cents": discount,
        "after_discount_cents": x["subtotal_cents"] - discount,
    }


def apply_tax(x: Discounted) -> Taxed:
    if x["tax_exempt"]:  # noqa: SIM108
        tax = 0
    else:
        tax = x["after_discount_cents"] * 8 // 100  # 8% sales tax
    return {
        "count": x["count"],
        "unit_price_cents": x["unit_price_cents"],
        "tax_exempt": x["tax_exempt"],
        "subtotal_cents": x["subtotal_cents"],
        "discount_cents": x["discount_cents"],
        "after_discount_cents": x["after_discount_cents"],
        "tax_cents": tax,
        "total_cents": x["after_discount_cents"] + tax,
    }


def categorize(x: Taxed) -> Categorized:
    if x["total_cents"] < 5_000:
        cat = 0
    elif x["total_cents"] < 20_000:
        cat = 1
    else:
        cat = 2
    return {
        "count": x["count"],
        "unit_price_cents": x["unit_price_cents"],
        "tax_exempt": x["tax_exempt"],
        "subtotal_cents": x["subtotal_cents"],
        "discount_cents": x["discount_cents"],
        "after_discount_cents": x["after_discount_cents"],
        "tax_cents": x["tax_cents"],
        "total_cents": x["total_cents"],
        "category": cat,
    }


def finalize(x: Categorized) -> FinalReceipt:
    return {"total_cents": x["total_cents"], "category": x["category"]}


PIPELINE = [
    compute_subtotal,
    apply_volume_discount,
    apply_tax,
    categorize,
    finalize,
]


def run(record: Order) -> FinalReceipt:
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
