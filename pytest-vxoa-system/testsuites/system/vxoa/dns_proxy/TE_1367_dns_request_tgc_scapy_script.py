import lab_credentials
from scapy.all import *
import sys
import socket

def is_running_under_pytest():
    return "pytest" in sys.modules

def main():
    if not is_running_under_pytest():
        # Validate and retrieve arguments only if not running under pytest
        if len(sys.argv) < 3:
            print("Error: Missing required arguments.")
            sys.exit(1)

        src = sys.argv[1]
        dst = sys.argv[2]
    else:
        # Provide default values when running under pytest
        src = (lab_credentials.get('ip_1586'))
        dst = (lab_credentials.get('ip_1583'))

    # Build the DNS query packet
    ip_layer = IP(src=src, dst=dst)
    udp_layer = UDP(sport=57792, dport=53)

    dns_layer = DNS(
        aa=1,
        ra=1,
        qr=0,
        id=12345,
        qdcount=1,
        z=0,
        rcode=0,
        opcode=0,
        qd=DNSQR(
            qname='www.google.com',
            qtype='A',
        )
    )
    dns_query_packet = ip_layer / udp_layer / dns_layer
    dns_query_packet.show()
    send(dns_query_packet)

if __name__ == "__main__":
    main()