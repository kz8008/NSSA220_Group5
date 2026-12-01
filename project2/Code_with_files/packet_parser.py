#!/bin/python
from pathlib import Path
import random


def parse(filename: str):
    print(f"called parse function in packet_parser.py, {filename=}")
    with open(filename, "r") as f:
        data = f.read().strip()
    # simple example: convert letter to value in alphabet
    return [ord(c) - ord("A") + 1 for c in data]


if __name__ == "__main__":
    print("running test code")
    test_data = "ABCDEF"
    print(f"{test_data=}")
    # store data in temp file for parse() to read
    tf = Path(f"tempdata_{random.randint(1, 9999):04d}.txt")
    with open(tf, "w") as f:
        print(test_data, file=f)
    print(f"{tf=} {test_data=}: {parse(tf.name)=}")
    # Verify the method still works
    test_value = parse(tf)
    # we delete the temp file before assert so it's cleaned up if assert fails
    Path.unlink(tf)
    assert test_value == [1, 2, 3, 4, 5, 6]
