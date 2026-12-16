"""Algorithm 02 - Merge Sort.        Owner: TODO (write your name)

YOUR JOB: complete _merge_sort() and _merge() below. Do not change sort(),
because main.py calls it the same way in all five algorithm files.
"""

from __future__ import annotations

ALGORITHM_NAME = "Merge Sort"

# Shown by the program after the trace. Make sure you can explain every line.
NOTES = """\
Recurrence : T(n) = 2T(n/2) + n, T(1) = 1  ->  Theta(n log n) for every input kind
Comparisons: merging two halves of n items in total costs at most n - 1 comparisons.
             When one half is empty, the rest is copied without comparing."""


def sort(data: list[int], trace: bool = False) -> dict:
    """Shared interface: sort a copy of data and return the result dictionary."""
    values = list(data)  # our own copy: the original array is never modified
    steps: list[str] = []

    sorted_values, comparisons = _merge_sort(values, steps, trace)

    return {
        "algorithm": ALGORITHM_NAME,
        "sorted_array": sorted_values,
        "comparisons": comparisons,
        "trace": steps,
    }


def _merge_sort(values: list[int], steps: list[str], trace: bool) -> tuple[list[int], int]:
    """Return (sorted list, number of key comparisons).

    TODO (owner): divide and conquer.
      1. Base case: 0 or 1 element is already sorted, with 0 comparisons.
      2. Split at mid = len(values) // 2: left = values[:mid], right = values[mid:]
         (the brief fixes this split, and a different one changes the counts).
      3. Sort each half with _merge_sort, then join them with _merge.
      4. Total = left comparisons + right comparisons + merge comparisons.
    """
    raise NotImplementedError  # TODO: delete this line when you finish


def _merge(
    left: list[int], right: list[int], steps: list[str], trace: bool
) -> tuple[list[int], int]:
    """Merge two sorted lists and return (merged list, number of key comparisons).

    TODO (owner):
      1. Compare left[i] with right[j], count it, and copy the smaller one.
      2. On a tie take the LEFT element, so use left[i] <= right[j].
         Careful: the Section 5 slide uses <, which takes the right element on
         ties. The project brief asks for the left one, so follow the brief.
      3. Copy what is left over without counting.
      4. Record every merge:
             if trace:
                 steps.append(f"merge {left} + {right} -> {merged}")
    """
    raise NotImplementedError  # TODO: delete this line when you finish
