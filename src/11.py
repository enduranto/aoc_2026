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

def invert(expr, acc):
    # Return (fn, x, mult) for input = fn(output, x) * mult
    a, op, b = expr.split(" = ")[1].split(" ")
    if a == "acc":
        inv_op = np.subtract if op == "+" else np.add
        # output = 'input' op b
        acc = inv_op(acc, int(b))
    else:
        # output = a op 'input'
        if op == "+":
            acc = np.add(acc, int(a))
        else:
            acc = np.flip(np.subtract(int(a), acc))
    return acc

def trace(arr, end=2026):
    acc = np.array([[end, end]])
    print()
    print(acc)
    for line in arr[::-1]:
        print(line)
        if " if " in line:
            output = acc
            op, cond = line.split(" if ")
            cond_op, cond_val = cond.split(" ")[1:]
            cond_val = int(cond_val)
            inp = invert(op, acc)

            # So the value that splits on the cond is the value itself
            # Everything either side will do the same thing

            # The output does not pass the cond, so it was a valid input
            idx = np.searchsorted(output[:, 1], cond_val)
            # import pdb; pdb.set_trace()
            if idx < output.shape[0] and output[idx, 0] <= cond_val <= output[idx, 1]:
                if cond_op == "<":
                    output[idx, 0] = cond_val
                    output_acc = output[idx:]
                else:
                    output[idx, 1] = cond_val
                    output_acc = output[:idx+1]
            elif cond_op == "<":
                output_acc = output[idx:]
            else:
                output_acc = output[:idx]

            # The input passes the cond, so it was a valid input
            idx = np.searchsorted(inp[:, 1], cond_val)
            if cond_op == "<":
                if idx < output.shape[0] and inp[idx, 0] < cond_val <= inp[idx, 1]:
                    inp[idx, 1] = cond_val - 1
                    inp_acc = inp[:idx+1]
                else:
                    inp_acc = inp[:idx]
            elif idx < output.shape[0] and inp[idx, 0] <= cond_val < inp[idx, 1]:
                inp[idx, 0] = cond_val + 1
                inp_acc = inp[idx:]
            else:
                inp_acc = inp[idx:]
            if line == "acc = acc + -1408 if acc < 20740":
                import pdb; pdb.set_trace()

            # Combine new acc
            # Sorts by start
            acc = np.unique(np.concatenate([output_acc, inp_acc], axis=0), axis=0)
            # print(acc)

            # Check for overlaps
            overlap = np.diff(acc.reshape(-1), prepend=acc[0, 0]-2, append=acc[-1, -1]+2)[::2] > 1
            overlap = np.stack([overlap, overlap], axis=-1).reshape(-1)[1:-1]
            acc = acc.reshape(-1)[overlap].reshape(-1, 2)
            # import pdb; pdb.set_trace()
        else:
            # Invert line
            acc = invert(line, acc)
        print(acc)
        print(len(acc))
    total = -np.subtract.reduce(acc, axis=-1).sum() + acc.shape[0]
    print("Total:", total)
    return acc

        
if __name__ == "__main__":
    for file in glob.glob(os.path.join(DATAPATH, "11_*.txt")):
        print(calculate(load(file)))
        trace(load(file))
        input()
