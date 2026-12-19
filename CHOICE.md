# Which algorithm would we pick?

| Input | Our pick | Comparisons at n = 1000 | Growth |
|---|---|---:|---|
| Sorted | Insertion sort | 999 | Θ(n) |
| Reversed | Merge sort | 5,044 | Θ(n log n) |
| Random | Merge sort | 8,715 | Θ(n log n) |
| Whole numbers from a small range | Counting sort | none | Θ(n + k) |

**Sorted: insertion sort.** Each new element is compared once with the one before it and
stays where it is, so the total is n − 1 = 999. Merge sort needs 4,932 because it splits and
merges even when there is nothing to fix. Quick sort is the worst choice, with 501,498: the
pivot is the first element, which is the smallest, so each partition removes only one element.

**Reversed: merge sort.** Its split does not depend on the order of the data, so it stays at
Θ(n log n). In insertion sort, every element passes all the elements before it, which gives
n(n − 1)/2 = 499,500 comparisons. Quick sort again gets the smallest or largest element as
its pivot and needs 501,498.

**Random: merge sort.** It made 8,715 comparisons and quick sort made 11,917. This was not one
lucky array: on 200 random arrays of 1000 numbers, merge sort always made fewer comparisons
(about 8,708 on average, against 12,251). Quick sort is still a reasonable choice when memory
matters, because it sorts inside the array, while merge sort needs a second array for merging.
Insertion sort made 249,438, so it is only suitable for small arrays.

**When the values are whole numbers.** Counting sort and radix sort do not compare elements, so
their work is measured in steps and not in comparisons.

- **Counting sort** takes Θ(n + k) steps, where k is the largest value. In our experiments k = n,
  so it is linear for all three kinds of input. It is a bad choice when k is much larger than n:
  sorting 1000 numbers with values up to 10⁹ needs about 10⁹ cells.
- **Radix sort** solves that problem. It takes Θ(d(n + 10)) steps for numbers of d digits, so
  values up to 999,999,999 need only 9 passes.
- Our versions of both accept only whole numbers that are not negative.

**If we know nothing about the input,** we would pick merge sort. It is never the slow case, it
works on any values that can be compared, and it keeps equal elements in their original order.
