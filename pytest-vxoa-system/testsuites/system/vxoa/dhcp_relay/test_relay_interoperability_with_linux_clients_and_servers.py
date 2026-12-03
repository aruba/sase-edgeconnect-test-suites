import pytest
from api.common.apmgm_dependency import *
from api.common.temp_dependency import *
from testsuites.system.common.system_helpers import DhcpHelpers

pytestmark = [
    pytest.mark.systest_dhcp_6,
    pytest.mark.dhcp_relay_6,
    pytest.mark.test_relay_interoperability_with_linux_clients_and_servers
]
class TestOnehundredDhcpRelayTGB(SystemVxoaDhcpRelayTemp1, TestCase):
    """
    dhcp-relay_47:Verify DHCP Relay interoperability with Linux based DHCP clients and servers
    author: zdai
    """
    def init(self):
        self.interfaceNO = 0
        self.dhcpserver = [self.tgb_eth1]  #self.wm1_eth1
        self.tgInterface = 1
        self.dhcprelay = self.spsessions[0]
        self.dhcprelayip = self.sp1lan0
        self.dhcpclient = self.tgs[0]
        self.wanemnxthop = [self.sp1wan0, "eth1"]

    def test_relay_interoperability_with_linux_clients_and_servers(self):
        self.systemVxoaDhcpRelayTemp1()

    def after(self):
        self.step.genStep("Verify the flows on ECVA and on ECVB and ECVD")
        # Verify that DHCP requests are classified as "BOOTP-DHCP" in the flows
        # with dhcp messages traversing through SP tunnels and as passthrough tunnel traffic
        self.step.genInfo("==========Wait 60s==========")
        time.sleep(60)
        self.verifyFlow1(self.ipresult[-1], self.dhcpserver[-1], port1=67, port2=68, sp=self.sps[0], appExp='Bootp-dhcp')
        self.verifyFlow1(self.dhcpserver[0], self.ipresult[0], port1=67, port2=68, sp=self.sps[0], appExp='Bootp-dhcp')
        self.step.genStep(
            "Verify that the DHCP flows does not affect the CPU usage or trigger memory leak on the appliance")
        self.verifyCPUusageAndmemoryleak(spsession=self.spsessions[0])

    def serverAdd(self):
        for i in range(6):
            if self.checkServerStatus(self.dhcpserver[0]):
                break
            else:
                self.configServer()
                assert_true(i < 5)