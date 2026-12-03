import pytest
from api.common.apmgm_dependency import *
from api.common.temp_dependency import *
from testsuites.system.common.system_helpers import DhcpHelpers
import re

pytestmark = [
    pytest.mark.systest_dhcp_6,
    pytest.mark.dhcp_relay_6,
    pytest.mark.test_verify_Relay_agent_IPaddress_in_the_giaddr_option_inDHCP_requests_fromAppliance,
    pytest.mark.skip()
]
class TestDhcpRelayRequestFromAppliance(SystemVxoaDhcpRelayTemp1,DhcpHelpers, TestCase):
    """
    dhcp-relay_06:Verification of Relay agent IP address in the "giaddr" option in the DHCP requests sent from the appliance
    author: zdai
    """
    def init(self):
        self.interfaceNO = 0  # appliance relay
        self.tgInterface = 1
        self.dhcpserver = [self.wm1_eth2]
        self.dhcprelayip = self.sp2lan0
        self.lease_time = 100

    def test_verify_Relay_agent_IPaddress_in_the_giaddr_option_inDHCP_requests_fromAppliance(self):
        self.setupDHCPRelay(self.interfaceNO, self.subinterfaceNO, self.dhcpserver, self.policy[0])
        self.verifyDHCPRelayConfigurationByCLI()
        self.configDHCPserveronwanem2(configFromIp=self.tgb_eth1, configRouter=self.dhcprelayip,
                                      wanemsession=self.wanemsession, wanemnetw=self.dhcpserver[0])
        self.verifyDHCPpackage(session=self.spsessions[1], tg=self.tgs[1], interfaceNO=self.tgInterface, sessioninterface="lan0")

        tgConfig = []
        self.step.genStep("Get tgb MAC address.")
        ifcfg_eth_content = self.tgs[1]['tgsess'].execute("cat /etc/sysconfig/network-scripts/ifcfg-eth%s" % self.tgInterface)
        #self.step.genInfo(ifcfg_eth_content)
        for line in ifcfg_eth_content.splitlines():
            if "HWADDR=" in line.upper():
                line = re.findall(r'HWADDR=(.*)', line)
                tgConfig.append(line)
        self.step.genInfo(str(tgConfig[0][0]))

        self.step.genStep("Initiate DHCP Discover request")
        self.tgs[1]['tgsess'].execute('cd dhtest-master')
        response = self.tgs[1]['tgsess'].execute('./dhtest -m %s -i eth%s -V' % (str(tgConfig[0][0]), self.tgInterface))
        assert_true(("DHCP Relay agent IP - %s" % self.dhcprelayip) in response)
        assert_true("DHCP offer received" in response)

        self.step.genStep("Verify 'bootp' flow")
        self.step.genInfo("==========Wait 60s==========")
        time.sleep(60)
        tgb_eth1Ip = self.getInterfaceIp(interfaceName="eth1", session=self.tgs[1]['tgsess'])
        self.verifyFlow1(tgb_eth1Ip, self.dhcpserver[0], port1=67, port2=68, sp=self.sps[1], appExp='Bootp-dhcp')

        self.step.genStep("Verify that DHCP Relay behaviour")
        self.tgs[1]['tgsess'].execute('cd dhtest-master')
        response = self.tgs[1]['tgsess'].execute('./dhtest -m %s -i eth%s -T 20 -g %s -V' % (str(tgConfig[0][0]), self.tgInterface, self.dhcprelayip))
        time.sleep(20)
        # Verify that DHCP Relay drops the packet if the 'giaddr' is prefilled with any IP address.
        assert_true("DHCP discover sent" in response)
        assert_true("DHCP offer received" not in response)
        self.tgs[1]['tgsess'].execute("killall dhtest")

        self.step.genStep("Repeat the test with DHCP Server address 10.20.1.(tga-eth1) connected to LAN0 of 'ECVA' reachable via tunnel interface")
        self.beforeRepeatOnTga()

        self.step.genInfo("Config DHCP Server on tga.")
        self.dhcpserver = [self.tga_eth1]
        self.setupDHCPRelay(self.interfaceNO, self.subinterfaceNO, self.dhcpserver, self.policy[0])
        self.verifyDHCPRelayConfigurationByCLI(session=self.spsessions[1])
        self.configDHCPserveronwanem2(configFromIp=self.dhcprelayip,
                                      configRouter=self.dhcprelayip,
                                      wanemsession=self.tgs[0]['tgsess'], wanemnetw=self.dhcpserver[0])
        self.configDHCPclient(tg=self.tgs[1], interfaceNO=self.tgInterface)
        # self.verifyDHCPpackage(session=self.spsessions[1], tg=self.tgs[1], interfaceNO=self.tgInterface, sessioninterface="lan0")
        self.step.genStep("Initiate DHCP Discover request")
        self.tgs[1]['tgsess'].execute('cd dhtest-master')
        response = self.tgs[1]['tgsess'].execute('./dhtest -m %s -i eth%s -V' % (str(tgConfig[0][0]), self.tgInterface))
        assert_true("DHCP offer received" in response)
        assert_true(("DHCP server  - %s" % str(self.dhcpserver[0])) in response)
        assert_true(("DHCP Relay agent IP - %s" % self.dhcprelayip) in response)
        assert_true(("Router/gateway - %s" % self.dhcprelayip)in response)

        self.step.genStep("Verify 'bootp' flow")
        self.step.genInfo("==========Wait 60s==========")
        time.sleep(60)
        tgb_eth1Ip = self.getInterfaceIp(interfaceName="eth1", session=self.tgs[1]['tgsess'])
        self.verifyFlow1(tgb_eth1Ip, self.dhcpserver[0], port1=67, port2=68, sp=self.sps[1], appExp='Bootp-dhcp')

        self.step.genStep("Verify that DHCP Relay behaviour")
        self.tgs[1]['tgsess'].execute('cd dhtest-master')
        response = self.tgs[1]['tgsess'].execute(
            './dhtest -m %s -i eth%s -T 20 -g %s -V' % (str(tgConfig[0][0]), self.tgInterface, self.dhcprelayip))
        time.sleep(20)
        # Verify that DHCP Relay drops the packet if the 'giaddr' is prefilled with any IP address.
        assert_true("DHCP discover sent" in response)
        assert_true("DHCP offer received" not in response)

    def verifyDHCPpackage(self, session, tg, interfaceNO, sessioninterface):
        applianceCliToShell(session)
        session.execute("tcpdump -i %s -s 0 -w ~/111target.cap -c 10 udp and port 67 and port 68 &" % sessioninterface)
        self.configDHCPclient(tg, interfaceNO)
        session.execute("killall tcpdump")
        session.execute("cd ~")
        session.execute("ls")
        messResult = session.execute("tcpdump -r 111target.cap -vvv")
        assert_true(self.discoverTag in messResult)
        assert_true(self.offerTag in messResult)
        assert_true(self.requesTag in messResult)
        assert_true(self.ackTag in messResult)
        applianceShellToCli(session)

        self.step.genStep("Verify that DHCP Relay functionality")
        tmp3 = self.dividePackage(messResult)
        # DHCP discover message from tgd with 'relay agent IP' set to 0.0.0.0 is received
        # DHCP Server sends Offer message, DHCP Relay agent re-sends the message with 'giaddr' filled with LAN0 IP address.
        for aaa in tmp3:
            if self.discoverTag in aaa:
                assert_true("0.0.0.0.bootpc >" in aaa)
            elif self.offerTag in aaa:
                assert_true("%s.bootps >" % self.dhcprelayip in aaa)
                if self.beyond830:
                    assert_true("Gateway-IP %s" % self.dhcprelayip in aaa)
                else:
                    assert_true("Gateway IP: %s" % self.dhcprelayip in aaa)
            elif self.ackTag in aaa:
                if self.beyond830:
                    assert_true("Gateway-IP %s" % self.dhcprelayip in aaa)
                    assert_true("Server-ID Option 54, length 4: %s" % self.dhcpserver[0] in aaa)
                else:
                    assert_true("Gateway IP: %s" % self.dhcprelayip in aaa)
                    assert_true("SID:%s" % self.dhcpserver[0] in aaa)

    def restoreDeployment(self):
        pass
