import glob
import os
import numpy as np
from collections import deque
from timeit import default_timer as timer

DATAPATH = os.path.join(os.path.dirname(__file__), "../data")

def load(path):
    with open(path, "r") as fp:
        return [i for i in fp.read().split("\n") if i]

def find(line, max_instr=3):
    # Process line
    arr = line.split(" ")

    fns = [define(f) for f in arr]

    reachable = set([0])
    queue_val = deque([(0, 0)])
    while queue_val:
        # Pop last val, explore all branches, add to queue
        val, c = queue_val.popleft()
        for f in fns:
            new_val = f(val)
            if new_val not in reachable and len(str(new_val)) <= 4:
                reachable.add(new_val)
                if c+1 < max_instr:
                    queue_val.append((new_val, c+1))

    return reachable

def define(f):
    f = f[1:-1] # Remove []
    if f == "bksp":
        return lambda x: int(str(x)[:-1] or 0)
    elif f == "oct":
        return lambda x: int(oct(x)[2:])
    elif "->" in f:
        a, b = f.split("->")
        return lambda x: int(str(x).replace(a, b))
    elif "/" in f:
        a = int(f[1:])
        return lambda x: x // a
    elif "*" in f:
        a = int(f[1:])
        return lambda x: x * a
    else:
        return lambda x: int(str(x) + f)

    
if __name__ == "__main__":
    for line in load(os.path.join(DATAPATH, "05_1.txt")):
        nums = find(line)
        print(nums)
        print(sum(nums))
        print()

        nums = find(line, float("inf"))
        print(nums)
        print(sum(nums))
        print()