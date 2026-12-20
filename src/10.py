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
        return [np.array([list(j) for j in i.split("\n") if j]) for i in fp.read().split("\n\n") if i]

def solve(arr, together=False):
    ROBOTS = np.nonzero(arr == "@")
    if together:
        # Get dist from goal
        GOALS = np.nonzero(arr == "S")
        DIST = get_dist(arr, GOALS)
        return trace(arr, DIST, ROBOTS)
    # Get dist from robot
    DIST = get_dist(arr, ROBOTS)
    return np.sum([DIST[arr == "S"]])

def get_dist(arr, starts):
    """Get the distance from the starts for each tile"""
    NEIGHBOURS = np.array([(0, 1, 0, -1), (1, 0, -1, 0)])
    INF = arr.size
    DIST = np.zeros(arr.shape, dtype=int) + INF # Unreachable
    DIST[starts] = 0
    C = 0
    to_explore = np.array(starts).reshape(2, -1) # (2, N)
    while to_explore.shape[1]:
        # Explore new places
        to_explore = to_explore.reshape(2, -1, 1) + NEIGHBOURS.reshape(2, 1, 4) # (2, N, 4)
        to_explore = to_explore.reshape(2, -1)

        # Remove in walls
        in_play = (arr[tuple(to_explore)] != "#")
        to_explore = to_explore[:, in_play]

        # Remove already explored
        new = (DIST[tuple(to_explore)] == INF)
        to_explore = to_explore[:, new]

        # Save position
        C += 1
        DIST[tuple(to_explore)] = C

    return DIST

def trace(arr, DIST, robot_starts):
    NEIGHBOURS = np.array([(0, 1, 0, -1), (1, 0, -1, 0)])
    GOALS = np.array(np.nonzero(arr == "S")) # (2, G)

    ROBOT_POS = np.array(robot_starts).reshape(2, -1) # (2, R)
    R = ROBOT_POS.shape[-1]
    VISITED = np.empty((2, R, 0)) # (2, R, N)
    C = 0
    to_explore = ROBOT_POS.reshape(2, R, -1) # (2, R, N)
    # BFS, Over all 4 next directions, until all standing on GOALS
    while not check(to_explore, GOALS) and to_explore.shape[1]:
        print(VISITED.shape[-1], to_explore.shape[-1])
        # Extend visited
        VISITED = np.concatenate([VISITED, to_explore], axis=-1)

        # Explore new places
        new_explore = to_explore.reshape(2, R, -1, 1) + NEIGHBOURS.reshape(2, 1, 1, 4) # (2, R, N, 4)
        new_explore = new_explore.reshape(2, R, -1)

        # Keep any in walls in their original place
        in_walls = (arr[tuple(new_explore.reshape(2, -1))] == "#").reshape(R, -1)
        orig_r, orig_idx = np.nonzero(in_walls)
        orig_idx = orig_idx // 4
        new_explore[:, in_walls] = to_explore[:, orig_r, orig_idx]

        # Remove any unproductive movements (going backwards)
        orig_dist = DIST[tuple(to_explore.reshape(2, -1))].reshape(R, -1, 1)
        new_dist = DIST[tuple(new_explore.reshape(2, -1))].reshape(R, -1, 4)
        making_progress = (new_dist - orig_dist) <= 0 # Going forwards
        making_progress = making_progress.reshape(R, -1)
        valid = np.any(making_progress, axis=0)
        to_explore = new_explore[:, :, valid]
        # to_explore = new_explore

        # Remove already explored
        isin = to_explore[..., None] == VISITED[:, :, None] # (2, R, E, V)
        isin = np.all(isin.all((0, 1)) == 0, axis=-1)
        to_explore = to_explore[:, :, isin]

        # Remove duplicates
        to_explore = np.unique(to_explore.reshape(2 * R, -1), axis=-1).reshape(2, R, -1)

        C += 1

    print(C)
    assert to_explore.shape[1], pdb.set_trace()

    return C

def check(to_explore, GOALS):
    isin = to_explore[..., None] == GOALS[:, None, None] # (2, R, E, G)
    isin = isin.all(0).any(-1).all(0)
    valid = to_explore[:, :, isin]

    if valid.shape[-1]:
        return True
        
if __name__ == "__main__":
    for file in glob.glob(os.path.join(DATAPATH, "10_*.txt")):
        print(file)
        count = [solve(arr, True) for arr in load(file)]
        print(count)
        print(np.multiply.reduce(count))
        exit()