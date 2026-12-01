#!/bin/python

from filter_packets import *
from packet_parser import *
from compute_metrics import *

# imports here only for random data, remove in your code
import random
import string


def main():
    all_data = [random.choices(string.ascii_uppercase, k=15) for _ in range(4)]

    for i, data in enumerate(all_data):
        print(f"Processing {data}")
        filtered_filename = filter(data, f"data_{random.randint(1, 9999):04d}")
        print(f"{filtered_filename=}")
        data_parsed = parse(filtered_filename)
        # print(f"{data_parsed=}")
        data_computed = compute(data_parsed)
        # print(f"{data_computed=}")
        # print(f"Results of processing {data}:")
        print(f"{data_computed}")
        print()


if __name__ == "__main__":
    main()
