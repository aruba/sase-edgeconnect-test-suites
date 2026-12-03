To simulate ICMP traffic, we are using Scapy, a powerful Python-based tool for network packet manipulation.
The script generates 12k different ips and sends ICMP packets to each IP address with a 1 ms interval between packets.

Copy files from TGA1 and TGA2 to /root directory of TG and changes the name to icmp_10k_flows.py and gre_10k_flows.py respectively.

To run the trafic script, execute the following command in the terminal:

nohup python3 icmp_10k_flows.py &

nohup python3 gre_10k_flows.py &