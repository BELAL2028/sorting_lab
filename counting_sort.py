# dealing with type annotations
from __future__ import annotations

algorithm_name="Countind Sort"

# Main called function 
def sort(data: list[int], trace: bool = False) -> dict:
    values = list(data)
    steps: list[str] = []

    if any(value < 0 for value in values):
      raise ValueError("Counting Sort needs non-negative integers")

    output = _counting_sort_(values, steps, trace)if values else[]

    return{
    "algorithm": algorithm_name,
    "sorted_array": output,
    "comparisons": None,
    "trace": steps, 
     }

# specified function sort
def _counting_sort_(values: list[int], steps: list[str], trace: bool) -> list[int]:
    n = len(values)
    k = max(values)

    # step 1: creating c which is counting array
    c = [0] * (k+1)
    for x in values:
       c[x]+=1
    if trace:
       steps.append(f"c = {c}")

    # step 2: creating s which is running sum array
    s = list(c)
    for v in range (1, k+1):
       s[v] += s[v-1]
    if trace:
       steps.append(f"s = {s}")

    # step 3: creating b which is the final output sorted array
    b = [0] * n
    for x in reversed(values):
       b[s[x]-1] = x
       s[x] -=1
    if trace:
       steps.append(f"b = {b}")

    return b 

# an example to test the code
r = sort([4, 1, 3, 4, 0, 2, 1, 4], trace = True)
for line in r["trace"]:
   print(line)
print("result:",r["sorted_array"])