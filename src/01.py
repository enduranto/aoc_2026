import functools
import os
import numpy as np

DATAPATH = os.path.join(os.path.dirname(__file__), "../data")

def load(path):
    with open(path, "r") as fp:
        return np.array([int(i) for i in fp.read().split("\n") if i])

def factors(arr, most=True):
    u, u_c = np.unique(arr, return_counts=True)
    return u[(u_c * (1 - 2 * most)).argsort()]

def mult(arr, k=3):
    # return np.multiply.reduce(arr[:3])
    return functools.reduce(lambda x, y: x*y, arr[:3], 1)

if __name__ == "__main__":
    print(mult(factors(load(os.path.join(DATAPATH, "01_1.txt")))))
    print(mult(factors(load(os.path.join(DATAPATH, "01_2.txt")))))
    print(mult(factors(load(os.path.join(DATAPATH, "01_2.txt")), False)))