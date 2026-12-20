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
        return [i.split(" ")[-1] for i in fp.read().split("\n") if i]

def getN(target, offset):
    A = 1
    B = 1
    C = 2*(offset-target)

    return int(np.ceil((-1+np.sqrt(1-4*C))/2))

def find(arr, offset=0):
    seed = arr[0]
    start = int(arr[1]) - 1 + offset
    length = int(arr[2])
    startN = getN(start, len(seed))
    endN = getN(start+length, len(seed))
    print(startN, endN)
    target_length = endN*2

    password = seed
    n = 0
    # Get the needed digits
    while len(password) <= target_length:
        n+=1
        password = password + password[n-1:n+n-1][::-1]

    ret = ""
    # First half (startN)
    s0 = startN*(startN-1)//2 + len(seed)
    ret += password[startN-1:startN+startN-1][::-1][start-s0:start-s0+length]
    # Second half (endN)
    e0 = endN*(endN-1)//2 + len(seed)
    ret += password[endN-1:endN+endN-1][::-1][start+len(ret)-e0:start-e0+length]
    return ret
    
if __name__ == "__main__":
    for file in glob.glob(os.path.join(DATAPATH, "08_*.txt")):
        instr = load(file)
        print(find(instr))
        print(find(instr, 100000000000000))