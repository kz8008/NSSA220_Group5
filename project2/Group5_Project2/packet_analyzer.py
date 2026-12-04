#!/bin/python

import os
import sys

from filter_packets import *
from packet_parser import *
from compute_metrics import *


def main(capture_dir="Captures"):
    all_rows = []

    for node in range(1, 5):
        raw_file = os.path.join(capture_dir, f"Node{node}.txt")
        if not os.path.exists(raw_file):
            print(f"Skipping node {node}: {raw_file} not found")
            continue

        # filter
        with open(raw_file, "r") as f:
            raw_lines = f.readlines()
        filtered_filename = filter(raw_lines, f"Node{node}")

        # parse
        packets = parse(filtered_filename)

        # compute
        rows = compute(packets, node)
        all_rows += rows
        print(f"Node {node}: {len(packets)} echo packets processed")

    write_csv(all_rows)
    print(f"Wrote {len(all_rows)} metrics to project_2_results.csv")


if __name__ == "__main__":
    main(sys.argv[1] if len(sys.argv) > 1 else "Captures")