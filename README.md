# pathcover

Path-cover a small Python pipeline DSL: given a sequence of dict-to-dict
functions, return one input record per reachable execution path through the
composed pipeline. Built on top of [CrossHair](https://github.com/pschanely/CrossHair).

## Usage

```python
from typing import TypedDict
from pathcover import cover

class Rec(TypedDict):
    a: int

def step(x: Rec) -> Rec:
    if x["a"] > 0:
        return {"a": 1}
    else:
        return {"a": -1}

inputs = cover([step])  # → [{"a": <positive>}, {"a": <non-positive>}]
```

Each pipeline step must annotate its input/output as a `TypedDict` so CrossHair
can explore field *values* instead of enumerating field *names*. Nested
TypedDicts are supported; see CLAUDE.md for the contract and a known PEP 563
caveat around iterated `list[T]` fields.

## Examples

Two runnable demos in `examples/`:

- `order_pricing_demo.py` — 5-step pipeline of arithmetic + branches.
- `cart_invoicing_demo.py` — 5-step pipeline including a `for`-loop stage over `list[Item]`.

```sh
conda run -n pathcover --no-capture-output python examples/cart_invoicing_demo.py
```

## Development

See [CLAUDE.md](./CLAUDE.md) for the spec, methodology, and commands.
