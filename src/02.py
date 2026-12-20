import functools
import os
import numpy as np

DATAPATH = os.path.join(os.path.dirname(__file__), "../data")

def load(path):
    with open(path, "r") as fp:
        return [list(i) for i in fp.read().split("\n") if i]

def dist(arr):
    colours = np.array(sorted('roygbv'))
    colour_idxs = np.argsort(list('roygbv'))
    # roygbiv -> 0123456
    arr = colour_idxs[np.searchsorted(colours, arr)]

    dist = np.mod(np.diff(np.append(0, arr)), len(colours))
    dist[dist == 0] += len(colours)
    return dist.sum()

def rearrange(arr):
    u, u_c = np.unique(arr, return_counts=True)
    c_order = np.array(list('rvbgyo'))
    u_idxs = np.searchsorted(u, c_order[np.isin(c_order, u)])
    
    return np.repeat(u[u_idxs], u_c[u_idxs])

if __name__ == "__main__":
    for arr in load(os.path.join(DATAPATH, "02_1.txt")):
        print(dist(arr))

    for arr in load(os.path.join(DATAPATH, "02_2.txt")):
        arr = rearrange(arr)
        print(dist(arr))