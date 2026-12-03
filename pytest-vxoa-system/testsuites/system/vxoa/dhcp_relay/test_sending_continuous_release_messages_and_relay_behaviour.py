import lab_credentials
import pytest
from api.common.apmgm_dependency import *
from api.common.temp_dependency import *
from testsuites.system.common.system_helpers import DhcpHelpers

pytestmark = [
    pytest.mark.systest_dhcp_6,
    pytest.mark.dhcp_relay_6,
    pytest.mark.test_sending_continuous_release_messages_and_relay_behaviour
]
class TestOnehundredDhcpRelayTGB(SystemVxoaDhcpRelayTemp1, TestCase):
    """
    dhcp-relay_39:Verify sending continuous DHCP Release messages from the Client and verify the DHCP Relay behaviour
    author: zdai
    """

    def init(self):
        self.interfaceNO = 0
        self.dhcpserver = [self.tgb_eth1]  # self.tgd_eth1
        self.tgInterface = 1
        self.dhcprelay = self.spsessions[0]
        self.dhcprelayip = self.sp1lan0
        self.dhcpclient = self.tgs[0]
        self.wanemnxthop = [self.sp1wan0, "eth1"]
        self.howmuch = 20  # not include default  50/30:server configure fail, lost network mask in server conf
        self.vlanbegin = int(re.split(r'\.', self.sp1lan0)[1]) + 1  # 13
        self.severvlan = True
        self.relayvlan = True
        self.clientvlan = True

    def test_sending_continuous_release_messages_and_relay_behaviour(self):
        self.systemVxoaDhcpRelayTemp1()

    def serverAdd(self):
        for i in range(6):
            if self.checkServerStatus(self.dhcpserver[0]):
                break
            else:
                self.configServer()
                assert_true(i < 5)

        self.howmuch = 20
        self.dhcpserver = [self.tgb_eth1, self.wm1_eth1, (lab_credentials.get('ip_1197')), (lab_credentials.get('ip_1199')), (lab_credentials.get('ip_1201')),
                           (lab_credentials.get('ip_1189')),
                           (lab_credentials.get('ip_1198')), (lab_credentials.get('ip_1195')), (lab_credentials.get('ip_1200')), (lab_credentials.get('ip_1193')), (lab_credentials.get('ip_1208')),
                           (lab_credentials.get('ip_1204')),
                           (lab_credentials.get('ip_1214')), (lab_credentials.get('ip_1210')), (lab_credentials.get('ip_1216')), self.tgd_eth1, (lab_credentials.get('ip_1217')),
                           (lab_credentials.get('ip_1212')),
                           (lab_credentials.get('ip_1203')), (lab_credentials.get('ip_1203'))]

    def clientAdd(self):
        # Verify that DHCP Relay generates Self-Gen DHCP Discover messages to all the DHCP Servers configured and IP address assignment is successful based on shortest distance to Server and first offer received.
        self.dhcpserver = [self.tgb_eth1]

    def after(self):
        self.step.genStep("Verify the flows on ECVA and on ECVB and ECVD")
        # Verify that DHCP requests are classified as "BOOTP-DHCP" in the flows
        # with dhcp messages traversing through SP tunnels and as passthrough tunnel traffic
        self.step.genInfo("==========Wait 60s==========")
        time.sleep(60)
        for clientIp in self.ipresult:
            self.verifyFlow1(self.dhcpserver[0], clientIp, port1=67, port2=68, sp=self.sps[0], appExp='Bootp-dhcp')
        # self.verifyFlow1(self.ipresult[-1], self.dhcpserver[-1], port1=67, port2=68, sp=self.sps[0],appExp='Bootp-dhcp')
        # self.verifyFlow1(self.dhcpserver[0], self.ipresult[0], port1=67, port2=68, sp=self.sps[0], appExp='Bootp-dhcp')
        self.step.genStep(
            "Verify that the DHCP flows does not affect the CPU usage or trigger memory leak on the appliance")
        self.verifyCPUusageAndmemoryleak(spsession=self.spsessions[0])
        for clientIp in self.ipresult:
            self.verifyFlow1(self.dhcpserver[0], clientIp, port1=67, port2=68, sp=self.sps[0], appExp='Bootp-dhcp')

        self.step.genStep("Change server to TGD, verify ip renew successfully")
        self.stopDHCPServer(self.tgs[1]['tgsess'])
        self.dhcpserver = [self.tgd_eth1]
        self.configServer()
        for i in range(6):
            if self.checkServerStatus(self.dhcpserver[0]):
                break
            else:
                self.configServer()
                assert_true(i < 5)

        self.step.genInfo("==========Wait %s==========" % self.lease_time)
        time.sleep(self.lease_time)
        if self.clientvlan:
            ave = int((self.howmuch + 1) / len(self.dhcpserver)) + 1
            self.ipresult = self.getAllIPonTG(tgsession=self.dhcpclient, vlanNetwork=self.vlanbegin)
            self.step.genInfo("Get vlan ip from tga:%s" % self.ipresult)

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
        self.reclassifyFlows()
        for clientIp in self.ipresult:
            self.verifyFlow1(self.dhcpserver[0], clientIp, port1=67, port2=68, sp=self.sps[0], appExp='Bootp-dhcp')