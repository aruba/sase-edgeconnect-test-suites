Prerequisites:

=> Install DHCP server on the wanem:
    sudo dnf install dhcp-server
=> Install radvd server on the wanem:
    sudo dnf install radvd
=> Configure DHCP server on the wanem:
    Edit /etc/dhcp/dhcpd6.conf and add the configuration present in  the file setup_wanem_dhcpd6.conf
=> Configure radvd server on the wanem:
    Edit /etc/radvd.conf and add the configuration present in the file setup_wanem_radvd.conf
=> Since the wanem's eth1 interface is used to assign DHCPv6 addresses and is also brought down and up during the test,
    Add these lines to the /etc/sysconfig/network-scripts/ifcfg-eth1 file to make the configuration persistent:

    TYPE=Ethernet
    BOOTPROTO=static
    NAME=eth1
    DEVICE=eth1
    ONBOOT=yes
    #HWADDR=00:0c:29:35:73:44
    IPADDR=<redacted-ip>
    NETMASK=255.255.255.0
    IPV6INIT=yes
    IPV6ADDR=<redacted-ip>/64
    IPV6_AUTOCONF=no




