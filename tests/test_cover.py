from typing import TypedDict

from pathcover import cover


class Rec(TypedDict):
    a: int


def _identity(x: Rec) -> Rec:
    return {"a": x["a"]}


def test_cover_single_straightline_function_returns_at_least_one_input() -> None:
    inputs = cover([_identity])
    assert len(inputs) >= 1
    for record in inputs:
        assert set(record.keys()) == {"a"}
        assert isinstance(record["a"], int)


def _branch_on_sign(x: Rec) -> Rec:
    if x["a"] > 0:
        return {"a": 1}
    else:
        return {"a": -1}


def test_cover_exercises_both_branches_of_an_if() -> None:
    inputs = cover([_branch_on_sign])

    positive = [r for r in inputs if r["a"] > 0]
    non_positive = [r for r in inputs if r["a"] <= 0]
    assert positive, f"no input found exercising the True branch: {inputs!r}"
    assert non_positive, f"no input found exercising the False branch: {inputs!r}"


class _Tagged(TypedDict):
    a: int
    tag: int


def _classify(x: Rec) -> _Tagged:
    if x["a"] > 0:
        return {"a": x["a"], "tag": 1}
    else:
        return {"a": x["a"], "tag": 0}


def _amplify(x: _Tagged) -> _Tagged:
    if x["tag"] == 1:
        return {"a": x["a"] * 2, "tag": x["tag"]}
    else:
        return {"a": x["a"], "tag": x["tag"]}


def test_cover_enumerates_all_reachable_branch_combinations_across_pipeline() -> None:
    inputs = cover([_classify, _amplify])

    # The composed pipeline has two reachable branch combinations:
    #   (a > 0, tag == 1)  — both branches enter the "positive" arms
    #   (a <= 0, tag == 0) — both branches enter the "non-positive" arms
    # The other two combinations are infeasible because _classify forces the tag.
    positive_path = [r for r in inputs if r["a"] > 0]
    non_positive_path = [r for r in inputs if r["a"] <= 0]
    assert positive_path, f"positive pipeline path not covered: {inputs!r}"
    assert non_positive_path, f"non-positive pipeline path not covered: {inputs!r}"
