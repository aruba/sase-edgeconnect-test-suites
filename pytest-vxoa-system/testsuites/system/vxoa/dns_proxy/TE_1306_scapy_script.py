import lab_credentials
from scapy.all import *
import sys
import socket

def validate_ip(ip):
    try:
        socket.inet_aton(ip)
        return True
    except OSError:
        return False

def is_running_under_pytest():
    return "pytest" in sys.modules

def main():
    if not is_running_under_pytest():
        # Validate and retrieve arguments only if not running under pytest
        if len(sys.argv) < 8:
            print("Error: Missing required arguments.")
            sys.exit(1)

        ip_address = sys.argv[1]
        if not validate_ip(ip_address):
            print(f"Error: '{ip_address}' is not a valid IP address.")
            sys.exit(1)

        aa_flag = int(sys.argv[2])
        qdcount = int(sys.argv[3])
        ancount = int(sys.argv[4])
        nscount = int(sys.argv[5])
        arcount = int(sys.argv[6])
        qname = sys.argv[7]
    else:
        # Provide default values when running under pytest
        ip_address = (lab_credentials.get('ip_2727'))
        aa_flag = 0
        qdcount = 1
        ancount = 0
        nscount = 0
        arcount = 0
        qname = "example.com"

    # Build the DNS query packet
    ip_layer = IP(dst=ip_address)
    udp_layer = UDP(sport=RandShort(), dport=53)
    dns_layer = DNS(
        qr=0,
        opcode=0,
        aa=aa_flag,
        tc=0,
        rd=1,
        ra=0,
        z=0,
        rcode=0,
        qdcount=qdcount,
        ancount=ancount,
        nscount=nscount,
        arcount=arcount,
        qd=DNSQR(
            qname=qname,
            qtype="A",
            qclass="IN"
        )
    )

    dns_query_packet = ip_layer / udp_layer / dns_layer
    dns_query_packet.show()
    send(dns_query_packet)

if __name__ == "__main__":
    main()