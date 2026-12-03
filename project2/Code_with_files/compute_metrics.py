#!/bin/python


def compute(data: list[str]):
    print(f"called compute function in compute_metrics.py, {len(data)=}")
    # simple example: compute count, mean, min, max
    return {
        "count": len(data),
        "mean": round(sum(data) / len(data), 2),
        "min": min(data),
        "max": max(data),
    }


if __name__ == "__main__":
    print("running test code")
    test_data = range(10)
    print(f"{test_data=}")
    print(f"{compute(test_data)=}")
    # Verify method still works
    assert compute(test_data) == {"count": 10, "mean": 4.5, "min": 0, "max": 9}
    

def identify_node_ip(data):
  # makes sure packet data exists
  if not data:
    raise ValueError("No packets available")
    
  # start with ip of 1st packet
  possible_ips = {
    data[0]["source_ip"],
    data[0]["destination_ip"]
  }
  
  # find ip addr common to every packet
  for packet in data:
    packet_ips = {
      packet["source_ip"],
      packet["destination_ip"]
    }
    
    possible_ips = possible_ips.intersection(packet_ips)
    
  # make sure only 1 ip remains
  if len(possible_ips) != 1:
    raise ValueError("Unable to identify local node IP")
    
  
  return next(iter(possible_ips))
