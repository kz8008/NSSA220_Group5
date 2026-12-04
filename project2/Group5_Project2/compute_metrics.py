#!/bin/python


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

     for packet in data:

          # determines packet src and dest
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

          #process the echo rep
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

     rtts = [
          reply["time"] - request["time"]
          for request, reply in pairs
          if request["source_ip"] == node_ip
     ]

     delays = [
          reply["time"] - request["time"]
          for request, reply in pairs
          if request["destination_ip"] == node_ip
     ]

     avg_rtt = (sum(rtts) / len(rtts)) * 1000 if rtts else 0
     avg_delay = (sum(delays) / len(delays)) * 1_000_000 if delays else 0

     return {
          "Average RTT (ms)": round(avg_rtt, 2),
          "Average Reply Delay (us)": round(avg_delay, 2),
          "Total RTT": sum(rtts), 
     }


def compute_distance_metrics(data, node_ip):
     # hop count = number of networks crossed. Each router decrements TTL by 1, so
     # the TTL drop between the request this node SENT and the reply it got back
     # tells us how many routers were crossed: hops = routers + 1.
     hops = [
          request["ttl"] - reply["ttl"] + 1
          for request, reply in match_pairs(data)
          if request["source_ip"] == node_ip
     ]
     avg_hops = sum(hops) / len(hops) if hops else 0
     return {"Average Request Hop Count": round(avg_hops, 2)}


def compute_rate_metrics(size_metrics, total_rtt_sec):
     # throughput = frame bytes of requests sent / sum of RTTs
     # goodput    = ICMP payload bytes of requests sent / sum of RTTs
     # kB = 1000 bytes
     if total_rtt_sec <= 0:
          return {"Request Throughput (kB/sec)": 0, "Request Goodput (kB/sec)": 0}
     throughput = (size_metrics["Request Bytes Sent"] / 1000) / total_rtt_sec
     goodput = (size_metrics["Request Data Sent"] / 1000) / total_rtt_sec
     return {
          "Request Throughput (kB/sec)": round(throughput, 1),
          "Request Goodput (kB/sec)": round(goodput, 1),
     }


def compute(data, node):
     # all metrics for ONE node -> list of (node, category, metric, value) rows,
     # in the same order as project_2_results.csv
     node_ip = identify_node_ip(data)

     size = compute_size_metrics(data, node_ip)
     time = compute_time_metrics(data, node_ip)
     rates = compute_rate_metrics(size, time["Total RTT"])
     distance = compute_distance_metrics(data, node_ip)

     rows = [(node, "Size", name, value) for name, value in size.items()]
     rows.append((node, "Time", "Average RTT (ms)", time["Average RTT (ms)"]))
     rows.append((node, "Time", "Request Throughput (kB/sec)", rates["Request Throughput (kB/sec)"]))
     rows.append((node, "Time", "Request Goodput (kB/sec)", rates["Request Goodput (kB/sec)"]))
     rows.append((node, "Time", "Average Reply Delay (us)", time["Average Reply Delay (us)"]))
     rows.append((node, "Distance", "Average Request Hop Count", distance["Average Request Hop Count"]))
     return rows

def write_csv(rows, path="project_2_results.csv"):
     with open(path, "w", newline="") as out:
          out.write("Node,Category,Metric,Value\r\n")
          for node, category, metric, value in rows:
               out.write(f"{node},{category},{metric},{value}\r\n")