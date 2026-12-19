"""Algorithm 01 - Insertion Sort.        Owner: Omar Hossam Mohamed Mostafa

The algorithm is in _insertion_sort() below. Do not change sort(), because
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

    Every time an element a[i] is compared with the key (a[i] > key) we add 1.
    The index test (i >= 0) is not a key comparison. The comparison that stops
    the while loop (a[i] <= key) is counted too; the loop that stops only
    because i < 0 has no such final comparison.
    """
    comparisons = 0  # number of key comparisons (a[i] > key)
    n = len(values)

    for j in range(1, n):          # values[0] alone is already "sorted"
        key = values[j]            # the element we are inserting
        i = j - 1                  # last element of the sorted part

        while i >= 0:              # index test: NOT counted
            comparisons += 1       # one key comparison: values[i] vs key
            if values[i] > key:
                values[i + 1] = values[i]   # shift the bigger element right
                i -= 1
            else:
                break              # values[i] <= key: stop (this one was counted)

        values[i + 1] = key        # put the key in its place

        if trace:
            steps.append(f"insert {key}: {values}")

    return comparisons


if __name__ == "__main__":
    # Quick self-test on the project's test input (run: python insertion_sort.py)
    tests = {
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

    for n in (1000,):
        s = sort(list(range(1, n + 1)))["comparisons"]
        r = sort(list(range(n, 0, -1)))["comparisons"]
        print(f"n={n}: sorted = {s} (n-1 = {n - 1}), "
              f"reversed = {r} (n(n-1)/2 = {n * (n - 1) // 2})")
