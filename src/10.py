import glob
import os
import numpy as np
import itertools
import re
from collections import deque, defaultdict
from timeit import default_timer as timer
import pdb

DATAPATH = os.path.join(os.path.dirname(__file__), "../data")

MAP = {s: idx for idx, s in enumerate(sorted("#.S@"))}

def load(path):
    with open(path, "r") as fp:
        return [np.array([list(j) for j in i.split("\n") if j]) for i in fp.read().split("\n\n") if i]

def solve(arr, together=False):
    tiles = np.array(sorted('#.S@'))
    arr = np.searchsorted(tiles, arr).astype(np.uint8)

    if together:
        return int(trace(arr))
    # Get dist from robot
    ROBOTS = np.nonzero(arr == MAP["@"])
    DIST = get_dist(arr, ROBOTS)
    return np.sum([DIST[arr == "S"]])

def get_dist(arr, starts):
    """Get the distance from the starts for each tile"""
    NEIGHBOURS = np.array([(0, 1, 0, -1), (1, 0, -1, 0)]).astype(np.uint8)
    INF = arr.size
    DIST = np.zeros(arr.shape, dtype=np.int16) + INF # Unreachable
    DIST[starts] = 0
    C = 0
    to_explore = np.array(starts).reshape(2, -1).astype(np.uint8) # (2, N)
    while to_explore.shape[1]:
        # Explore new places
        to_explore = to_explore.reshape(2, -1, 1) + NEIGHBOURS.reshape(2, 1, 4) # (2, N, 4)
        to_explore = to_explore.reshape(2, -1)

        # Remove in walls
        in_play = (arr[tuple(to_explore)] != MAP["#"])
        to_explore = to_explore[:, in_play]

        # Remove already explored
        new = (DIST[tuple(to_explore)] == INF)
        to_explore = to_explore[:, new]

        # Save position
        C += 1
        DIST[tuple(to_explore)] = C

    return DIST

def trace(arr):
    ROBOT_POS = np.array(np.nonzero(arr == MAP["@"])).reshape(2, -1) # (2, R)
    R = ROBOT_POS.shape[-1]
    GOAL_POS = np.array(np.nonzero(arr == MAP["S"])) # (2, G)
    DIST = get_dist(arr, tuple(GOAL_POS))
    GOAL_SAMPLE = tuple(GOAL_POS.reshape(-1).tolist())
    NEIGHBOURS = np.array([(0, 1, 0, -1), (1, 0, -1, 0)]).astype(np.uint8)

    to_explore = ROBOT_POS.reshape(2, R, -1).astype(np.uint8) # (2, R, N)
    explore_c = np.array([0], dtype=np.uint16)
    backlog = np.empty((2, R, 0), dtype=np.uint8)
    backlog_c = np.empty(0, dtype=np.uint16)
    VISITED = {tuple(to_explore.reshape(-1).tolist()): 0}
    # BFS, Over all 4 next directions, until all standing on GOALS
    while to_explore.shape[-1]:
        explore_c += 1
        # print(robot_explore.transpose(2, 1, 0))
        # print("-----")
        # print(goal_explore.transpose(2, 1, 0))
        # import pdb; pdb.set_trace()
        # print(len(VISITED), to_explore.shape[-1])
        
        # Explore new places
        new_explore = to_explore.reshape(2, R, -1, 1) + NEIGHBOURS.reshape(2, 1, 1, 4) # (2, N, N, 4)
        new_explore = new_explore.reshape(2, R, -1)
        explore_c = np.repeat(explore_c, 4)
    
        # Keep any in walls in their original place
        in_walls = (arr[tuple(new_explore.reshape(2, -1))] == MAP["#"]).reshape(R, -1)
        orig_n, orig_idx = np.nonzero(in_walls)
        orig_idx = orig_idx // 4
        new_explore[:, in_walls] = to_explore[:, orig_n, orig_idx]
        to_explore = new_explore
        
        
        # Remove any move where all robots are worse than the best
        # new_dist = DIST[tuple(new_explore.reshape(2, -1))].reshape(R, -1)
        # making_progress = new_dist <= ROBOT_BEST
        # valid = np.any(making_progress, axis=0)
        # to_explore = new_explore[:, :, valid]
        #     # Update Best
        # new_dist = np.concatenate([new_dist[:, valid], ROBOT_BEST], axis=-1)
        # ROBOT_BEST = new_dist[:, np.argmin(np.max(new_dist, axis=0))][:, None]
        
    
        # Remove any already visited
        new = np.zeros(to_explore.shape[-1], dtype=bool)
        for idx in range(to_explore.shape[-1]):
            sample = tuple(to_explore[..., idx].reshape(-1).tolist())
            if (curr_dist := VISITED.get(sample, None)) is None or explore_c[idx] < curr_dist:
                new[idx] = True
                VISITED[sample] = explore_c[idx]
        to_explore = to_explore[..., new]
        explore_c = explore_c[..., new]
    
        # Only keep top K
        KEEP = 1000
        if backlog.shape[-1]:
            to_explore = np.concatenate([to_explore, backlog], axis=-1)
            explore_c = np.concatenate([explore_c, backlog_c])
            backlog = np.empty((2, R, 0), dtype=np.uint8)
            backlog_c = np.empty(0, dtype=np.uint16)

        min_dist = None
        # Have found a solution, so drop anything impossible
        if (GOAL_DIST := VISITED.get(GOAL_SAMPLE, None)) is not None:
            min_dist = np.max(DIST[tuple(to_explore)], axis=0) + explore_c
            valid = min_dist < GOAL_DIST
            print(f"Current Best: {GOAL_DIST}\nRemoved: {np.count_nonzero(~valid)}\nRemaining: {np.count_nonzero(valid)}")
            # import pdb; pdb.set_trace()
            min_dist = min_dist[valid]
            to_explore = to_explore[:, :, valid]
            explore_c = explore_c[valid]
            # import pdb; pdb.set_trace()

        if to_explore.shape[-1] > KEEP:
            if min_dist is None:
                min_dist = np.max(DIST[tuple(to_explore)], axis=0) + explore_c
            idxs = np.argpartition(min_dist, min(KEEP, to_explore.shape[-1]-1))
            backlog = to_explore[:, :, idxs[KEEP:]]
            backlog_c = explore_c[idxs[KEEP:]]
            to_explore = to_explore[:, :, idxs[:KEEP]]
            explore_c = explore_c[idxs[:KEEP]]

    assert GOAL_DIST is not None
    print(GOAL_DIST)
    return GOAL_DIST
        
if __name__ == "__main__":
    for file in glob.glob(os.path.join(DATAPATH, "10_*.txt")):
        print(file)
        count = []
        times = []
        for arr in load(file):
            t1 = timer()
            count.append(solve(arr, True))
            times.append(timer() - t1)
        print(count)
        print(times)
        print(sum(times))
        print(np.multiply.reduce(count))