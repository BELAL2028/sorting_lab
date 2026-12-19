"""Algorithm 03 - Quick Sort.        Owner: Ibrahem Mohamed

YOUR JOB: complete _quick_sort() and _partition() below. Do not change sort(),
because main.py calls it the same way in all five algorithm files.
"""

from __future__ import annotations

ALGORITHM_NAME = "Quick Sort"

# Shown by the program after the trace. Make sure you can explain every line.
NOTES = """\
Slow case: an already sorted (or reversed) array. The pivot is the first element,
           so it is the smallest (or largest) one and one side of every partition
           is empty. The problem shrinks by only 1 each time:
           T(n) = T(n - 1) + n  ->  Theta(n^2)
Good case: the pivot lands near the middle: T(n) = 2T(n/2) + n  ->  Theta(n log n)"""


def sort(data: list[int], trace: bool = False) -> dict:
    """Shared interface: sort a copy of data and return the result dictionary."""
    values = list(data)  # our own copy: the original array is never modified
    steps: list[str] = []

    # The section puts "infinity" after the last element so that i always stops.
    values.append(float("inf"))
    comparisons = _quick_sort(values, 0, len(values) - 1, steps, trace)
    values.pop()  # remove the infinity again

    return {
        "algorithm": ALGORITHM_NAME,
        "sorted_array": values,
        "comparisons": comparisons,
        "trace": steps,
    }


def _quick_sort(values: list, low: int, high: int, steps: list[str], trace: bool) -> int:
    """Sort values[low .. high - 1] in place and return the number of key comparisons.

    values[high] is not part of the range: it is the infinity, or an old pivot.

    TODO (owner):
      1. If the range has fewer than 2 elements (high - low < 2), return 0.
      2. split, comparisons = _partition(values, low, high, steps, trace)
      3. Sort the left side (low, split) and the right side (split + 1, high),
         and add their comparisons to the total.
      4. return the total
    """
    if high - low < 2:
        return 0

    split, comparisons = _partition(values, low, high, steps, trace)

    comparisons += _quick_sort(values, low, split, steps, trace)
    comparisons += _quick_sort(values, split + 1, high, steps, trace)

    return comparisons


def _partition(
    values: list, low: int, high: int, steps: list[str], trace: bool
) -> tuple[int, int]:
    """Partition around the first element and return (final pivot index, comparisons).

    TODO (owner): translate the partition from Section 5 (slide 34) line by line.
    Do not replace it with another partition from the internet.

        partition(l, h)
        {
            pivot = A[l];
            i = l; j = h;
            while (i < j)
            {
                do { i++; } while (A[i] <= pivot);
                do { j--; } while (A[j] > pivot);
                if (i < j) swap(A[i], A[j]);
            }
            swap(A[l], A[j]);
            return j;
        }

      * Python has no do-while. Move the index once, then loop:
            i += 1
            comparisons += 1
            while values[i] <= pivot: ...move i and count again...
      * Count every A[i] <= pivot and every A[j] > pivot. (i < j) compares
        indexes, not elements, so it is not counted.
      * After the final swap, record the array without the infinity:
            if trace:
                steps.append(f"pivot {pivot} -> index {j}: {values[:-1]}")
    """
    pivot = values[low]
    i = low
    j = high
    comparisons = 0

    while i < j:
        # Move i at least once, then continue while values[i] <= pivot.
        i += 1
        comparisons += 1
        while values[i] <= pivot:
            i += 1
            comparisons += 1

        # Move j at least once, then continue while values[j] > pivot.
        j -= 1
        comparisons += 1
        while values[j] > pivot:
            j -= 1
            comparisons += 1

        if i < j:
            values[i], values[j] = values[j], values[i]

    # Put the pivot into its final position.
    values[low], values[j] = values[j], values[low]

    if trace:
        steps.append(f"pivot {pivot} -> index {j}: {values[:-1]}")

    return j, comparisons
