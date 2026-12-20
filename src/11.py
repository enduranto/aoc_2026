import glob
import os
import numpy as np
import itertools
import re
from collections import deque, defaultdict
from timeit import default_timer as timer
import pdb

DATAPATH = os.path.join(os.path.dirname(__file__), "../data")

def load(path):
    with open(path, "r") as fp:
        return [i for i in fp.read().split("\n") if i]

def calculate(arr, start=2026):
    acc = start
    for line in arr:
        acc = eval(line[6:] + (" else acc" if " if " in line else ""))
    return acc

def invert(expr):
    # Return (fn, x, mult) for input = fn(output, x) * mult
    a, op, b = expr.split(" = ")[1].split(" ")
    if a == "acc":
        inv_op = np.subtract if op == "+" else np.add
        # output = 'input' op b
        return (inv_op, int(b), 1)
    else:
        # output = a op 'input'
        if op == "+":
            return (np.add, int(a), 1)
        return (np.add, -int(a), -1)

def trace(arr, end=2026):
    acc = np.array([end])
    print()
    print(acc)
    for line in arr[::-1]:
        print(line)
        if " if " in line:
            output = acc
            op, cond = line.split(" if ")
            fn, operand, mult = invert(op)
            inp = fn(acc, operand) * mult

            # The output does not pass the cond, so it was a valid input
            no_cond = ~eval(cond)

            # The input passes the cond, so it was a valid input
            acc = inp
            with_cond = eval(cond)

            # Output new acc
            acc = np.concatenate([output[no_cond], inp[with_cond]])
        else:
            # Invert line
            fn, operand, mult = invert(line)
            acc = fn(acc, operand) * mult
        print(len(acc))
    return acc

        
if __name__ == "__main__":
    for file in glob.glob(os.path.join(DATAPATH, "11_*.txt")):
        print(calculate(load(file)))
        trace(load(file))
        input()
