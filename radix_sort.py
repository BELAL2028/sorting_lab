"""Algorithm 05 - Radix Sort (LSD).        Owner: TODO (write your name)

YOUR JOB: complete _radix_sort() and _stable_digit_sort() below. Do not change
sort(), because main.py calls it the same way in all five algorithm files.
"""

from __future__ import annotations

ALGORITHM_NAME = "Radix Sort (LSD)"

# Shown by the program after the trace. Make sure you can explain every line.
NOTES = """\
Passes: one per digit of the LARGEST value (802 -> 3 passes). Shorter numbers act as
        if they had leading zeros, and after the last digit every digit is 0.
Stable: numbers with equal digits must keep their order, otherwise a pass would
        destroy the work of the earlier passes.
Time  : Theta(d(n + b)), with d digits in base b = 10. Elements are never compared."""


def sort(data: list[int], trace: bool = False) -> dict:
    """Shared interface: sort a copy of data and return the result dictionary."""
    values = list(data)  # our own copy: the original array is never modified
    steps: list[str] = []
    if any(value < 0 for value in values):
        raise ValueError("Radix Sort needs non-negative integers.")

    output = _radix_sort(values, steps, trace) if values else []

    return {
        "algorithm": ALGORITHM_NAME,
        "sorted_array": output,
        "comparisons": None,  # not a comparison sort: the program shows N/A
        "trace": steps,
    }


def _radix_sort(values: list[int], steps: list[str], trace: bool) -> list[int]:
    """Return a new sorted list. values is never empty here.

    TODO (owner):
      1. Start with exp = 1 (ones), then 10 (tens), 100 (hundreds), ...
      2. Repeat while max(values) // exp > 0:
             values = _stable_digit_sort(values, exp)
             if trace:
                 steps.append(f"after the {exp}s digit: {values}")
             exp *= 10
      3. return values
    """
    raise NotImplementedError  # TODO: delete this line when you finish


def _stable_digit_sort(values: list[int], exp: int) -> list[int]:
    """Return a new list ordered by one digit only: digit = (value // exp) % 10.

    TODO (owner): use counting sort on the digit (Section 6), so k = 9.
    Walk from RIGHT to LEFT in the placing step to keep it stable. Write it here:
    do not import counting_sort.py, so the two files stay independent.
    """
    raise NotImplementedError  # TODO: delete this line when you finish
