"""Driving CrossHair's path_cover over a composed pipeline of dict-to-dict steps."""

import inspect
from collections.abc import Callable
from functools import reduce
from typing import Any, get_type_hints

import crosshair.core_and_libs
from crosshair.fnutil import FunctionInfo
from crosshair.options import DEFAULT_OPTIONS
from crosshair.path_cover import CoverageType, path_cover

# Importing crosshair.core_and_libs registers CrossHair's opcode patches as a
# side effect. path_cover() raises CrossHairInternal without them. This bare
# reference marks the import as used for static analyzers.
crosshair.core_and_libs  # noqa: B018

PipelineStep = Callable[..., Any]


def cover(steps: list[PipelineStep]) -> list[dict[str, Any]]:
    """Return one input record per execution path of the composed pipeline.

    Each step must be a single-argument function annotated with a ``TypedDict``
    on both input and output (nested TypedDicts are supported). The first
    step's parameter can be named anything. Loose annotations like ``dict`` or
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
    # Always wrap in a synthetic `pipeline(x)` — this gives us (a) a canonical
    # parameter name for `cover` to extract by, and (b) a single place to
    # resolve PEP 563 string annotations against each step's own globals.
    head_param = next(iter(inspect.signature(steps[0]).parameters))
    head_hints = get_type_hints(steps[0])
    tail_hints = get_type_hints(steps[-1])

    def pipeline(x: Any) -> Any:
        return reduce(lambda acc, step: step(acc), steps, x)

    pipeline.__annotations__ = {
        "x": head_hints[head_param],
        "return": tail_hints.get("return", Any),
    }
    return pipeline
