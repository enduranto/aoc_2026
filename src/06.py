import glob
import os
import numpy as np
from collections import deque, defaultdict
from timeit import default_timer as timer

DATAPATH = os.path.join(os.path.dirname(__file__), "../data")

def load(path):
    with open(path, "r") as fp:
        return [i for i in fp.read().split("\n") if i]

def middle(arr):
    grid = defaultdict(set)

    # Build grid
    for line in arr:
        a, b = line.split("-")
        assert "," not in a
        a = int(a)
        for c in b.split(","):
            c = int(c)
            grid[a].add(c)
            grid[c].add(a)

    # Count dist
    dist = {}
    pos = {}
    curr_set = set([i for i in grid if len(grid[i]) <= 3])
    corner = [i for i in curr_set if len(grid[i]) == 2][0]
    curr_queue = deque([corner])
    curr_pos = np.array([0, 0])
    curr_direction = -1
    curr_dist = 0
    while len(dist) < len(grid):
        assert curr_pos[0] == curr_pos[1]
        next_set = set()
        next_queue = deque([])
        while curr_queue:
            node = curr_queue.popleft()
            dist[node] = curr_dist
            pos[node] = np.array(curr_pos)
            prev_set = 0
            found_curr_set = False
            for n in grid[node]:
                if n in curr_set:
                    if n not in dist and not found_curr_set:
                        found_curr_set = True
                        curr_queue.append(n)
                elif n not in dist:
                    next_set.add(n)
                    if len(next_queue) == 0:
                        next_queue.append(n)
                else:
                    prev_set += 1
                    
            # Change pos
            if curr_dist == 0 and len(grid[node]) == 2 or prev_set == 2:
                # Corner
                curr_direction = (curr_direction + 1) % 4
            curr_pos += [[1, 0], [0, 1], [-1, 0], [0, -1]][curr_direction]

        curr_pos += 1
        curr_set = next_set
        curr_queue = next_queue
        curr_dist += 1

    return max(dist, key=lambda x: dist[x]), pos


def orientate(pos, requirements, target=None):
    if target not in pos:
        return

    center = int(np.sqrt(len(pos))) // 2

    # Save shift needed after transform
    shift = np.zeros((len(requirements), 4, 2, 2))
    for idx, (r, r_pos) in enumerate(requirements):
        p = np.array(r_pos)

        for i in range(4):
            for j in range(2):
                required_diff = p - transform(pos[r], center, i, j)
                shift[idx][i][j] = required_diff

    all_same = np.all(np.diff(shift.reshape(-1, 8, 2), axis=0) == 0, axis=(0, 2))
    rot, flip = np.nonzero(all_same.reshape(4, 2))
    shift = shift[0, rot, flip]
    print(shift + transform(pos[2026], center, rot[0],  flip[0]))

def transform(p, c, rot, flip):
    for _ in range(rot):
        y = p[0] - c
        x = p[1] - c
        p = [c + x, c - y]

    if flip:
        y = p[0] - c
        x = p[1] - c
        p = [c + x, c + y]
    return p

    
            
    
if __name__ == "__main__":
    for file in glob.glob(os.path.join(DATAPATH, "06_*.txt")):
        mid, pos = middle(load(file))
        print(mid)
        orientate(pos, [
            (1, (47, 30)),
            (2, (29, 59)),
            (3, (56, 35)),
        ], 2026)