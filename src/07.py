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

def build_graph(arr, graph=None):
    graph = graph or {}
    current = arr
    while True:
        remaining = []
        for line in current:
            if "at" in line:
                key, *_, pos = line.split(" ")
                pos = np.array([int(i) for i in pos.split(",")])
                graph[key] = pos
            elif "from" in line:
                key, _, pos, _, ref = line.split(" ")
                if ref not in graph and key not in graph:
                    remaining.append(line)
                else:
                    pos = np.array([int(i) for i in pos.split(",")])
                    if ref in graph:
                        graph[key] = graph[ref] + pos
                    else:
                        graph[ref] = graph[key] - pos
            else:
                key, *_, ref1, _, ref2 = line.split(" ")
                in_g = [i for i in (key, ref1, ref2) if i in graph]
                if len(in_g) < 2:
                    remaining.append(line)
                else:
                    if len(in_g) == 2:
                        pos1 = graph[in_g[0]]
                        pos2 = graph[in_g[1]]
                        if key in graph:
                            to_set = ref1 if ref2 in in_g else ref2
                            graph[to_set] = pos1 + (pos1 - pos2)
                        else:
                            graph[key] = (pos1 + pos2)//2
        if len(remaining) == len(current):
            return graph, remaining

        current = remaining

def copy_coords(coords):
    return [{"pos": np.array(d["pos"]), "shifts": defaultdict(int, dict(d["shifts"]))} for d in coords]

def setup_coords(pos):
    return [{"pos": np.array(pos), "shifts": defaultdict(int)}]

def check(graph, tmp_graph, node):
    if node not in tmp_graph:
        return
    coords = tmp_graph[node]
    # Check individual
    for d in coords:
        if np.all([val == 0 for key, val in d["shifts"].items()]):
            graph[node] = d["pos"]
            print()
            print(node)
            print(d)
            print("YEP")
            # import pdb; pdb.set_trace()
            return True

    if len(coords) == 1:
        return False

    for (d1, d2) in itertools.combinations(coords, 2):
        if (
            np.all(d1["pos"] == d2["pos"]) and (
            np.all([d1["shifts"].get(key, 0) == -d2["shifts"].get(key, 0) for key in d1["shifts"].keys() | d2["shifts"].keys()]))):

            graph[node] = d1["pos"]
            print()
            print(node)
            print(d1, d2)
            print("YEP2")
            # import pdb; pdb.set_trace()
            return True


def ff(graph, *x):
    print([i in graph for i in x])


def find(arr, target="SHOVEL"):
    graph = {}
    # arr = simplify(arr, target)
    graph, arr = build_graph(arr)
    with open("arr.txt", "w") as fp:
        fp.write("\n".join(arr))
    while target not in graph:
        tmp_graph = {}
        graph, current = build_graph(arr, graph)
        print("RESET TMP GRAPH")
        in_progress = True
        while in_progress:
            remaining = []
            # print(len(graph))
            # print("KC" in graph)
            # input("RESTART")
            # print(current)
            for line in current:
                # print(graph)
                # print(tmp_graph.get("RD", 0))
                # print(line)
                # print("\n".join([str((k, v)) for k, v in tmp_graph.items()]))
                # print("@@@@@")
                if "from" in line:
                    key, _, pos, _, ref = line.split(" ")
                    if ref not in tmp_graph and key not in tmp_graph:
                        remaining.append(line)
                    else:
                        pos = np.array([int(i) for i in pos.split(",")])
                        # Key
                        if ref in tmp_graph:
                            ref_coords = copy_coords(tmp_graph[ref])
                            for d in ref_coords:
                                d["pos"] += pos
                            if key in tmp_graph:
                                tmp_graph[key] = copy_coords(tmp_graph[key]) + ref_coords
                            else:
                                tmp_graph[key] = ref_coords

                        # Ref
                        if key in tmp_graph:
                            key_coords = copy_coords(tmp_graph[key])
                            for d in key_coords:
                                d["pos"] -= pos
                            if ref in tmp_graph:
                                tmp_graph[ref] = copy_coords(tmp_graph[ref]) + key_coords
                            else:
                                tmp_graph[ref] = key_coords

                elif "between" in line:
                    key, *_, ref1, _, ref2 = line.split(" ")
                    in_g = [i for i in (key, ref1, ref2) if i in graph or i in tmp_graph]
                    name = (key, *sorted([ref1, ref2]))
                    if len(in_g) == 0:
                        remaining.append(line)
                    elif len(in_g) == 1:
                        if key in graph or key in tmp_graph:
                            key_coords = setup_coords(graph[key]) if key in graph else copy_coords(tmp_graph[key])
                            tmp_graph[name[1]] = copy_coords(key_coords)
                            for d in tmp_graph[name[1]]:
                                d["shifts"][name] -= 1
                            tmp_graph[name[2]] = copy_coords(key_coords)
                            for d in tmp_graph[name[2]]:
                                d["shifts"][name] += 1
                            if check(graph, tmp_graph, name[1]):
                                in_progress = False
                                break
                            if check(graph, tmp_graph, name[2]):
                                in_progress = False
                                break
                        else:
                            k0, r0, d0 = (name[1], name[2], 1) if name[1] in graph or name[1] in tmp_graph else (name[2], name[1], -1)
                            k0_coords = setup_coords(graph[k0]) if k0 in graph else copy_coords(tmp_graph[k0])
                            tmp_graph[key] = copy_coords(k0_coords)
                            for d in tmp_graph[key]:
                                d["shifts"][name] += d0
                            tmp_graph[r0] = copy_coords(k0_coords)
                            for d in tmp_graph[r0]:
                                d["shifts"][name] += d0 * 2

                            if check(graph, tmp_graph, key):
                                in_progress = False
                                break
                            if check(graph, tmp_graph, r0):
                                in_progress = False
                                break
                                                        

                    elif len(in_g) == 2:
                        if key in graph or key in tmp_graph:
                            k0, r0, d0 = (name[1], name[2], 1) if name[1] in graph or name[1] in tmp_graph else (name[2], name[1], -1)
                            key_coords = setup_coords(graph[key]) if key in graph else copy_coords(tmp_graph[key])
                            k0_coords = setup_coords(graph[k0]) if k0 in graph else copy_coords(tmp_graph[k0])

                            # New
                            r0_key = copy_coords(key_coords)
                            r0_k0 = copy_coords(k0_coords)
                            for d in r0_key:
                                d["shifts"][name] += d0
                            for d in r0_k0:
                                d["shifts"][name] += d0 * 2
                            tmp_graph[r0] = r0_key + r0_k0

                            # Old
                            for d in key_coords:
                                d["shifts"][name] -= d0
                            for d in k0_coords:
                                d["shifts"][name] += d0
                            if key in tmp_graph:
                                tmp_graph[key] = copy_coords(tmp_graph[key]) + k0_coords
                            if k0 in tmp_graph:
                                tmp_graph[k0] = copy_coords(tmp_graph[k0]) + key_coords

                            for node in (key, ref1, ref2):
                                if check(graph, tmp_graph, node):
                                    in_progress = False
                                    break
                        else:
                            r1_coords = setup_coords(graph[name[1]]) if name[1] in graph else copy_coords(tmp_graph[name[1]])
                            r2_coords = setup_coords(graph[name[2]]) if name[2] in graph else copy_coords(tmp_graph[name[2]])

                            # New
                            key_r1 = copy_coords(r1_coords)
                            key_r2 = copy_coords(r2_coords)
                            for d in key_r1:
                                d["shifts"][name] += 1
                            for d in key_r2:
                                d["shifts"][name] -= 1
                            tmp_graph[key] = key_r1 + key_r2

                            # Old
                            for d in r1_coords:
                                d["shifts"][name] += 2
                            for d in r2_coords:
                                d["shifts"][name] -= 2
                            if name[1] in tmp_graph:
                                tmp_graph[name[1]] = copy_coords(tmp_graph[name[1]]) + r2_coords
                            if name[2] in tmp_graph:
                                tmp_graph[name[2]] = copy_coords(tmp_graph[name[2]]) + r1_coords

                            for node in (key, ref1, ref2):
                                if check(graph, tmp_graph, node):
                                    in_progress = False
                                    break
                    else:
                        key_coords = setup_coords(graph[key]) if key in graph else copy_coords(tmp_graph[key])
                        r1_coords = setup_coords(graph[name[1]]) if name[1] in graph else copy_coords(tmp_graph[name[1]])
                        r2_coords = setup_coords(graph[name[2]]) if name[2] in graph else copy_coords(tmp_graph[name[2]])

                        for a, b, c in (
                            (key, (r1_coords, 1), (r2_coords, -1)),
                            (name[1], (key_coords, -1), (r2_coords, -2)),
                            (name[2], (key_coords, 1), (r1_coords, 2)),
                        ):
                            bc = copy_coords(b[0])
                            cc = copy_coords(c[0])
                            for d in bc:
                                d["shifts"][name] += b[1]
                            for d in cc:
                                d["shifts"][name] += c[1]
                            if a in tmp_graph:
                                tmp_graph[a] = copy_coords(tmp_graph[a]) + bc + cc

                        for node in (key, ref1, ref2):
                            if check(graph, tmp_graph, node):
                                in_progress = False
                                break

                else:
                    assert False

                if not in_progress:
                    break

            if len(remaining) == len(current):
                print("FAILED")
                return
                
    print(f"DONE {target} {graph[target]}")
    return graph
                    
    
if __name__ == "__main__":
    for file in glob.glob(os.path.join(DATAPATH, "07_2.txt")):
        instr = load(file)
        # find(instr)
        graph = find(instr, "X")