We define a pipeline as a sequence of processing steps over a record. The input record is x, the output is y, so we have:

f(x) = f_1(f_2(f_3(f_4(x))))

as a pipeline with 4 steps (f is the pipeline function).

The $f_i$ are computable functions written in a subset of Python. They manipulate dicts (i.e. take dict as input and dict as output). For simplicity, these functions can only contain:

1. Variable assignment/reassignment;
2. If statements;
3. For loops;
4. Transformations to the dict; i.e., fields can be renamed, dropped, or the dict can be reformatted into another dict.

I want to write a symbolic execution engine for this which allows me to partition the input space into equivalence classes and then generate test cases for each class. You can use existing tooling.

## Development Methodology

I want you to strive for simplicity. I also want you to ask questions when you need clarity.

I want you to follow a test-first approach (TDD), in which you _religiously_ follow the red-green-refactor cycle. Pay particular attention to the REFACTOR steps, and NEVER skip them.

You should use the `pathcover` conda env to install dependencies. You should use poetry to manage dependencies. Make sure to split dev and production dependencies correctly.
