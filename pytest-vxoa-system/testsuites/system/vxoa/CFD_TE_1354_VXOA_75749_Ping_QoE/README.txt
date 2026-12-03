1. AppExpress debugging commands
===========================================
tubnug gX
tunbut z2
show ip-tracking ipsla-http-debug
-------------------------------------------

2. SLAAC interface to get required ip needs config files in wanem
===========================================
sudo yum install dhcp
DHCPv4 - vi /etc/dhcp/dhcpd.conf
systemctl restart dhcpd
systemctl status dhcpd          <= Make sure dhcpd service must be running, check it if wanem is rebooted

SLAAC - vi /etc/radvd.conf
sudo yum install radvd
service radvd restart
service radvd status            <= Make sure radvd service must be running, check it if wanem is rebooted

DHCPv6 - vi  /etc/dhcp/dhcpd6.conf
-------------------------------------------

3. Enable internet connectivity on wanem
===========================================
iptables -t nat -L
iptables -t nat -A POSTROUTING -o eth0 -j MASQUERADE
iptables -t nat -L
cat /proc/sys/net/ipv4/conf/eth0/forwarding
sysctl net.ipv4.ip_forward=1

vi /etc/sysctl.conf
net.ipv6.conf.all.forwarding=1     <= should be uncommented in wanem /etc/sysctl.conf to bring BIO tunnel on slaac intf
sysctl -p /etc/sysctl.conf         <= configuration can then be reloaded so that the changes take effect immediately
-------------------------------------------

4. Assign IPv6 Address to eth1 & eth2 in Wanem interface
===========================================
/sbin/ifconfig eth1 inet6 add <redacted-ip>/64
/sbin/ifconfig eth2 inet6 add <redacted-ip>/64
sysctl -p /etc/sysctl.conf
-------------------------------------------

5. On wanem nexthop ping should be working on eth1 and eth2 otherwise reboot the WANEM
===========================================
[root@sqaz7-wanem ~]# ping6 <redacted-ip>
PING <redacted-ip>(<redacted-ip>) 56 data bytes
64 bytes from 1001::20c:29ff:fe56:ba3e: icmp_seq=1 ttl=64 time=0.395 ms
^C
--- <redacted-ip> ping statistics ---
2 packets transmitted, 2 received, 0% packet loss, time 1037ms
rtt min/avg/max/mdev = 0.195/0.295/0.395/0.100 ms

[root@sqaz7-wanem ~]# ping6 <redacted-ip>
PING <redacted-ip>(<redacted-ip>) 56 data bytes
64 bytes from 1003::20c:29ff:fe62:1e20: icmp_seq=1 ttl=64 time=0.170 ms
64 bytes from 1003::20c:29ff:fe62:1e20: icmp_seq=2 ttl=64 time=0.232 ms
^C
--- <redacted-ip> ping statistics ---
2 packets transmitted, 2 received, 0% packet loss, time 1062ms
rtt min/avg/max/mdev = 0.170/0.201/0.232/0.031 ms
[root@sqaz7-wanem ~]#
-------------------------------------------

6. all TGs must have nameserver <redacted-ip>
===========================================
vim /etc/hosts
nameserver <redacted-ip>      <= must have it in TGB1 and TGC1
-------------------------------------------

7. Enable stats collector
===========================================
Local stats collector should be enabled for app express summary
-------------------------------------------

8. Zscaler account details
===========================================
zscaler_subscription,admin.zscalerbeta.net,<redacted-email>,<redacted>,<redacted>,<redacted-domain>,120
-------------------------------------------

9. Traffic files should be added in TGs
===========================================
test1_curl_url.sh       <== copied to TGB1 /root/
test2_curl_url.sh       <== copied to TGB1 /root/
test3_curl_url.sh       <== copied to TGC1 /root/
-------------------------------------------
