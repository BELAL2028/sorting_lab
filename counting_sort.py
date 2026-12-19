"""Algorithm 04 - Counting Sort.        Owner: Nour Allah

The algorithm is in _counting_sort() below. Do not change sort(), because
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

    Three steps: count (c), running sum (s), place into the output (B).
    """
    n = len(values)
    k = max(values)

    # Step 1 - count: c[v] = how many times v appears.
    c = [0] * (k + 1)
    for x in values:
        c[x] += 1
    if trace:
        steps.append(f"c = {c}")

    # Step 2 - running sum: s[v] = how many numbers are <= v.
    s = list(c)                    # a new list, so c stays unchanged
    for v in range(1, k + 1):
        s[v] += s[v - 1]
    if trace:
        steps.append(f"s = {s}")   # recorded now, because step 3 changes s

    # Step 3 - place: from RIGHT to LEFT, so equal numbers keep their order.
    B = [0] * n
    for x in reversed(values):
        B[s[x] - 1] = x            # s[x] numbers are <= x, so x goes to index s[x] - 1
        s[x] -= 1                  # the next equal x goes one place to the left
    if trace:
        steps.append(f"B = {B}")

    return B


if __name__ == "__main__":
    # Quick self-test on the project's test input (run: python counting_sort.py)
    r = sort([4, 1, 3, 4, 0, 2, 1, 4], trace=True)
    for line in r["trace"]:
        print(line)
    print("result:", r["sorted_array"])
