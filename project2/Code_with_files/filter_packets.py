#!/bin/python
from pathlib import Path
import random
import tempfile


def filter(data: list, dataset):
    print(f"called filter function in filter_packets.py, {len(data)=} {dataset=}")
    # simple example: filter vowels and end of alphabet
    filtered = [c for c in data if c not in "AEIOU" + "VWXYZ"]
    filename = f"{dataset}_filtered.txt"
    with open(filename, "w") as f:
        print("".join(filtered), file=f)
    return filename


if __name__ == "__main__":
    print("running test code")
    test_data = "ABCDEFGTUVWXYZ"
    accepted_value = "BCDFGT"
    print(f"{test_data=}")
    fn = filter(test_data, f"test_{random.randint(1,9999):04d}")
    assert fn.endswith("_filtered.txt"), f"Filename {fn} missing _filtered"
    # Verify the method still works
    with open(fn) as f:
        test_value = f.read().strip()
        print(f"{fn=} {test_data=}: {test_value=} ==? {accepted_value=}")
        # we delete it before assert so it's cleaned up if assert fails
        Path.unlink(Path(fn))
        assert test_value == accepted_value, f"{test_value=} != {accepted_value=}"
