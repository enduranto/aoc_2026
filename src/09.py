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
        return [list(i) for i in fp.read().split("\n") if i]

def convert(arr, reverse=False, calc_map=False):
    # Convert
    if calc_map:
        MAP = {
            ".": 0,
            "J": 13,
            "|": 2,
            "L": 11,
            "7": 7,
            "-": 3,
            "F": 5,
            "#": 0,
        }
    else:
        MAP = {
            ".": 0b1111,
            "J": 0b1100,
            "|": 0b1010,
            "L": 0b1001,
            "7": 0b0110,
            "-": 0b0101,
            "F": 0b0011,
            "#": 0b0000,
        }
    keys, vals = np.array(list(MAP.items())).transpose()
    vals = vals.astype(int)
    if reverse:
        idxs = np.argsort(vals)
        arr = keys[idxs][np.searchsorted(vals[idxs], arr)]
    else:
        idxs = np.argsort(keys)
        arr = vals[idxs][np.searchsorted(keys[idxs], arr)]

    return arr

def fix_groups(TILE_GROUPS, GROUP_TILES, y, x, connected):
    NEIGHBOURS = np.array([(0, 1, 0, -1), (1, 0, -1, 0)])
    neighbour_idxs = tuple([[y], [x]] + NEIGHBOURS)

    if TILE_GROUPS[y, x] == 0:
        group_idx = y * TILE_GROUPS.shape[1] + x
        TILE_GROUPS[y, x] = group_idx
        GROUP_TILES[group_idx] = set([(y, x)])

    groups = [((i, j), TILE_GROUPS[i, j])
                            for idx, (i, j) in enumerate(zip(*neighbour_idxs))
                            if connected[idx] and TILE_GROUPS[i, j] != 0]
    groups += [((y, x), TILE_GROUPS[y, x])]
    
    group_idx = min(groups, key=lambda x: x[1])[1]
    for _, g in groups:
        if g != group_idx and g in GROUP_TILES:
            for key in list(GROUP_TILES[g]):
                GROUP_TILES[g].remove(key)
                if not GROUP_TILES[g]: GROUP_TILES.pop(g)
                TILE_GROUPS[key] = group_idx
                GROUP_TILES[group_idx].add(key)
        

def solve(arr, complex=False, debug=False):
    arr = np.pad(arr, 1, constant_values="#")
    if debug: print(arr)
    arr = convert(arr) 
    if debug: print(arr)
    if debug: print(arr.shape)

    half_arr = np.zeros_like(arr)

    NEIGHBOURS = np.array([(0, 1, 0, -1), (1, 0, -1, 0)])
    RELEVANT = np.array([0b0100, 0b1000, 0b0001, 0b0010])
    TILE_GROUPS = np.zeros_like(arr)
    GROUP_TILES = {}
    to_explore = np.nonzero((arr != 0b0000))
    while len(to_explore[0]):
        idxs = np.unique(np.array(to_explore).transpose(), axis=0)
        to_explore = [[], []]
        for y, x in idxs:
            if arr[y, x] == 0b0000:
                continue
            neighbour_idxs = tuple([[y], [x]] + NEIGHBOURS)
            section = arr[neighbour_idxs]
            open_sides = ((2**np.arange(4)) & arr[y, x]) > 0
            possible = open_sides & ((section & RELEVANT) > 0)
            connected = possible & (section != 0b1111)

            if arr[y, x] != 0b1111 and TILE_GROUPS[y, x] == 0:
                fix_groups(TILE_GROUPS, GROUP_TILES, y, x, connected)
                to_explore[0].extend(neighbour_idxs[0])
                to_explore[1].extend(neighbour_idxs[1])

            if arr[y, x] != 0b1111:
                continue

            connected_nz = np.nonzero(connected)[0]
            possible_nz = np.nonzero(possible)[0]

            if len(nz := connected_nz) == 2 or len(nz := possible_nz) == 2:
                # Forced connection
                arr[y, x] = (2**nz).sum()
                half_arr[y, x] = 0b0000
                fix_groups(TILE_GROUPS, GROUP_TILES, y, x, connected)

                to_explore[0].extend(neighbour_idxs[0])
                to_explore[1].extend(neighbour_idxs[1])
                continue

            assert len(possible_nz) > 2
            if len(connected_nz) == 1 and complex:
                half_arr[y, x] = (2**connected_nz).sum()
                fix_groups(TILE_GROUPS, GROUP_TILES, y, x, connected)
                to_explore[0].extend(np.append(neighbour_idxs[0], y))
                to_explore[1].extend(np.append(neighbour_idxs[1], x))

                # Check other half
                remaining_nz = []
                for idx, (i, j) in enumerate(zip(*neighbour_idxs)):
                    if idx in possible_nz:
                        if half_arr[(i, j)] and TILE_GROUPS[i, j] == TILE_GROUPS[y, x] and len(GROUP_TILES) > 1:
                            # Then this would be a complete subloop
                            continue
                        remaining_nz.append(idx)

                if len(remaining_nz) == 2:
                    arr[y, x] = (2**np.array(remaining_nz)).sum()
                    half_arr[y, x] = 0b0000
                    fix_groups(TILE_GROUPS, GROUP_TILES, y, x, connected)
                    
                    to_explore[0].extend(neighbour_idxs[0])
                    to_explore[1].extend(neighbour_idxs[1])


    if debug: print(arr)
    arr = convert(arr, True)
    if debug: print(TILE_GROUPS)
    arr = arr[1:-1, 1:-1]
    if debug: print(arr)
    print(f"Value: {calc(arr)}")

def calc(arr):
    arr = convert(arr, False, True)
    ys = np.arange(arr.shape[0]) + 1
    xs = np.arange(arr.shape[1]) * 1000
    base_val = ys[:, None] + xs
    val = base_val * arr
    return val.sum()
    
if __name__ == "__main__":
    for file in glob.glob(os.path.join(DATAPATH, "09_*.txt")):
        arr = load(file)
        solve(arr)
        solve(arr, True)