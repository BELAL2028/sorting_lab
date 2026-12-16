"""Algorithm 04 - Counting Sort.        Owner: TODO (write your name)

YOUR JOB: complete _counting_sort() below. Do not change sort(), because
main.py calls it the same way in all five algorithm files.
"""

from __future__ import annotations

ALGORITHM_NAME = "Counting Sort"

# Shown by the program after the trace. Make sure you can explain every line.
NOTES = """\
Time      : Theta(n + k), where k is the largest value. Elements are never compared.
Bad choice: when k is much larger than n. For n = 1000 and values up to 10^9 it needs
            about 10^9 steps and cells, while merge sort needs about 10^4 steps.
            It also cannot sort negative numbers or fractions directly."""


def sort(data: list[int], trace: bool = False) -> dict:
    """Shared interface: sort a copy of data and return the result dictionary."""
    values = list(data)  # our own copy: the original array is never modified
    steps: list[str] = []
    if any(value < 0 for value in values):
        raise ValueError("Counting Sort needs non-negative integers.")

    output = _counting_sort(values, steps, trace) if values else []

    return {
        "algorithm": ALGORITHM_NAME,
        "sorted_array": output,
        "comparisons": None,  # not a comparison sort: the program shows N/A
        "trace": steps,
    }


def _counting_sort(values: list[int], steps: list[str], trace: bool) -> list[int]:
    """Return a new sorted list. values is never empty here, and k = max(values).

    TODO (owner): the three steps from Section 6.
      1. Count: c[v] = how many times v appears (c has k + 1 cells).
             if trace:
                 steps.append(f"c = {c}")
      2. Running sum: s[v] = how many numbers are <= v. Build s as a new list
         so that c stays unchanged. Record it NOW, because step 3 changes s.
             if trace:
                 steps.append(f"s = {s}")
      3. Place: walk the input from RIGHT to LEFT (this keeps the sort stable),
         put each x at B[s[x] - 1], then decrease s[x] by 1.
             if trace:
                 steps.append(f"B = {B}")
      4. return B
    """
    raise NotImplementedError  # TODO: delete this line when you finish
