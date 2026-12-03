import lab_credentials
import pytest
from api.common.apmgm_dependency import *
from api.common.temp_dependency import *
from testsuites.system.common.system_helpers import DhcpHelpers

pytestmark = [
    pytest.mark.systest_dhcp_6,
    pytest.mark.dhcp_relay_6,
    pytest.mark.test_max_servers_configurable_on_all_appliance_relay_interface
]
class TestOnehundredDhcpRelayTGB(SystemVxoaDhcpRelayTemp1, TestCase):
    """
    dhcp-relay_38:Verify the max number of DHCP servers configurable on all the DHCP Relay interfaces
    author: zdai
    """

    def init(self):
        self.interfaceNO = 0
        self.dhcpserver = [self.tgb_eth1]  # self.wm1_eth1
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

    def test_max_servers_configurable_on_all_appliance_relay_interface(self):
        self.systemVxoaDhcpRelayTemp1()

    def after(self):
        self.step.genStep("Verify the flows on ECVA and on ECVB and ECVD")
        # Verify that DHCP requests are classified as "BOOTP-DHCP" in the flows
        # with dhcp messages traversing through SP tunnels and as passthrough tunnel traffic
        self.step.genInfo("==========Wait 60s==========")
        time.sleep(60)
        self.verifyFlow1(self.ipresult[-1], self.dhcpserver[-1], port1=67, port2=68, sp=self.sps[0],appExp='Bootp-dhcp')
        self.verifyFlow1(self.dhcpserver[0], self.ipresult[0], port1=67, port2=68, sp=self.sps[0], appExp='Bootp-dhcp')
        self.step.genStep(
            "Verify that the DHCP flows does not affect the CPU usage or trigger memory leak on the appliance")
        self.verifyCPUusageAndmemoryleak(spsession=self.spsessions[0])

    def serverAdd(self):
        for i in range(5):
            if self.checkServerStatus(self.dhcpserver[0]):
                break
            else:
                self.configServer()

        self.dhcpserver = [self.wm1_eth1]  # self.wm1_eth1
        self.configServer()
        for i in range(5):
            if self.checkServerStatus(self.dhcpserver[0]):
                break
            else:
                self.configServer()

        self.howmuch = 20
        self.dhcpserver = [self.tgb_eth1, self.wm1_eth1, (lab_credentials.get('ip_1197')), (lab_credentials.get('ip_1199')), (lab_credentials.get('ip_1201')),
                           (lab_credentials.get('ip_1189')),
                           (lab_credentials.get('ip_1198')), (lab_credentials.get('ip_1195')), (lab_credentials.get('ip_1200')), (lab_credentials.get('ip_1193')), (lab_credentials.get('ip_1208')),
                           (lab_credentials.get('ip_1204')),
                           (lab_credentials.get('ip_1214')), (lab_credentials.get('ip_1210')), (lab_credentials.get('ip_1216')), (lab_credentials.get('ip_1215')), (lab_credentials.get('ip_1217')),
                           (lab_credentials.get('ip_1212')),
                           (lab_credentials.get('ip_1203')), (lab_credentials.get('ip_1203'))]  # 20 server at one relay

    def clientAdd(self):
        # Verify that DHCP Relay generates Self-Gen DHCP Discover messages to all the DHCP Servers configured and IP address assignment is successful based on shortest distance to Server and first offer received.
        self.dhcpserver = [self.wm1_eth1]