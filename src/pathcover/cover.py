"""Driving CrossHair's path_cover over a composed pipeline of dict-to-dict steps."""

from collections.abc import Callable
from functools import reduce
from typing import Any, get_type_hints

import crosshair.core_and_libs  # noqa: F401 pyright: ignore[reportUnusedImport]  — import side effect registers opcode patches
from crosshair.fnutil import FunctionInfo
from crosshair.options import DEFAULT_OPTIONS
from crosshair.path_cover import CoverageType, path_cover

PipelineStep = Callable[..., Any]


def cover(steps: list[PipelineStep]) -> list[dict[str, Any]]:
    """Return one input record per execution path of the composed pipeline.

    Each step must be a function annotated as ``(x: SomeTypedDict) -> SomeTypedDict``.
    Nested TypedDicts are supported. Loose annotations like ``dict`` or
    ``dict[str, int]`` make CrossHair explore the dict's *key set* symbolically
    and produce mostly KeyError paths — use TypedDict.
    """
    if not steps:
        raise ValueError("cover() requires at least one pipeline step")

    pipeline = _compose(steps)
    summaries = path_cover(
        FunctionInfo.from_fn(pipeline),
        DEFAULT_OPTIONS,
        CoverageType.PATH,
    )
    return [dict(s.args.arguments["x"]) for s in summaries if s.exc is None]


def _compose(steps: list[PipelineStep]) -> PipelineStep:
    if len(steps) == 1:
        return steps[0]

    # Resolve hints against each step's own globals so PEP 563 stringified
    # annotations (`from __future__ import annotations`) work too.
    head_hints = get_type_hints(steps[0])
    tail_hints = get_type_hints(steps[-1])

    def pipeline(x: Any) -> Any:
        return reduce(lambda acc, step: step(acc), steps, x)

    pipeline.__annotations__ = {
        "x": head_hints["x"],
        "return": tail_hints.get("return", Any),
    }
    return pipeline
