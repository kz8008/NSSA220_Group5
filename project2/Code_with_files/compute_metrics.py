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
  
  
def compute_size_metrics(data, node_ip):
  # all of the 8 size metrics
  metrics = {
    "Requests Sent": 0,
    "Requests Received": 0,
    "Replies Sent": 0,
    "Replies Received": 0,
    "Request Bytes Sent": 0,
    "Request Bytes Received": 0,
    "Request Data Sent": 0,
    "Request Data Received": 0
  }
  
  #examine every packet
  for packet in data:
    
    # determines packet direction
    sent = packet["source_ip"] == node_ip
    received = packet["destination_ip"] == node_ip
    
    #process echo req
    if packet["icmp_type"] == 8:
      
      if sent:
        metrics["Requests Sent"] += 1
        
        metrics["Request Bytes Sent"] += (
          packet["frame_length"]
        )
        
        metrics["Request Data Sent"] += (
          packet["payload_size"]
        )
        
      elif received:
        metrics["Requests Received"] += 1
        
        metrics["Request Bytes Received"] += (
          packet["frame_length"]
        )
        
        metrics["Request Data Received"] += (
          packet["payload_size"]
        )
        
    # processes the echo replies
    elif packet["icmp_type"] == 0:
      
      if sent:
        metrics["Replies Sent"] += 1
        
      elif received:
        metrics["Replies Received"] += 1
        
  return metrics  


def match_pairs(data):
  pending = {}
  pairs = []

  for packet in data:
    if packet["icmp_type"] == 8:
      key = (packet["source_ip"], packet["destination_ip"], packet["seq"])
      pending[key] = packet

    elif packet["icmp_type"] == 0:
      key = (packet["destination_ip"], packet["source_ip"], packet["seq"])
      request = pending.pop(key, None)
      if request is not None:
        pairs.append((request, packet))

  return pairs


def compute_time_metrics(data, node_ip):
  pairs = match_pairs(data)

  # node sent the request and received the reply
  rtts = [
    reply["time"] - request["time"]
    for request, reply in pairs
    if request["source_ip"] == node_ip
  ]

  # node received the request and sent the reply
  delays = [
    reply["time"] - request["time"]
    for request, reply in pairs
    if request["destination_ip"] == node_ip
  ]

  avg_rtt = (sum(rtts) / len(rtts)) * 1000 if rtts else 0                  # ms
  avg_delay = (sum(delays) / len(delays)) * 1_000_000 if delays else 0     # microseconds

  return {
    "Average RTT (ms)": round(avg_rtt, 2),
    "Average Reply Delay (us)": round(avg_delay, 2),
    "Total RTT": sum(rtts),   # seconds
  }
