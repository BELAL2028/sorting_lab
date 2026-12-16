"""Sorting Lab - main program (Team Leader).

Run with:  python main.py

This file holds everything shared: menu, input, running the algorithms, results
table and trace display. The sorting code lives in the five algorithm files.

Shared interface: every algorithm file provides
    ALGORITHM_NAME   the name to display
    NOTES            short theory notes, shown after a trace
    sort(data, trace=False) -> {
        "algorithm":    str,
        "sorted_array": list[int],
        "comparisons":  int, or None for non-comparison sorts (shown as N/A),
        "trace":        list[str], empty unless trace=True,
    }
An unfinished algorithm raises NotImplementedError.
"""

from __future__ import annotations

import importlib
import random
import sys
from collections import Counter

ALGORITHM_FILES = ["insertion_sort", "merge_sort", "quick_sort", "counting_sort", "radix_sort"]

SIZES = [10, 100, 1000]
KINDS = ["Sorted", "Reversed", "Random"]
DEFAULT_SEED = 42  # the same seed always gives the same random array
MAX_CUSTOM_LENGTH = 1000
MAX_CUSTOM_VALUE = 1_000_000  # counting sort allocates one cell per possible value
LONG_TRACE = 20  # ask before printing the trace of a longer array

NOT_IMPLEMENTED = "Not Implemented Yet"

# Quick sort on a sorted array of 1000 elements recurses about 1000 levels deep,
# which is Python's default limit.
RECURSION_LIMIT = 5000

MIXED_10 = [38, 27, 43, 3, 9, 82, 10, 15, 64, 51]

# Inputs offered for each algorithm. "Brief" = official test input, copied exactly.
# "Section 5" = slide example, used where the brief gives no array.
TEST_INPUTS = {
    "insertion_sort": [
        ("Brief: 1 ... 10", list(range(1, 11))),
        ("Brief: 10 ... 1", list(range(10, 0, -1))),
        ("Brief: mixed, n = 10", MIXED_10),
        ("Brief: sorted, n = 1000", list(range(1, 1001))),
        ("Brief: reversed, n = 1000", list(range(1000, 0, -1))),
    ],
    "merge_sort": [
        ("Brief: 1 ... 10", list(range(1, 11))),
        ("Brief: 10 ... 1", list(range(10, 0, -1))),
        ("Brief: mixed, n = 10", MIXED_10),
        ("Section 5: n = 8 (print each merge)", [9, 3, 7, 5, 6, 4, 8, 2]),
    ],
    "quick_sort": [
        ("Section 5: partition example", [10, 16, 8, 12, 15, 6, 3, 9, 5]),
    ],
    "counting_sort": [("Brief: k = 4", [4, 1, 3, 4, 0, 2, 1, 4])],
    "radix_sort": [("Brief: radix input", [170, 45, 75, 90, 802, 24, 2, 66])],
}

MENU = """
==================== SORTING LAB ====================
  1. Generate a Sorted Array
  2. Generate a Reversed Array
  3. Generate a Random Array
  4. Enter a Custom Array
  5. Select Array Size
  6. Run All Implemented Algorithms
  7. Run a Specific Algorithm
  8. Display Detailed Execution Trace
  9. Display Results Table (n = 10, 100, 1000)
 10. Exit
-----------------------------------------------------"""


# ---------------------------------------------------------------- input handling

def read_choice(prompt: str, low: int, high: int) -> int:
    """Ask until the user types a whole number from low to high."""
    while True:
        text = input(prompt).strip()
        try:
            number = int(text)
        except ValueError:
            print(f"  '{text}' is not a whole number.")
            continue
        if low <= number <= high:
            return number
        print(f"  Please enter a number from {low} to {high}.")


def read_seed() -> int:
    """Ask for a random seed. Enter keeps the default."""
    while True:
        text = input(f"Random seed (Enter = {DEFAULT_SEED}): ").strip()
        if not text:
            return DEFAULT_SEED
        try:
            return int(text)
        except ValueError:
            print(f"  '{text}' is not a whole number.")


def parse_array(text: str) -> list[int]:
    """Turn '5, 3 8' or '[5, 3, 8]' into a list. Raise ValueError if it is invalid."""
    parts = text.strip().strip("[]").replace(",", " ").split()
    if not parts:
        raise ValueError("The array is empty.")
    if len(parts) > MAX_CUSTOM_LENGTH:
        raise ValueError(f"At most {MAX_CUSTOM_LENGTH} numbers are allowed.")

    values = []
    for part in parts:
        try:
            number = int(part)
        except ValueError:
            raise ValueError(f"'{part}' is not a whole number.") from None
        if abs(number) > MAX_CUSTOM_VALUE:
            raise ValueError(f"{number} is too large (limit: {MAX_CUSTOM_VALUE}).")
        values.append(number)
    return values


def read_custom_array() -> list[int]:
    """Ask until the user types a valid array."""
    while True:
        text = input("Enter whole numbers separated by spaces or commas: ")
        try:
            return parse_array(text)
        except ValueError as error:
            print(f"  {error}")


def select_size() -> int:
    """Let the user choose n = 10, 100 or 1000."""
    for number, size in enumerate(SIZES, start=1):
        print(f"  {number}. n = {size}")
    return SIZES[read_choice("Choose a size: ", 1, len(SIZES)) - 1]


# -------------------------------------------------------------- array generation

def generate_array(kind: str, n: int, seed: int = DEFAULT_SEED) -> list[int]:
    """Build a Sorted (1..n), Reversed (n..1) or Random (shuffled 1..n) array."""
    values = list(range(1, n + 1))
    if kind == "Reversed":
        values.reverse()
    elif kind == "Random":
        random.Random(seed).shuffle(values)
    return values


# ------------------------------------------------------------ running algorithms

def load_algorithms() -> dict:
    """Import the five files. A broken file is reported and the others still work."""
    algorithms = {}
    for file_name in ALGORITHM_FILES:
        try:
            algorithms[file_name] = importlib.import_module(file_name)
        except Exception as error:  # for example a SyntaxError in a teammate's file
            print(f"WARNING: cannot load {file_name}.py: {type(error).__name__}: {error}")
    return algorithms


def is_correctly_sorted(original: list[int], output: list[int]) -> bool:
    """True if output is in ascending order and holds the same values as original."""
    in_order = all(output[i] <= output[i + 1] for i in range(len(output) - 1))
    return in_order and Counter(original) == Counter(output)


def run_algorithm(module, data: list[int], kind: str, trace: bool = False) -> dict:
    """Run one algorithm and return its result plus kind, n and status.

    status is "OK", NOT_IMPLEMENTED, or a message that says what went wrong.
    """
    result = {
        "algorithm": module.ALGORITHM_NAME,
        "kind": kind,
        "n": len(data),
        "sorted_array": [],
        "comparisons": None,
        "trace": [],
        "status": "OK",
    }
    given = list(data)
    try:
        answer = module.sort(given, trace=trace)
        result["sorted_array"] = answer["sorted_array"]
        result["comparisons"] = answer["comparisons"]
        result["trace"] = answer["trace"]
        if given != data:
            result["status"] = "Error: the original array was modified"
        elif not is_correctly_sorted(data, answer["sorted_array"]):
            result["status"] = "Error: the output is not sorted correctly"
    except NotImplementedError:
        result["status"] = NOT_IMPLEMENTED
    except ValueError as error:
        result["status"] = f"Error: {error}"
    except Exception as error:  # a bug in one file must not stop the program
        result["status"] = f"Error: {type(error).__name__}: {error}"
    return result


def run_all(algorithms: dict, data: list[int], kind: str) -> list[dict]:
    """Run every algorithm on the same array."""
    return [run_algorithm(module, data, kind) for module in algorithms.values()]


def run_experiments(algorithms: dict) -> list[dict]:
    """Run every algorithm on sorted, reversed and random input for every size."""
    results = []
    for module in algorithms.values():
        for kind in KINDS:
            for n in SIZES:
                results.append(run_algorithm(module, generate_array(kind, n), kind))
    return results


# ----------------------------------------------------------------------- display

def format_array(values: list[int]) -> str:
    """Show short arrays in full, and only both ends of long ones."""
    if len(values) <= LONG_TRACE:
        return str(values)
    start = ", ".join(map(str, values[:8]))
    end = ", ".join(map(str, values[-4:]))
    return f"[{start}, ..., {end}]"


def format_comparisons(result: dict) -> str:
    """The text for the Comparisons column."""
    if result["status"] == NOT_IMPLEMENTED:
        return NOT_IMPLEMENTED
    if result["status"] != "OK":
        return "Error"
    if result["comparisons"] is None:
        return "N/A"
    return str(result["comparisons"])


def print_table(results: list[dict]) -> None:
    """Print: Algorithm | Input Kind | n | Comparisons."""
    line = "+" + "-" * 20 + "+" + "-" * 12 + "+" + "-" * 6 + "+" + "-" * 21 + "+"
    print(line)
    print(f"| {'Algorithm':<18} | {'Input Kind':<10} | {'n':>4} | {'Comparisons':>19} |")
    print(line)
    previous = None
    for result in results:
        if previous is not None and result["algorithm"] != previous:
            print(line)
        previous = result["algorithm"]
        print(
            f"| {result['algorithm']:<18} | {result['kind']:<10} "
            f"| {result['n']:>4} | {format_comparisons(result):>19} |"
        )
    print(line)
    print_errors(results)


def print_errors(results: list[dict]) -> None:
    """Explain every 'Error' cell below the table."""
    for result in results:
        if result["status"] not in ("OK", NOT_IMPLEMENTED):
            print(f"  {result['algorithm']} ({result['kind']}, n = {result['n']}): "
                  f"{result['status']}")


def print_result(data: list[int], result: dict) -> None:
    """Print the outcome of one algorithm, with its trace if there is one."""
    print(f"\n--- {result['algorithm']} ---")
    print(f"Input       : {format_array(data)}")
    if result["status"] != "OK":
        print(f"Status      : {result['status']}")
        return
    for number, step in enumerate(result["trace"], start=1):
        print(f"  Step {number}: {step}")
    print(f"Output      : {format_array(result['sorted_array'])}")
    print(f"Comparisons : {format_comparisons(result)}")


# ------------------------------------------------------------------ menu actions

def choose_algorithm(algorithms: dict) -> str:
    """Let the user pick an algorithm and return its file name."""
    names = list(algorithms)
    for number, name in enumerate(names, start=1):
        print(f"  {number}. {algorithms[name].ALGORITHM_NAME}")
    return names[read_choice("Choose an algorithm: ", 1, len(names)) - 1]


def choose_input(file_name: str, data: list[int], kind: str) -> tuple[list[int], str]:
    """Let the user pick the current array or one of the algorithm's test inputs."""
    options = [(f"Current array ({kind}, n = {len(data)})", data)] + TEST_INPUTS[file_name]
    for number, (label, values) in enumerate(options, start=1):
        print(f"  {number}. {label}: {format_array(values)}")
    choice = read_choice("Choose an input: ", 1, len(options))
    if choice == 1:
        return data, kind
    return options[choice - 1][1], "Test input"


def run_one_action(algorithms: dict, data: list[int], kind: str, trace: bool) -> None:
    """Menu options 7 and 8: run one algorithm, without or with its trace."""
    file_name = choose_algorithm(algorithms)
    module = algorithms[file_name]
    data, kind = choose_input(file_name, data, kind)
    if trace and len(data) > LONG_TRACE:
        answer = input(f"n = {len(data)} gives a very long trace. Print it? (y/n): ")
        trace = answer.strip().lower() in ("y", "yes")

    result = run_algorithm(module, data, kind, trace)
    print_result(data, result)
    if result["status"] == "OK":
        print(f"\nNotes:\n{module.NOTES}")


def show_current_array(data: list[int], kind: str) -> None:
    print(f"Current array: {kind}, n = {len(data)}: {format_array(data)}")


# --------------------------------------------------------------------- main loop

def main_loop(algorithms: dict) -> None:
    """Show the menu and carry out the choices until the user exits."""
    size = SIZES[0]
    kind = "Random"
    seed = DEFAULT_SEED
    data = generate_array(kind, size, seed)

    while True:
        print(MENU)
        show_current_array(data, kind)
        choice = read_choice("Your choice (1-10): ", 1, 10)

        if choice in (1, 2, 3):
            kind = KINDS[choice - 1]
            if kind == "Random":
                seed = read_seed()
            data = generate_array(kind, size, seed)
        elif choice == 4:
            kind = "Custom"
            data = read_custom_array()
        elif choice == 5:
            size = select_size()
            if kind == "Custom":
                print("Size saved for the next generated array. Your custom array is kept.")
            else:
                data = generate_array(kind, size, seed)
        elif choice == 6:
            print_table(run_all(algorithms, data, kind))
        elif choice in (7, 8):
            run_one_action(algorithms, data, kind, trace=(choice == 8))
        elif choice == 9:
            print(f"\nRandom arrays use seed {DEFAULT_SEED}.")
            print_table(run_experiments(algorithms))
        else:
            print("Goodbye!")
            return


def main() -> None:
    sys.setrecursionlimit(max(sys.getrecursionlimit(), RECURSION_LIMIT))
    algorithms = load_algorithms()
    if not algorithms:
        print("No algorithm file could be loaded.")
        return
    try:
        main_loop(algorithms)
    except (KeyboardInterrupt, EOFError):  # Ctrl+C or Ctrl+D
        print("\nGoodbye!")


if __name__ == "__main__":
    main()
