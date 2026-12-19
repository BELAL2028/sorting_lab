# Sorting Lab

Project 01 of the Algorithm Design course: five sorting algorithms run on the same
arrays, with every comparison counted.

## Run it

Python 3.9 or newer is enough. There is nothing to install.

```
python main.py    # text menu in the terminal
python gui.py     # the same program as a page in the browser (Ctrl+C stops it)
```

On Linux and macOS the command may be `python3`.

## Team

| # | Algorithm | File | Owner |
|---|---|---|---|
| 1 | Insertion sort | `insertion_sort.py` | Omar Hossam Mohamed Mostafa |
| 2 | Merge sort | `merge_sort.py` | Zyad Sabry |
| 3 | Quick sort | `quick_sort.py` | Ibrahem Mohamed |
| 4 | Counting sort | `counting_sort.py` | Nour Allah |
| 5 | Radix sort (LSD) | `radix_sort.py` | Belal Abdelsatar (team leader) |

`main.py` holds the shared parts: the menu, the arrays, the test inputs and the results table.

## Results: number of comparisons

| Algorithm | Input kind | n = 10 | n = 100 | n = 1000 |
|---|---|---:|---:|---:|
| Insertion sort | Sorted | 9 | 99 | 999 |
| Insertion sort | Reversed | 45 | 4,950 | 499,500 |
| Insertion sort | Random | 34 | 2,597 | 249,438 |
| Merge sort | Sorted | 15 | 316 | 4,932 |
| Merge sort | Reversed | 19 | 356 | 5,044 |
| Merge sort | Random | 23 | 553 | 8,715 |
| Quick sort | Sorted | 63 | 5,148 | 501,498 |
| Quick sort | Reversed | 63 | 5,148 | 501,498 |
| Quick sort | Random | 37 | 745 | 11,917 |

Counting sort and radix sort never compare two elements, so the program shows N/A for them.
Random arrays are the numbers 1 to n, shuffled with seed 42.

Which algorithm we would pick for each input, and why: [CHOICE.md](CHOICE.md).
