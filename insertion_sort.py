"""Algorithm 01 - Insertion Sort.        Owner: TODO (write your name)

YOUR JOB: complete _insertion_sort() below. Do not change sort(), because
main.py calls it the same way in all five algorithm files.
"""

from __future__ import annotations

ALGORITHM_NAME = "Insertion Sort"

# Shown by the program after the trace. Make sure you can explain every line.
NOTES = """\
Sorted input (best case)   : each key is compared once  -> n - 1 comparisons, Theta(n)
Reversed input (worst case): key number j is compared j times
                             -> 1 + 2 + ... + (n - 1) = n(n - 1)/2 comparisons, Theta(n^2)"""


def sort(data: list[int], trace: bool = False) -> dict:
    """Shared interface: sort a copy of data and return the result dictionary."""
    values = list(data)  # our own copy: the original array is never modified
    steps: list[str] = []

    comparisons = _insertion_sort(values, steps, trace)

    return {
        "algorithm": ALGORITHM_NAME,
        "sorted_array": values,
        "comparisons": comparisons,
        "trace": steps,
    }


def _insertion_sort(values: list[int], steps: list[str], trace: bool) -> int:
    """Sort values in place (ascending) and return the number of key comparisons.

    TODO (owner): write the insertion sort from Section 1 here.
      1. Start a local counter: comparisons = 0
      2. Count each time an element is compared with the key (a[i] > key).
         The index test (i >= 0) is NOT a key comparison. Remember to also
         count the last comparison, the one that stops the loop.
      3. After inserting each key, record the array:
             if trace:
                 steps.append(f"insert {key}: {values}")
      4. return comparisons
    """
    raise NotImplementedError  # TODO: delete this line when you finish
