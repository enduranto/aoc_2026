import glob
import os
import numpy as np
from timeit import default_timer as timer

DATAPATH = os.path.join(os.path.dirname(__file__), "../data")

def load(path):
    with open(path, "r") as fp:
        return [list(i) for i in fp.read().split("\n") if i]

def count(arr):
    colours = sorted('roygbv?')
    # ?roygbv -> 0123456
    arr = np.argsort(list('?roygbv'))[np.searchsorted(colours, arr)]

    # Expand ? into all options
    c0 = np.count_nonzero(arr == 0)
    arr = np.full(tuple([len(colours)-1] * c0 + [len(arr)]), arr)
    rng = np.arange(len(colours))[1:]
    rng = np.array(np.meshgrid(*([rng] * c0)))
    rng = rng.reshape(c0, *([len(colours)-1] * c0))
    rng = rng.transpose(np.roll(np.arange(len(rng.shape)), -1))
    arr[arr == 0] = rng.reshape(-1)

    # Find best option
    arr -= 1
    ln = arr.shape[-1]
    # Multiply by 6**N for unique
    power_val = ((len(colours)-1) ** np.arange(ln))
    val = (arr * power_val)
    unit_idxs = np.stack((np.zeros(ln).astype(int), np.arange(ln)+1), axis=-1).reshape(-1)[:-1]
    # Get value of each section
    unit_val = np.add.reduceat(val, unit_idxs, axis=-1)[..., ::2]

    # Calculate expected total value
        # Main part
    relevant_powers = np.mod(np.full((ln, ln), np.arange(ln)), (np.arange(ln) + 1)[:, None]) == 0
    expected_val = (power_val * relevant_powers).sum(-1) * unit_val
        # Remove bonus remainder
    remainder = np.mod(ln, np.arange(ln) + 1)
    remainder_powers = (len(colours) - 1) ** (ln - np.argmax(relevant_powers[:, ::-1], axis=-1) - 1)
    remainder_idxs = np.stack((remainder, np.arange(ln)+1), axis=-1).reshape(-1)[:-1]
    remainder_val = np.add.reduceat(val, remainder_idxs, axis=-1)[..., ::2]
    final_remainder = remainder_powers * remainder_val * (remainder > 0)
    final_expected_val = expected_val - final_remainder

    ret = np.min(np.argmax((final_expected_val == unit_val[..., -1:]), axis=-1) + 1)
    return ret

def better_count(arr):
    colours = sorted('roygbv?')
    # ?roygbv -> 0123456
    arr = np.argsort(list('?roygbv'))[np.searchsorted(colours, arr)]

    for r in range(1, arr.size+1):
        section = arr[:r]
        valid = True
        for idx, i in enumerate(section):
            to_match = np.unique(arr[idx::r])
            if to_match[to_match > 0].size > 1:
                valid = False
                break
        if valid:
            return r

def big_count(arr):
    colours = sorted('roygbv?')
    # ?roygbv -> 0123456
    arr = np.argsort(list('?roygbv'))[np.searchsorted(colours, arr)]

    ln = arr.size
    # Radius * elements + offset
    idxs = (1 + np.arange(ln)[:, None, None]) * np.arange(ln)[None, None, :]
    idxs = idxs + np.arange(ln)[None, :, None]
    out_of_bounds = idxs >= ln
    idxs[out_of_bounds] = 0 # Anything for now in-bounds

    # NxNxN (ijk) = (Radius, Offset, Element)
    val = arr[idxs]
    val[out_of_bounds] = 0 # Set to ?

    # Remove ?
    zero_idxs = np.nonzero(val==0)
    val[zero_idxs] = np.max(val, axis=-1)[zero_idxs[:-1]]

    any_diff = np.any(np.diff(val, axis=-1), axis=-1)
    per_r = np.any(np.tril(any_diff), axis=-1)
    ret = np.argmin(per_r) + 1
    return ret

def sam_count(tape):
    tapeArray = np.array(tape).reshape(-1, 1)
    tapeArray.dtype="U1"
    # tapeArray.dtype=np.int32
    for i in range(len(tape)):
        testArray = tapeArray.copy()
        testArray.resize(-(len(tape)//-(i+1)),i+1)
        # zero_idxs = np.nonzero((testArray==0) | (testArray == 63))
        # testArray[zero_idxs] = np.max(testArray, axis=0)[zero_idxs[1]]
        # if np.all(np.all(np.diff(testArray, axis=0) == 0, axis=0)):
        #     return i+1
        if np.all(np.apply_along_axis(lambda x: len(
                set(x[(x!='?')*(x!='')])) <= 1,0,testArray)):
            return i+1



def timeit(fn, n=5):
    t = 0
    fn()
    for _ in range(n):
        t1 = timer()
        fn()
        t += timer() - t1
    print(1000*t/n)


    
if __name__ == "__main__":
    for file in glob.glob(os.path.join(DATAPATH, "04_*.txt")):
        arr = load(file)
        # Part 1
        timeit(lambda: [better_count(line) for line in arr])
        timeit(lambda: [sam_count(line) for line in arr])
        c = [sam_count(line) for line in arr]
        print(sum(c))

        # Part 2
        line = [j for i in arr for j in i]
        timeit(lambda: better_count(line))
        timeit(lambda: sam_count(line))
        c = sam_count(line)
        print(c)