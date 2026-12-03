import lab_credentials
import pytest
from api.common.apmgm_dependency import *
from api.common.temp_dependency import *
from testsuites.system.common.system_helpers import DhcpHelpers

pytestmark = [
    pytest.mark.systest_dhcp,
    pytest.mark.dhcp_relay,
    pytest.mark.test_verify_relay_with_list_of_servers_all_lan_interfaces_50
]
class TestVerifyLanDhcpRelayConfiguration(SystemVxoaDhcpRelayTemp, TestCase):
    """
    dhcp-relay_19:Verification of DHCP Relay configured with list of unique DHCP Servers on all LAN interfaces (50)
    author: zdai
    """
    def init(self):
        self.interfaceNO = 0
        self.dhcpserver = [self.tb_para["WANEM_DPIP1"],self.tb_para["TG2_DPIP"]]  #Config on tgb and wanem1
        self.tgInterface = 1
        self.dhcprelayip = self.tb_para["ecva-lan0-ip"]
        self.howmuch=3

    def test_verify_relay_with_list_of_servers_all_lan_interfaces_50(self):
        #tga_mac_addr = self.getMacAddress(tg=self.tgs[0], interface=self.tgInterface)
        self.stopDHCPServer(self.wanemsession)
        self.stopDHCPServer(self.tgs[0]['tgsess'])
        self.stopDHCPServer(self.tgs[1]['tgsess'])
        self.restoreDeployment()
        # configure mgmt route on ecvb
        self.addMGMTRouteOnAppliance(spsession = self.spsessions[0])
        # Config tunnel
        self.createTunnels()
        self.verifyTunnelsUpCount(self.spsessions, max_tun=1)
        self.tgs[0]['tgsess'].execute("ping %s &" % self.tb_para["TG2_DPIP"])
        self.verifyFlow1(self.tb_para["TG1_DPIP"], self.tb_para["TG2_DPIP"], port1=0, port2=0, sp=self.sps[1],
                         appExp="Icmp")
        self.tgs[0]['tgsess'].execute("killall ping")

        self.step.genStep("Config relay...")
        i = 0
        vlanNetwork = 20
        self.subinterfaceNO = 0
        self.setupDHCPRelay(self.interfaceNO, self.subinterfaceNO, self.dhcpserver, self.policy[0], enabled=True,
                            applianceB=False)
        while i < self.howmuch:
            # Config 50 VLAN on ECVA
            command = [("system router rtr1 ip 10.%s.197.10 /24 nexthop 0.0.0.0 vlan %s") % (vlanNetwork, vlanNetwork)]
            list(map(lambda x: self.spsessions[0].execute(x), command))
            # Config 50 VLAN on tga
            self.tgs[0]['tgsess'].execute("ifdown eth1")
            self.__enableDHCPInterface(tg=self.tgs[0], interfaceNO=1, vlanId=vlanNetwork)
            # Config 50 DHCP Relay
            self.subinterfaceNO = i + 1
            # self.subinterfaceNO=0 is lan0, =1+ is vlan begin
            self.setupDHCPRelay(self.interfaceNO, self.subinterfaceNO, self.dhcpserver, self.policy[0], enabled=True,
                                applianceB=False)
            i = i+1
            vlanNetwork = vlanNetwork+1
        self.verifyDHCPRelayConfigurationByCLI(session=self.spsessions[0])

        # Config server on WANEM1 with network range 200
        self.configDHCPserveronwanem2(configFromIp=self.tb_para["TG1_DPIP"], configRouter=self.dhcprelayip,
                                      wanemsession=self.wanemsession, wanemnetw=self.tb_para["WANEM_DPIP1"], endIp=230,configvlan=True)
        # Config server on TGB with network range 200
        self.configDHCPserveronwanem2(configFromIp=self.tb_para["TG1_DPIP"], configRouter=self.dhcprelayip,
                                      wanemsession=self.tgs[1]['tgsess'], wanemnetw=self.tb_para["TG2_DPIP"], endIp=230,configvlan=True)

        messResult=self.verifyDHCPpackage(session=self.spsessions[0], tg=self.tgs[0], interfaceNO=self.tgInterface, sessioninterface="lan0")
        self.step.genStep("1.Verify IP address assignment is successful based on the nearest reachable Server (wanem)")
        self.verifyAssignment(tgsession=self.tgs[0], server=self.dhcpserver[0])
        ipresult = self.getAllIPonTG(tgsession=self.tgs[0])

        self.step.genStep("2.Verify the flows on ECVA and on ECVB and ECVD")
        # Verify that DHCP requests are classified as "BOOTP-DHCP" in the flows
        # with dhcp messages traversing through SP tunnels and as passthrough tunnel traffic
        self.step.genInfo("==========Wait 60s==========")
        time.sleep(60)
        self.verifyFlow1(self.tb_para["WANEM_DPIP1"], ipresult[0], port1=67, port2=68, sp=self.sps[0], appExp='Bootp-dhcp')
        self.step.genStep("3.Initiate a release/renew from all the clients")
        # Verify that DHCP release/renew messages generated from the clients are relayed to the Servers by appliance and renewal is successful.
        # no release message sent to server

        self.step.genStep("4.Verify that the DHCP flows does not affect the CPU usage or trigger memory leak on the appliance")
        self.verifyCPUusageAndmemoryleak(spsession = self.spsessions[0])

        self.step.genStep("5.Repeat the tests by shutting down the DHCP Server(s) on 'wanem',DHCP IP address assignment is from 'tgb' server.")
        self.stopDHCPServer(self.wanemsession)
        messResult = self.verifyDHCPpackage(session=self.spsessions[0], tg=self.tgs[0], interfaceNO=self.tgInterface,
                                            sessioninterface="lan0")
        self.step.genStep("5-1.Verify IP address assignment is successful based on the nearest reachable Server (wanem)")
        self.verifyAssignment(tgsession=self.tgs[0], server=self.dhcpserver[1])
        self.step.genStep("5-2.Verify the flows on ECVA and on ECVB and ECVD")
        self.step.genInfo("==========Wait 60s==========")
        time.sleep(60)
        self.verifyFlow1(self.tb_para["TG2_DPIP"], ipresult[0], port1=67, port2=68, sp=self.sps[0],
                         appExp='Bootp-dhcp')

    def configDHCPserveronwanem2(self, configFromIp="", configRouter="", wanemsession="", wanemnetw="", endIp=100,configvlan=False):
        self.step.genStep("Setup DHCP server on wanem and start dhcpd service.")
        i = 0
        vlanNetwork = 19
        straaa=""
        vlanlist=[]

        if configvlan == True:
            while i < self.howmuch + 1:
                configFromIp = configFromIp.replace(".%s." % re.split(r'\.', configFromIp)[1], ".%s." % str(vlanNetwork))
                vlanrelayip = configFromIp.replace("7.%s" % re.split(r'\.', configFromIp)[3], "7.%s" % str(10))
                vlanwithzero = configFromIp.replace("7.%s" % re.split(r'\.', configFromIp)[3], "7.%s" % str(0))
                vlanlist.append(vlanwithzero)
                self.step.genInfo("New ip:%s" % configFromIp)
                self.step.genInfo("New ip network list:%s" % vlanlist)
                #Add route on wanem
                self.wanemsession.execute(("ip route add %s/24 via " + lab_credentials.get('ip_1325') + " dev eth1") % vlanwithzero)
                dhcpConfiguration = self.getDhcpConfigurationFromIp(ip=configFromIp, endIp=endIp, router=vlanrelayip)
                ccc = [
                    "subnet %s netmask %s {\nrange %s %s;\noption subnet-mask %s;\noption broadcast-address %s;\noption routers %s;\noption domain-name-servers %s;\noption ntp-servers %s;\ndefault-lease-time %s;\nmax-lease-time %s;\n}\n"
                    % (dhcpConfiguration['dhcp_subnet'], dhcpConfiguration['dhcp_netmask'],
                       dhcpConfiguration['dhcp_range_from'], dhcpConfiguration['dhcp_range_to'],
                       dhcpConfiguration['dhcp_subnet_mask'], dhcpConfiguration['dhcp_boardcast'],
                       dhcpConfiguration['dhcp_router'], dhcpConfiguration['dhcp_dns'], dhcpConfiguration['dhcp_ntp'],
                       self.lease_time, self.lease_time)]
                self.step.genInfo("ccc:%s" % ccc)
                straaa = straaa + str(ccc[0])
                i = i + 1
                vlanNetwork = vlanNetwork + 1
        else:
            dhcpConfiguration = self.getDhcpConfigurationFromIp(ip=configFromIp, endIp=endIp, router=configRouter)
            ccc = [
                "subnet %s netmask %s {\nrange %s %s;\noption subnet-mask %s;\noption broadcast-address %s;\noption routers %s;\noption domain-name-servers %s;\noption ntp-servers %s;\ndefault-lease-time %s;\nmax-lease-time %s;\n}\n"
                % (dhcpConfiguration['dhcp_subnet'], dhcpConfiguration['dhcp_netmask'],
                   dhcpConfiguration['dhcp_range_from'], dhcpConfiguration['dhcp_range_to'],
                   dhcpConfiguration['dhcp_subnet_mask'], dhcpConfiguration['dhcp_boardcast'],
                   dhcpConfiguration['dhcp_router'], dhcpConfiguration['dhcp_dns'], dhcpConfiguration['dhcp_ntp'],
                   self.lease_time, self.lease_time)]
            self.step.genInfo("ccc:%s" % ccc)
            straaa = straaa + str(ccc[0])

        configure_content = (
                "ddns-update-style interim;\n"
                "ignore client-updates;\n"
                "%s"
                "subnet %s.0 netmask %s {\n"
                "}\n"
                % (straaa, '.'.join(re.split(r'\.', wanemnetw)[0:3]), dhcpConfiguration['dhcp_netmask']
                   )
        )
        self.step.genInfo("Config server1:%s" % configure_content)

        wanemsession.execute("mv -f /etc/dhcpd.conf /etc/dhcpd.conf.bak")
        wanemsession.execute("echo '%s' > /etc/dhcpd.conf" % configure_content)
        wanemsession.execute("echo '%s' > /etc/dhcp/dhcpd.conf" % configure_content)
        wanemsession.execute("service dhcpd restart")

    def verifyAssignment(self, tgsession, server):
        tga_mac_addr = self.getMacAddress(tg=tgsession, interface=self.tgInterface)
        response = ""
        tgsession['tgsess'].execute('clear')
        tgsession['tgsess'].execute('cd dhtest-master')
        response = tgsession['tgsess'].execute(
            './dhtest -m %s -i eth%s -T 5 -V' % (tga_mac_addr, self.tgInterface))
        tgsession['tgsess'].execute('killall dhtest')
        #self.step.genInfo(response)
        assert_true("DHCP offer received" in response)
        assert_true(("DHCP server  - %s" % str(server)) in response)
        assert_true(("DHCP Relay agent IP - %s" % self.dhcprelayip) in response)
        assert_true(("Router/gateway - %s" % self.dhcprelayip) in response)
        i = 0
        vlanNetwork = 20
        while i < self.howmuch:
            response = ""
            tgsession['tgsess'].execute('killall dhtest')
            tgsession['tgsess'].execute('clear')
            tgsession['tgsess'].execute('cd dhtest-master')
            response = tgsession['tgsess'].execute('./dhtest -m %s -i eth%s.%s -T 5 -V' % (tga_mac_addr, self.tgInterface, vlanNetwork))
            tgsession['tgsess'].execute('killall dhtest')
            #self.step.genInfo(response)
            assert_true("DHCP offer received" in response)
            assert_true(("DHCP server  - %s" % str(server)) in response)
            assert_true(("DHCP Relay agent IP - 10.%s.197.10" % vlanNetwork) in response)
            assert_true(("Router/gateway - 10.%s.197.10" % vlanNetwork) in response)
            i=i+1
            vlanNetwork = vlanNetwork+1

    def verifyDHCPpackage(self, session, tg, interfaceNO, sessioninterface):
        self.step.genStep("Verify DHCP Relay functionality: Discover,Offer,Request,Ack")
        applianceCliToShell(session)
        session.execute("tcpdump -i %s -s 0 -w ~/111target.cap -c 60 udp and port 67 and port 68 &" % sessioninterface)
        self.configDHCPclient(tg, interfaceNO)

        reboot_result = tg['tgsess'].execute("service network restart")
        self.step.genInfo("reboot_result:%s"%reboot_result)
        if "FAILED" in reboot_result:
            tg['tgsess'].execute("reboot")
            self.step.genInfo("Wait 30s, reboot tga")
            time.sleep(30)
            self.tgs = createSpecificTgInfos(["tga", "tgb"])

        session.execute("killall tcpdump")
        session.execute("cd ~")
        session.execute("ls")
        messResult = session.execute("tcpdump -r 111target.cap -vvv")
        applianceShellToCli(session)
        return messResult

    def __enableDHCPInterface(self, tg=None, interfaceNO=1, vlanId=99):
        """
        Modify interface to enable dhcp client
        :param tg: tg connection
        :param interfaceNO: 1: eth1, 2: eth2
        :return:
        """
        ifcfg_eth_content = tg['tgsess'].execute("cat /etc/sysconfig/network-scripts/ifcfg-eth%d" % interfaceNO)
        #self.step.genInfo("Enable dhcp on interface!")
        #self.step.genInfo(ifcfg_eth_content)
        ifcfg_eth_content_new = []
        for line in ifcfg_eth_content.splitlines():
            if "TYPE=" in line.upper() or "DEVICE=" in line.upper() or "HWADDR=" in line.upper() or "ONBOOT" in line.upper():
                if vlanId != 0 and "DEVICE=" in line.upper():
                    ifcfg_eth_content_new.append("%s.%d" % (line.strip(), vlanId))
                else:
                    ifcfg_eth_content_new.append(line)
        ifcfg_eth_content_new.append("BOOTPROTO=dhcp")
        ifcfg_eth_content_new.append("VLAN=yes")
        tg['tgsess'].execute("echo '%s' > /etc/sysconfig/network-scripts/ifcfg-eth%d.%d" % (
        "\r".join(ifcfg_eth_content_new), interfaceNO, vlanId))

    def restoreDeployment(self):
        self.delTGvlan(tg=self.tgs[0])
        self.step.genStep("Restore static ip on TG")
        # Restore tgb
        ifcfg_eth_content_new = []
        ifcfg_eth_content_new.append("TYPE=Ethernet")
        ifcfg_eth_content_new.append("DEVICE=eth2")
        ifcfg_eth_content_new.append("HWADDR=00:0c:29:e4:b2:2a")
        ifcfg_eth_content_new.append("BOOTPROTO=static")
        ifcfg_eth_content_new.append(("NETMASK=255.255.255.0"))
        ifcfg_eth_content_new.append(("IPADDR=" + lab_credentials.get('ip_1340')))
        ifcfg_eth_content_new.append("ONBOOT=yes")
        ifcfg_eth_content_new.append("IPV6INIT=no")
        #self.step.genInfo(ifcfg_eth_content_new)
        self.getTG_origiConfig(tg=self.tgs[1], interfaceNO=2, tgConfig=ifcfg_eth_content_new, getConfig=False)
        config_result = self.tgs[1]['tgsess'].execute("ifconfig eth2")
        self.step.genInfo(config_result)
        assert_true(self.tb_para['TG4_DPIP'] in config_result)

        ifcfg_eth_content_new = []
        ifcfg_eth_content_new.append("TYPE=Ethernet")
        ifcfg_eth_content_new.append("DEVICE=eth1")
        ifcfg_eth_content_new.append("HWADDR=00:0c:29:e4:b2:20")
        ifcfg_eth_content_new.append("BOOTPROTO=static")
        ifcfg_eth_content_new.append(("NETMASK=255.255.255.0"))
        ifcfg_eth_content_new.append(("IPADDR=" + lab_credentials.get('ip_1333')))
        ifcfg_eth_content_new.append("ONBOOT=yes")
        ifcfg_eth_content_new.append("IPV6INIT=no")
        self.getTG_origiConfig(tg=self.tgs[1], interfaceNO=1, tgConfig=ifcfg_eth_content_new, getConfig=False)
        config_result = self.tgs[1]['tgsess'].execute("ifconfig eth1")
        assert_true(self.tb_para['TG2_DPIP'] in config_result)
        self.step.genInfo(config_result)

        # Restore tga
        ifcfga_eth_content_new = []
        ifcfga_eth_content_new.append("TYPE=Ethernet")
        ifcfga_eth_content_new.append("DEVICE=eth1")
        ifcfga_eth_content_new.append("HWADDR=00:0c:29:25:72:7b")
        ifcfga_eth_content_new.append("BOOTPROTO=static")
        ifcfga_eth_content_new.append(("NETMASK=255.255.255.0"))
        ifcfga_eth_content_new.append(("IPADDR=" + lab_credentials.get('ip_1328')))
        ifcfga_eth_content_new.append("ONBOOT=yes")
        ifcfga_eth_content_new.append("IPV6INIT=no")
        self.getTG_origiConfig(tg=self.tgs[0], interfaceNO=1, tgConfig=ifcfga_eth_content_new, getConfig=False)

        self.tgs[0]['tgsess'].execute("reboot")
        self.step.genInfo("Wait 30s, reboot tga")
        time.sleep(30)
        self.tgs = createSpecificTgInfos(["tga", "tgb"])

        config_result = self.tgs[0]['tgsess'].execute("ifconfig eth1")
        assert_true(self.tb_para['TG1_DPIP'] in config_result)
        self.tgs[0]['tgsess'].execute(("ip route del default via " + lab_credentials.get('ip_0499') + " dev eth0"))
        self.tgs[1]['tgsess'].execute(("ip route del default via " + lab_credentials.get('ip_0499') + " dev eth0"))
        self.tgs[0]['tgsess'].execute("ip route add default via %s dev eth1" % self.tb_para["ecva-lan0-ip"])
        self.tgs[1]['tgsess'].execute("ip route add default via %s dev eth1" % self.tb_para["ecvb-lan0-ip"])
