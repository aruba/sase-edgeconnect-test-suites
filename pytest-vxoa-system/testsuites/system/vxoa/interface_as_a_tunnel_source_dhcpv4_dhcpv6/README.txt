Prerequisites:

=> Install DHCP server on the wanem:
    sudo dnf install dhcp-server
=> Install radvd server on the wanem:
    sudo dnf install radvd
=> Configure DHCP server on the wanem:
    Edit /etc/dhcp/dhcpd.conf and add the configuration present in  the file setup_wanem_dhcpd.conf
    Edit /etc/dhcp/dhcpd6.conf and add the configuration present in  the file setup_wanem_dhcpd6.conf
=> Configure radvd server on the wanem:
    Edit /etc/radvd.conf and add the configuration present in the file setup_wanem_radvd.conf
=> Since the wanem's eth1 interface is used to assign DHCPv4 addresses and is also brought down and up during the test,
    Add these lines to the /etc/sysconfig/network-scripts/ifcfg-eth1 file to make the configuration persistent:

    DEVICE=eth1
    BOOTPROTO=none
    ONBOOT=yes

    IPADDR=<redacted-ip>
    PREFIX=24

    IPV6INIT=yes
    IPV6ADDR=<redacted-ip>/64
    IPV6_AUTOCONF=no
    IPV6_DEFROUTE=yes


