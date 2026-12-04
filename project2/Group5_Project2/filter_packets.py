#!/bin/python

# filters icmp echo req and reply packets

def is_echo_packet(packet):
  # determines whether a packet record contains a req or reply
  
  # packet has to have a header
  if len(packet) < 2:
    return False
    
    
  #split summary into 7 fields
  fields = packet[1].split(maxsplit=6)
  
  
  if len(fields) != 7:
    return False
    
  protocol = fields[4]
  
  info = fields[6]
  
  # keeps the req and replies only
  
  return (
    protocol == "ICMP"
    and (
      info.startswith("Echo (ping) request")
      or info.startswith("Echo (ping) reply")
    )
  )
 
  
def filter(data, dataset):
  # filter capture, writes req and reply to new file, and returns name of file
    
  filename = f"{dataset}_filtered.txt"
    
  current_packet = []
    
  with open(filename, "w") as output:
    for line in data:
      
      # new header means new packet
      if line.lstrip().startswith("No."):
          
        #prcoesses prev packet
        if is_echo_packet(current_packet):
          output.writelines(current_packet)
            
        # begin new packet record
        current_packet = [line]
          
      elif current_packet:
        current_packet.append(line)
          
    #process the final packet in file
    if is_echo_packet(current_packet):
      output.writelines(current_packet)
        
  return filename
