from __future__ import annotations

from typing import TypedDict

from pathcover import cover


class _In(TypedDict):
    a: int


class _Tagged(TypedDict):
    a: int
    sign: int


def _classify(x: _In) -> _Tagged:
    if x["a"] > 0:
        return {"a": x["a"], "sign": 1}
    else:
        return {"a": x["a"], "sign": -1}


def _propagate(x: _Tagged) -> _Tagged:
    return {"a": x["a"], "sign": x["sign"]}


def test_cover_resolves_stringified_annotations_from_user_module() -> None:
    """User modules that opt into PEP 563 (stringified annotations) must still work.

    With `from __future__ import annotations`, every annotation in this module
    is a `str` at runtime. cover() must resolve them against the user
    function's own globals — not against pathcover's module globals — before
    handing the composed pipeline to CrossHair.
    """
    inputs = cover([_classify, _propagate])

    positive = [r for r in inputs if r["a"] > 0]
    non_positive = [r for r in inputs if r["a"] <= 0]
    assert positive, f"True branch not covered: {inputs!r}"
    assert non_positive, f"False branch not covered: {inputs!r}"
