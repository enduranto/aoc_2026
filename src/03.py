import glob
import os
import numpy as np

DATAPATH = os.path.join(os.path.dirname(__file__), "../data")

def load(path):
    with open(path, "r") as fp:
        arr = np.array(fp.read().split("\n")[:-1]).reshape(-1, 1)
        arr.dtype = "U1"
        arr = (arr == "#").astype(int)
    return arr

def count(arr, straight=True, round_dp=4):
    ys, xs = np.nonzero(arr)
    y_dist = ys[None] - ys[:, None]
    x_dist = xs[None] - xs[:, None]
    side_r = (y_dist**2 + x_dist**2)
    corner_r = side_r / 2
    y0_angle = np.arctan2(y_dist, x_dist)
    x0_angle = np.round(y0_angle + np.pi/2, round_dp)
    yx_angle = np.round(y0_angle + np.pi/4, round_dp)
    y0_angle = np.round(y0_angle, round_dp)
    # (2, N, N, 3)
    vertices = np.stack([[side_r, y0_angle], [side_r, x0_angle], [corner_r, yx_angle]], axis=-1)
    # (N, 3N, 2)
    vertices = vertices.transpose((1, 2, 3, 0)).reshape(len(ys), -1, 2)
    # (N, 3N, 3)
    idxs = np.repeat(np.arange(len(ys))[:, None, None], len(ys) * 3, axis=1)
    vertices = np.concatenate([vertices, idxs], axis=-1)
    vertices = vertices.reshape(-1, 3)
    if straight:
        filtered_vertices = vertices[vertices[:, 1] == np.round(np.pi/2, round_dp)]
    else:
        filtered_vertices = vertices[(vertices[:, 1] <= np.round(np.pi/2, round_dp)) & (vertices[:, 1] > 0)]
    
    squares = (np.unique(filtered_vertices, axis=0, return_counts=True)[1] == 3).sum()
    return squares

if __name__ == "__main__":
    for file in glob.glob(os.path.join(DATAPATH, "03_*.txt")):
        print(file)
        arr = load(file)
        print(count(arr))
        print(count(arr, False))