"""Algorithm 05 - Radix Sort (LSD).        Owner: Belal Abdelsatar

The algorithm is in _radix_sort() and _stable_digit_sort() below. Do not change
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

    One stable pass per digit, from the ones digit to the largest value's last digit.
    """
    largest = max(values)
    exp = 1                        # 1 = ones, 10 = tens, 100 = hundreds, ...

    while largest // exp > 0:      # the largest value still has a digit here
        values = _stable_digit_sort(values, exp)
        if trace:
            steps.append(f"after the {exp}s digit: {values}")
        exp *= 10

    return values


def _stable_digit_sort(values: list[int], exp: int) -> list[int]:
    """Return a new list ordered by one digit only: digit = (value // exp) % 10.

    This is counting sort on the digit, so k = 9.
    """
    # Count: count[d] = how many values have the digit d.
    count = [0] * 10
    for x in values:
        count[(x // exp) % 10] += 1

    # Running sum: count[d] = how many values have a digit <= d.
    for d in range(1, 10):
        count[d] += count[d - 1]

    # Place: from RIGHT to LEFT, so values with equal digits keep their order.
    output = [0] * len(values)
    for x in reversed(values):
        d = (x // exp) % 10
        output[count[d] - 1] = x
        count[d] -= 1

    return output


if __name__ == "__main__":
    # Quick self-test on the project's test input (run: python radix_sort.py)
    r = sort([170, 45, 75, 90, 802, 24, 2, 66], trace=True)
    for line in r["trace"]:
        print(line)
    print("result:", r["sorted_array"])
