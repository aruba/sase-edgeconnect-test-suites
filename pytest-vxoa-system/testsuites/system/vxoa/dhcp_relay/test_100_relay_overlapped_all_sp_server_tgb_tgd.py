import pytest
from api.common.apmgm_dependency import *
from api.common.temp_dependency import *
from testsuites.system.common.system_helpers import DhcpHelpers

pytestmark = [
    pytest.mark.systest_dhcp_6,
    pytest.mark.dhcp_relay_6,
    pytest.mark.test_100_relay_overlapped_all_sp_server_tgb_tgd
]
class TestOnehundredDhcpRelayTGB(SystemVxoaDhcpRelayTemp1,SystemVxoaTemp,TestCase):
    """
    dhcp-relay_36:With overlapped DHCP Servers configured on DHCP Relay of LAN interface, verify the IP address assignments on LAN clients
    author: zdai
    """

    def init(self):
        self.interfaceNO = 0
        self.dhcpserver = [self.tgb_eth1, self.tgd_eth1]
        self.tgInterface = 1
        self.dhcprelay = self.spsessions[0]
        self.dhcprelayip = self.sp1lan0
        self.dhcpclient = self.tgs[0]
        self.wanemnxthop = [self.sp1wan0, "eth1"]
        self.howmuch = 20  # Cannot add VLAN because maximum 20 reached on the system
        self.vlanbegin = int(re.split(r'\.', self.sp1lan0)[1]) + 1  # 13
        self.severvlan = True
        self.relayvlan = True
        self.clientvlan = True
        self.create_label(type="wan", name="MPLS")
        self.create_label(type="wan", name="Internet")

    def test_100_relay_overlapped_all_sp_server_tgb_tgd(self):
        # self.retoreTGConfig()
        # self.restoreDHCPConfiguration()
        self.systemVxoaDhcpRelayTemp1()

        self.step.genStep("Verify the flows on ECVA and on ECVB and ECVD")
        # Verify that DHCP requests are classified as "BOOTP-DHCP" in the flows
        # with dhcp messages traversing through SP tunnels and as passthrough tunnel traffic
        self.step.genInfo("==========Wait 60s==========")
        time.sleep(60)
        self.verifyFlow1(self.ipresult[-1], self.dhcpserver[-1], port1=67, port2=68, sp=self.sps[0],
                         appExp='Bootp-dhcp')
        self.verifyFlow1(self.dhcpserver[0], self.ipresult[0], port1=67, port2=68, sp=self.sps[0], appExp='Bootp-dhcp')
        self.verifyFlow1(self.dhcpserver[0], self.ipresult[0], port1=67, port2=68, sp=self.sps[1], appExp='Bootp-dhcp')
        self.verifyFlow1(self.ipresult[-1], self.dhcpserver[-1], port1=68, port2=67, sp=self.sps[3], appExp='Bootp-dhcp')

        self.step.genStep(
            "Repeat the tests by configuring DHCP Relays servers pointing to DHCP Server on WANEM")
        self.stopDHCPServer(self.wanemsession)
        self.stopDHCPServer(self.tgs[1]['tgsess'])
        self.stopDHCPServer(self.tgs[3]['tgsess'])
        # Config server on wanem
        self.dhcpserver = [self.wm1_eth1]
        self.configServer()
        time.sleep(60)
        for i in range(6):
            if self.checkServerStatus(self.dhcpserver[0]):
                break
            else:
                self.configServer()
                time.sleep(20)
                assert_true(i < 5)

        # Modified relay's server
        self.subinterfaceNO = 0
        self.relayvlan = True
        self.configRelay()
        self.verifyDHCPRelayConfigurationByCLI(session=self.spsessions[0])
        self.dhcpclient['tgsess'].execute("service network restart", timeout=180)
        self.tgs = createSpecificTgInfos(["offshore6-tga1", "offshore6-tgb1", "offshore6-tgc1", "offshore6-tgd1"],
                                         params_match_rule='full')

        self.step.genStep("Verify IP address assignment is successful")
        # Verify eth1
        tgInterface = 1
        self.verifyAssignment(tgsession=self.dhcpclient, server=self.dhcpserver[0], dhcprelayip=self.dhcprelayip, tgInterface=tgInterface)
        # Verify vlan
        ave = int((self.howmuch + 1) / len(self.dhcpserver)) + 1
        for i, server in enumerate(self.dhcpserver):
            vlan2 = self.vlanbegin + (i * ave)
            serversession = self.dhcpserver[i]
            j = 0
            vlanNetwork = vlan2
            if j < ave:
                tgInterface = "1.%s" % vlanNetwork
                vlanrelayip = self.dhcprelayip.replace("10.%s.164" % re.split(r'\.', self.dhcprelayip)[1],
                                                       "10.%s.164" % vlanNetwork)
                self.verifyAssignment(tgsession=self.tgs[0], server=serversession, dhcprelayip=vlanrelayip,
                                      tgInterface=tgInterface)
                j = j + 1
                vlanNetwork = vlanNetwork + 1
        self.step.genStep(
            "Verify that the DHCP flows does not affect the CPU usage or trigger memory leak on the appliance")
        self.verifyCPUusageAndmemoryleak(spsession=self.spsessions[0])