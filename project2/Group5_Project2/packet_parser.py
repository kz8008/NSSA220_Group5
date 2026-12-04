#!/bin/python
"""""
TEXT vs HEX 
  - Parsed from HEX:  source IP, destination IP, ICMP type, sequence number,
                      TTL, frame length, ICMP payload (data) size
  - Parsed from TEXT: time 
"""


def hex_to_ip(byte_list):
    
    return ".".join(str(int(b, 16)) for b in byte_list)


def parse_hex(hex_bytes):
   
    if len(hex_bytes) < 42:
        return None

    # must be IPv4 carrying ICMP
    if hex_bytes[12] + hex_bytes[13] != "0800":
        return None
    if int(hex_bytes[23], 16) != 1:
        return None

    ip_header_len = (int(hex_bytes[14], 16) & 0x0F) * 4
    icmp_start = 14 + ip_header_len

    icmp_type = int(hex_bytes[icmp_start], 16)
    if icmp_type not in (8, 0):          # only Echo Request (8) / Echo Reply (0)
        return None

    ip_total_len = int(hex_bytes[16] + hex_bytes[17], 16)

    return {
        "source_ip": hex_to_ip(hex_bytes[26:30]),
        "destination_ip": hex_to_ip(hex_bytes[30:34]),
        "icmp_type": icmp_type,
        "seq": int(hex_bytes[icmp_start + 6] + hex_bytes[icmp_start + 7], 16),
        "ttl": int(hex_bytes[22], 16),
        "frame_length": len(hex_bytes),
        "payload_size": ip_total_len - ip_header_len - 8,   # minus IP and ICMP headers
    }


def parse(filename: str):
   
    packets = []
    with open(filename, "r") as f:
        lines = f.read().splitlines()

    i = 0
    while i < len(lines):
        # find the start of a packet block
        if not (lines[i].startswith("No.") and i + 1 < len(lines)):
            i += 1
            continue

        # time comes from the summary line 2nd column
        time = float(lines[i + 1].split()[1])

        # collect hex bytes, skip blank lines, read until the next blank/header
        j = i + 2
        while j < len(lines) and not lines[j].strip():
            j += 1
        hex_bytes = []
        while j < len(lines) and lines[j].strip() and not lines[j].startswith("No."):
            hex_bytes += lines[j][6:53].split()   # byte columns only, skips ASCII text
            j += 1
        i = j

        fields = parse_hex(hex_bytes)
        if fields is None:          # not an ICMP Echo Request/Reply
            continue

        fields["time"] = time       # seconds since capture start
        packets.append(fields)

    return packets


if __name__ == "__main__":
    pkts = parse("Captures/Node1.txt")
    print(f"{len(pkts)} echo packets")
    for p in pkts[:3]:
        print(p)
