import pytest
from api.common.apmgm_dependency import *
from api.common.temp_dependency import *
from testsuites.system.common.system_helpers import DhcpHelpers

pytestmark = [
    pytest.mark.systest_dhcp_6,
    pytest.mark.dhcp_relay_6,
    pytest.mark.test_modify_server_verify_relay_functionality_vice_versa
]
class TestDhcpRelayViceVersa(SystemVxoaDhcpRelayTemp1, TestCase):
    """
    dhcp-relay_23:Modifying DHCP Server and verification of DHCP Relay functionality and vice versa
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
        self.howmuch = 6  # Cannot add VLAN because maximum 20 reached on the system
        self.vlanbegin = int(re.split(r'\.', self.sp1lan0)[1]) + 1  # 13
        self.severvlan = True
        self.relayvlan = True
        self.clientvlan = True

    def test_modify_server_verify_relay_functionality_vice_versa(self):
        self.systemVxoaDhcpRelayTemp1()
        """
        self.step.genStep("From DHCP Clients of tga initiate DHCP requests to DUT (ECVA)")
        tgInterface = 1
        self.verifyAssignment(tgsession=self.tgs[0], server=self.dhcprelayip, dhcprelayip=self.dhcprelayip, tgInterface=tgInterface)
        for i, server in enumerate(self.dhcpserver):
            vlan2 = self.vlanbegin + (i * self.ave)
            serversession = self.dhcpserver[i]
            j = 0
            vlanNetwork = vlan2
            if j < self.ave:
                tgInterface = "1.%s" % vlanNetwork
                vlanrelayip = self.dhcprelayip.replace("%s.%s.%s" % (re.split(r'\.', self.dhcprelayip)[0],
                                                                     re.split(r'\.', self.dhcprelayip)[1],
                                                                     re.split(r'\.', self.dhcprelayip)[2]),
                                                       "%s.%s.%s" % (re.split(r'\.', self.dhcprelayip)[0],
                                                                     vlanNetwork,
                                                                     re.split(r'\.', self.dhcprelayip)[2]))
                self.verifyAssignment(tgsession=self.tgs[0], server=serversession, dhcprelayip=vlanrelayip,
                                      tgInterface=tgInterface)
                j = j + 1
                vlanNetwork = vlanNetwork + 1
        """
        self.step.genStep("Verify the flows on ECVA and on ECVB and ECVD")
        # Verify that DHCP requests are classified as "BOOTP-DHCP" in the flows
        # with dhcp messages traversing through SP tunnels and as passthrough tunnel traffic
        self.step.genInfo("==========Wait 60s==========")
        time.sleep(60)
        self.verifyFlow1(self.ipresult[-1], self.dhcpserver[-1], port1=67, port2=68, sp=self.sps[0], appExp='Bootp-dhcp')
        # No flow from eth1(client) to lan0(server) ???????????????????????
        # self.verifyFlow1(self.sp1lan0, ipresult[0], port1=67, port2=68, sp=self.sps[0], appExp='Bootp-dhcp')
        self.verifyFlow1(self.dhcpserver[0], self.ipresult[1], port1=67, port2=68, sp=self.sps[1], appExp='Bootp-dhcp')
        self.verifyFlow1(self.dhcpserver[0], self.ipresult[2], port1=67, port2=68, sp=self.sps[1], appExp='Bootp-dhcp')
        self.verifyFlow1(self.dhcpserver[-1], self.ipresult[-2], port1=67, port2=68, sp=self.sps[3], appExp='Bootp-dhcp')
        self.verifyFlow1(self.ipresult[-1], self.dhcpserver[-1], port1=67, port2=68, sp=self.sps[3], appExp='Bootp-dhcp')

        self.step.genStep("Modify the DHCP Server configuration and verify the DHCP Server/Relay process.")
        # Modified server
        old_eth1 = self.ipresult[0]
        subneta = '.'.join(re.split(r'\.', self.dhcprelayip)[0:3])
        self.setupDHCPServerSP(self.interfaceNO, subinterfaceNO=0, serversubnet="%s.0/24" % subneta,
                               startip="%s.240" % subneta,
                               endip="%s.250" % subneta, servergw=[self.dhcprelayip], session=self.sps[0])
        # Modified relay
        self.subinterfaceNO = 0
        self.dhcpserver = [self.tgb_eth1]
        for i in range(self.howmuch):
            self.subinterfaceNO += 1
            self.setupDHCPRelay(self.interfaceNO, self.subinterfaceNO, self.dhcpserver, self.policy[0], enabled=True,
                                session=self.sps[0])

        self.verifyDHCPRelayConfigurationByCLI(session=self.spsessions[0])
        self.configvlanServer()
        res = self.dhcpclient['tgsess'].execute("service network restart")
        self.step.genInfo("service network restart output :%s" % res)

        self.ipresult = self.getAllIPonTG(tgsession=self.dhcpclient, vlanNetwork=self.vlanbegin)
        self.step.genInfo("Get new vlan ip from tga:%s" % self.ipresult)
        new_eth1 = self.ipresult[0]
        assert_true(239 < int(re.split(r'\.', new_eth1)[3]) < 251)
        assert_true(old_eth1 != new_eth1)

        tgInterface = 1
        self.verifyAssignment(tgsession=self.tgs[0], server=self.dhcprelayip, dhcprelayip=self.dhcprelayip, tgInterface=tgInterface)
        for i, server in enumerate(self.dhcpserver):
            vlan2 = self.vlanbegin + (i * self.ave)
            serversession = self.dhcpserver[i]
            j = 0
            vlanNetwork = vlan2
            if j < self.ave:
                tgInterface = "1.%s" % vlanNetwork
                vlanrelayip = self.dhcprelayip.replace("%s.%s.%s" % (re.split(r'\.', self.dhcprelayip)[0],
                                                                     re.split(r'\.', self.dhcprelayip)[1],
                                                                     re.split(r'\.', self.dhcprelayip)[2]),
                                                       "%s.%s.%s" % (re.split(r'\.', self.dhcprelayip)[0],
                                                                     vlanNetwork,
                                                                     re.split(r'\.', self.dhcprelayip)[2]))
                self.verifyAssignment(tgsession=self.tgs[0], server=serversession, dhcprelayip=vlanrelayip,
                                      tgInterface=tgInterface)
                j = j + 1
                vlanNetwork = vlanNetwork + 1

        self.step.genStep("Verify that the DHCP flows does not affect the CPU usage or trigger memory leak on the appliance")
        self.verifyCPUusageAndmemoryleak(spsession=self.spsessions[0])

    """
    def __enableDHCPInterface(self, tg=None, interfaceNO=1, vlanId=99):
        self.enableDHCPInterface(tg, interfaceNO, vlanId)

    def restoreDeployment(self):
        self.restoreTgVlan()
    """
