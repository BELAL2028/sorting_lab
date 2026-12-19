"""Algorithm 02 - Merge Sort.        Owner: Zyad Sabry

The algorithm is in _merge_sort() and _merge() below. Do not change sort(),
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

    Divide and conquer: split at mid = n // 2, sort each half, then merge them.
    """
    n = len(values)
    if n <= 1:                     # base case: already sorted, 0 comparisons
        return list(values), 0

    mid = n // 2
    left, left_comparisons = _merge_sort(values[:mid], steps, trace)
    right, right_comparisons = _merge_sort(values[mid:], steps, trace)
    merged, merge_comparisons = _merge(left, right, steps, trace)

    return merged, left_comparisons + right_comparisons + merge_comparisons


def _merge(
    left: list[int], right: list[int], steps: list[str], trace: bool
) -> tuple[list[int], int]:
    """Merge two sorted lists and return (merged list, number of key comparisons).

    On a tie the LEFT element is taken (left[i] <= right[j]), so the sort is stable.
    The index tests (i < len(left), j < len(right)) are not key comparisons.
    """
    merged: list[int] = []
    i = 0                          # next element of left
    j = 0                          # next element of right
    comparisons = 0                # number of key comparisons (left[i] vs right[j])

    while i < len(left) and j < len(right):
        comparisons += 1
        if left[i] <= right[j]:
            merged.append(left[i])
            i += 1
        else:
            merged.append(right[j])
            j += 1

    # One half is finished: copy the rest of the other one without comparing.
    merged.extend(left[i:])
    merged.extend(right[j:])

    if trace:
        steps.append(f"merge {left} + {right} -> {merged} (comparisons: {comparisons})")

    return merged, comparisons


if __name__ == "__main__":
    # Quick self-test on the project's test inputs (run: python merge_sort.py)
    tests = {
        "n=8 Section 5": [9, 3, 7, 5, 6, 4, 8, 2],
        "n=10 sorted":   list(range(1, 11)),
        "n=10 reversed": list(range(10, 0, -1)),
        "n=10 test":     [38, 27, 43, 3, 9, 82, 10, 15, 64, 51],
    }
    for name, arr in tests.items():
        r = sort(arr, trace=True)
        print(f"--- {name}: comparisons = {r['comparisons']}")
        for line in r["trace"]:
            print("   ", line)
        print("    result:", r["sorted_array"])
