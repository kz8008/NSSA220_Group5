#!/bin/python
import re


def parse(filename: str):
    packets = []
    with open(filename, "r") as f:
        lines = f.read().splitlines()

    i = 0
    while i < len(lines):
       
        if not (lines[i].startswith("No.") and i + 1 < len(lines)):
            i += 1
            continue

        parts = lines[i + 1].split()
        info = " ".join(parts[6:])

        j = i + 2
        while j < len(lines) and not lines[j].strip():
            j += 1
        hex_bytes = []
        while j < len(lines) and lines[j].strip() and not lines[j].startswith("No."):
            hex_bytes += lines[j][6:53].split()   # byte columns only, skips ASCII text
            j += 1
        i = j

    
        if "Echo (ping) request" in info:
            icmp_type = 8
        elif "Echo (ping) reply" in info:
            icmp_type = 0
        else:
            continue

        seq = re.search(r"seq=(\d+)", info)
        ttl = re.search(r"ttl=(\d+)", info)
        frame_length = int(parts[5])

        packets.append({
            "time": float(parts[1]),             
            "source_ip": parts[2],
            "destination_ip": parts[3],
            "icmp_type": icmp_type,             
            "seq": int(seq.group(1)) if seq else None,
            "ttl": int(ttl.group(1)) if ttl else None,
            "frame_length": frame_length,
            "payload_size": frame_length - 42,   
            "hex": hex_bytes,
        })

    return packets


if __name__ == "__main__":
    pkts = parse("../Captures/Node1.txt")
    print(f"{len(pkts)} echo packets")
    for p in pkts[:3]:
        print({k: v for k, v in p.items() if k != "hex"})
