1.Check MTU sizes on TGA,TGB,LAN0 of appliances A and B , WANEM1, everything should be set to 9000

		[root@SQA-AUTO3-tga ~]# ifconfig eth1
		eth1: flags=4163<UP,BROADCAST,RUNNING,MULTICAST>  mtu 9000
				inet <redacted-ip>  netmask 255.255.255.0  broadcast <redacted-ip>
				inet6 <redacted-ip>  prefixlen 64  scopeid 0x20<link>
				inet6 <redacted-ip>  prefixlen 64  scopeid 0x0<global>
				ether 00:0c:29:d7:ea:86  txqueuelen 1000  (Ethernet)
				RX packets 8  bytes 656 (656.0 B)
				RX errors 0  dropped 194  overruns 0  frame 0
				TX packets 140041  bytes 32822741 (31.3 MiB)
				TX errors 0  dropped 0 overruns 0  carrier 0  collisions 0

		[root@SQA-AUTO3-tga ~]#

		[root@SQA-AUTO3-tga ~]#
        [root@SQA-AUTO3-tga ~]#
        [root@SQA-AUTO3-tga ~]# ip route
        default via <redacted-ip> dev eth0 proto dhcp metric 100
        <redacted-ip>/24 via <redacted-ip> dev eth1 proto static metric 103
        <redacted-ip>/24 dev eth1 proto kernel scope link src <redacted-ip> metric 103
        <redacted-ip>/24 via <redacted-ip> dev eth2 proto static metric 102
        <redacted-ip>/24 dev eth2 proto kernel scope link src <redacted-ip> metric 102
        <redacted-ip>/24 via <redacted-ip> dev eth1 proto static metric 103
        <redacted-ip>/24 via <redacted-ip> dev eth1 proto static metric 103
        <redacted-ip>/24 via <redacted-ip> dev eth2 proto static metric 102
        <redacted-ip>/24 via <redacted-ip> dev eth2 proto static metric 102
        <redacted-ip>/18 via <redacted-ip> dev eth0 proto static metric 100
        <redacted-ip>/24 dev eth0 proto kernel scope link src <redacted-ip> metric 100
        <redacted-ip>/8 via <redacted-ip> dev eth0 proto static metric 100
        <redacted-ip>/8 via <redacted-ip> dev eth0 proto static metric 100
        [root@SQA-AUTO3-tga ~]#
        [root@SQA-AUTO3-tga ~]#
        [root@SQA-AUTO3-tga ~]#
        [root@SQA-AUTO3-tga ~]#
        [root@SQA-AUTO3-tga ~]# route -n
        Kernel IP routing table
        Destination     Gateway         Genmask         Flags Metric Ref    Use Iface
        0.0.0.0         <redacted-ip>     0.0.0.0         UG    100    0        0 eth0
        <redacted-ip>      <redacted-ip>     255.255.255.0   UG    103    0        0 eth1
        <redacted-ip>      0.0.0.0         255.255.255.0   U     103    0        0 eth1
        <redacted-ip>      <redacted-ip>     255.255.255.0   UG    102    0        0 eth2
        <redacted-ip>      0.0.0.0         255.255.255.0   U     102    0        0 eth2
        <redacted-ip>      <redacted-ip>     255.255.255.0   UG    103    0        0 eth1
        <redacted-ip>      <redacted-ip>     255.255.255.0   UG    103    0        0 eth1
        <redacted-ip>      <redacted-ip>     255.255.255.0   UG    102    0        0 eth2
        <redacted-ip>      <redacted-ip>     255.255.255.0   UG    102    0        0 eth2
        <redacted-ip>     <redacted-ip>     255.255.192.0   UG    100    0        0 eth0
        <redacted-ip>     0.0.0.0         255.255.255.0   U     100    0        0 eth0
        <redacted-ip>        <redacted-ip>     255.0.0.0       UG    100    0        0 eth0
        <redacted-ip>        <redacted-ip>     255.0.0.0       UG    100    0        0 eth0
        [root@SQA-AUTO3-tga ~]#



		[root@SQA-AUTO3-tgb ~]# ifconfig eth1
		eth1: flags=4163<UP,BROADCAST,RUNNING,MULTICAST>  mtu 9000
				inet <redacted-ip>  netmask 255.255.255.0  broadcast <redacted-ip>
				inet6 <redacted-ip>  prefixlen 64  scopeid 0x20<link>
				inet6 <redacted-ip>  prefixlen 64  scopeid 0x0<global>
				ether 00:0c:29:18:10:80  txqueuelen 1000  (Ethernet)
				RX packets 0  bytes 0 (0.0 B)
				RX errors 0  dropped 178  overruns 0  frame 0
				TX packets 140048  bytes 32825071 (31.3 MiB)
				TX errors 0  dropped 0 overruns 0  carrier 0  collisions 0

		[root@SQA-AUTO3-tgb ~]#

		[root@SQA-AUTO3-tgb ~]#
        [root@SQA-AUTO3-tgb ~]# ip route
        default via <redacted-ip> dev eth0 proto dhcp metric 100
        default via <redacted-ip> dev eth1 proto static metric 103
        <redacted-ip>/24 via <redacted-ip> dev eth1 proto static metric 103
        <redacted-ip>/24 via <redacted-ip> dev eth1 proto static metric 103
        <redacted-ip>/24 via <redacted-ip> dev eth2 proto static metric 102
        <redacted-ip>/24 via <redacted-ip> dev eth2 proto static metric 102
        <redacted-ip>/24 via <redacted-ip> dev eth1 proto static metric 103
        <redacted-ip>/24 dev eth1 proto kernel scope link src <redacted-ip> metric 103
        <redacted-ip>/24 via <redacted-ip> dev eth2 proto static metric 102
        <redacted-ip>/24 dev eth2 proto kernel scope link src <redacted-ip> metric 102
        <redacted-ip>/18 via <redacted-ip> dev eth0 proto static metric 100
        <redacted-ip>/24 dev eth0 proto kernel scope link src <redacted-ip> metric 100
        <redacted-ip>/8 via <redacted-ip> dev eth0 proto static metric 100
        <redacted-ip>/8 via <redacted-ip> dev eth0 proto static metric 100
        [root@SQA-AUTO3-tgb ~]#
        [root@SQA-AUTO3-tgb ~]#
        [root@SQA-AUTO3-tgb ~]# route -n
        Kernel IP routing table
        Destination     Gateway         Genmask         Flags Metric Ref    Use Iface
        0.0.0.0         <redacted-ip>     0.0.0.0         UG    100    0        0 eth0
        0.0.0.0         <redacted-ip>     0.0.0.0         UG    103    0        0 eth1
        <redacted-ip>      <redacted-ip>     255.255.255.0   UG    103    0        0 eth1
        <redacted-ip>      <redacted-ip>     255.255.255.0   UG    103    0        0 eth1
        <redacted-ip>      <redacted-ip>     255.255.255.0   UG    102    0        0 eth2
        <redacted-ip>      <redacted-ip>     255.255.255.0   UG    102    0        0 eth2
        <redacted-ip>      <redacted-ip>     255.255.255.0   UG    103    0        0 eth1
        <redacted-ip>      0.0.0.0         255.255.255.0   U     103    0        0 eth1
        <redacted-ip>      <redacted-ip>     255.255.255.0   UG    102    0        0 eth2
        <redacted-ip>      0.0.0.0         255.255.255.0   U     102    0        0 eth2
        <redacted-ip>     <redacted-ip>     255.255.192.0   UG    100    0        0 eth0
        <redacted-ip>     0.0.0.0         255.255.255.0   U     100    0        0 eth0
        <redacted-ip>        <redacted-ip>     255.0.0.0       UG    100    0        0 eth0
        <redacted-ip>        <redacted-ip>     255.0.0.0       UG    100    0        0 eth0
        [root@SQA-AUTO3-tgb ~]#


		[root@SQA-AUTO3-wanem ~]# ifconfig eth1
		eth1: flags=4163<UP,BROADCAST,RUNNING,MULTICAST>  mtu 9000
				inet <redacted-ip>  netmask 255.255.255.0  broadcast <redacted-ip>
				inet6 <redacted-ip>  prefixlen 64  scopeid 0x20<link>
				inet6 <redacted-ip>  prefixlen 64  scopeid 0x0<global>
				ether 00:0c:29:a0:0c:a5  txqueuelen 1000  (Ethernet)
				RX packets 19955  bytes 1249964 (1.1 MiB)
				RX errors 0  dropped 170  overruns 0  frame 0
				TX packets 158408  bytes 33511281 (31.9 MiB)
				TX errors 0  dropped 0 overruns 0  carrier 0  collisions 0

		[root@SQA-AUTO3-wanem ~]# ifconfig eth2
		eth2: flags=4163<UP,BROADCAST,RUNNING,MULTICAST>  mtu 9000
				inet <redacted-ip>  netmask 255.255.255.0  broadcast <redacted-ip>
				inet6 <redacted-ip>  prefixlen 64  scopeid 0x0<global>
				inet6 <redacted-ip>  prefixlen 64  scopeid 0x20<link>
				ether 00:0c:29:a0:0c:af  txqueuelen 1000  (Ethernet)
				RX packets 20014  bytes 1241402 (1.1 MiB)
				RX errors 0  dropped 129  overruns 0  frame 0
				TX packets 158298  bytes 33521778 (31.9 MiB)
				TX errors 0  dropped 0 overruns 0  carrier 0  collisions 0

		[root@SQA-AUTO3-wanem ~]#
		[root@SQA-AUTO3-wanem ~]#


2.check in wanem1 for routes to tga via eth1 ip
3.check in wanem1 for routes to tgb via  eth2 ip


		[root@SQA-AUTO3-wanem ~]# ip route add <redacted-ip>/64 via  <redacted-ip> dev eth2

		[root@SQA-AUTO3-wanem ~]# ip -6 route
		<redacted-ip> dev lo proto kernel metric 256 pref medium
		<redacted-ip>/64 via <redacted-ip> dev eth1 proto static metric 101 pref medium
		<redacted-ip>/64 dev eth1 proto kernel metric 101 pref medium
		<redacted-ip>/64 dev eth2 proto kernel metric 102 pref medium
		<redacted-ip>/64 via <redacted-ip> dev eth2 metric 1024 pref medium
		<redacted-ip>/64 via <redacted-ip> dev eth2 proto static metric 102 pref medium
		<redacted-ip> dev eth2 proto static metric 102 pref medium
		<redacted-ip>/64 dev eth0 proto kernel metric 100 pref medium
		<redacted-ip>/64 dev eth1 proto kernel metric 101 pref medium
		<redacted-ip>/64 dev eth2 proto kernel metric 102 pref medium
		[root@SQA-AUTO3-wanem ~]#

		[root@SQA-AUTO3-wanem ~]#
        [root@SQA-AUTO3-wanem ~]# ip route
        default via <redacted-ip> dev eth0 proto dhcp metric 100
        <redacted-ip>/24 dev eth1 proto kernel scope link src <redacted-ip> metric 101
        <redacted-ip>/24 via <redacted-ip> dev eth1 proto static metric 101
        <redacted-ip>/24 dev eth2 proto kernel scope link src <redacted-ip> metric 102
        <redacted-ip>/24 via <redacted-ip> dev eth2 proto static metric 102
        <redacted-ip>/18 via <redacted-ip> dev eth0 proto static metric 100
        <redacted-ip>/24 dev eth0 proto kernel scope link src <redacted-ip> metric 100
        <redacted-ip>/8 via <redacted-ip> dev eth0 proto static metric 100
        <redacted-ip>/8 via <redacted-ip> dev eth0 proto static metric 100

        [root@SQA-AUTO3-wanem ~]# route -n
        Kernel IP routing table
        Destination     Gateway         Genmask         Flags Metric Ref    Use Iface
        0.0.0.0         <redacted-ip>     0.0.0.0         UG    100    0        0 eth0
        <redacted-ip>      0.0.0.0         255.255.255.0   U     101    0        0 eth1
        <redacted-ip>      <redacted-ip>     255.255.255.0   UG    101    0        0 eth1
        <redacted-ip>      0.0.0.0         255.255.255.0   U     102    0        0 eth2
        <redacted-ip>      <redacted-ip>     255.255.255.0   UG    102    0        0 eth2
        <redacted-ip>     <redacted-ip>     255.255.192.0   UG    100    0        0 eth0
        <redacted-ip>     0.0.0.0         255.255.255.0   U     100    0        0 eth0
        <redacted-ip>        <redacted-ip>     255.0.0.0       UG    100    0        0 eth0
        <redacted-ip>        <redacted-ip>     255.0.0.0       UG    100    0        0 eth0
        [root@SQA-AUTO3-wanem ~]#


4.ping and check nieghbor ips on wanem1
		[root@SQA-AUTO3-wanem ~]# ping6 <redacted-ip>
		PING <redacted-ip>(<redacted-ip>) 56 data bytes
		64 bytes from fddd:1e1a:7f98:a048::2: icmp_seq=1 ttl=64 time=0.650 ms
		^C
		--- <redacted-ip> ping statistics ---
		1 packets transmitted, 1 received, 0% packet loss, time 0ms
		rtt min/avg/max/mdev = 0.650/0.650/0.650/0.000 ms
		[root@SQA-AUTO3-wanem ~]# ping6 <redacted-ip>
		PING <redacted-ip>(<redacted-ip>) 56 data bytes
		64 bytes from fddd:1e1a:7f98:a047::2: icmp_seq=1 ttl=64 time=0.649 ms
		^C
		--- <redacted-ip> ping statistics ---
		1 packets transmitted, 1 received, 0% packet loss, time 0ms
		rtt min/avg/max/mdev = 0.649/0.649/0.649/0.000 ms
		[root@SQA-AUTO3-wanem ~]#


5.flap eth1 and eth2  interfaces on wanem1 if the neigbhore ips are not reachable
		[root@SQA-AUTO3-wanem ~]# ifdown eth1
		Connection 'eth1' successfully deactivated (D-Bus active path: /org/freedesktop/NetworkManager/ActiveConnection/23)

		[root@SQA-AUTO3-wanem ~]# ifdown eth2
		Connection 'eth2' successfully deactivated (D-Bus active path: /org/freedesktop/NetworkManager/ActiveConnection/24)

		[root@SQA-AUTO3-wanem ~]# ifup eth1
		Connection successfully activated (D-Bus active path: /org/freedesktop/NetworkManager/ActiveConnection/25)

		[root@SQA-AUTO3-wanem ~]# ifup eth2
		Connection successfully activated (D-Bus active path: /org/freedesktop/NetworkManager/ActiveConnection/26)


6.Check for lan0 and wan0 IPv6 addresses on CLI , sometimes ip will be visible on GUI but not on CLI,in that case shut/no shut the interface.May face reachability issue due to this

			SQA-AUTO3-ECVB (config) # int wan0 shutdown
		SQA-AUTO3-ECVB (config) # no int wan0 shutdown
		SQA-AUTO3-ECVB (config) # show interfaces wan0
		Interface wan0 state
		   Admin up:           yes
		   Link up:            yes
		   IPv4 address:       <redacted-ip>
		   Netmask:            255.255.255.0
		   IPv6 address:       <redacted-ip>/64 (alias: 'wan0:1')
		   IPv6 address:       <redacted-ip>/64
		   Speed:              25000Mb/s
		   Duplex:             full
		   Interface type:     ethernet
		   MTU:                1500
		   HW address:         00:0C:29:5E:0B:CF

		   RX bytes:           60
		   RX packets:         1
		   RX mcast packets:   0
		   RX discards:        0
		   RX errors:          0
		   RX overruns:        0
		   RX frame:           0

		   TX bytes:           1104
		   TX packets:         10
		   TX discards:        0
		   TX errors:          0
		   TX overruns:        0
		   TX carrier:         0
		   TX collisions:      0
		SQA-AUTO3-ECVB (config) # show interfaces lan0
		Interface lan0 state
		   Admin up:           yes
		   Link up:            yes
		   IPv4 address:       <redacted-ip>
		   Netmask:            255.255.255.0
		   IPv6 address:       <redacted-ip>/64
		   IPv6 address:       <redacted-ip>/64 (alias: 'lan0:1')
		   Speed:              25000Mb/s
		   Duplex:             full
		   Interface type:     ethernet
		   MTU:                9000
		   HW address:         00:0C:29:5E:0B:D9

		   RX bytes:           180
		   RX packets:         3
		   RX mcast packets:   0
		   RX discards:        0
		   RX errors:          0
		   RX overruns:        0
		   RX frame:           0

		   TX bytes:           1082
		   TX packets:         9
		   TX discards:        0
		   TX errors:          0
		   TX overruns:        0
		   TX carrier:         0
		   TX collisions:      0
		SQA-AUTO3-ECVB (config) #
