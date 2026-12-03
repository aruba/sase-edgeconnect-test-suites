import pytest
from api.common.apmgm_dependency import *
from api.common.temp_dependency import *
from testsuites.system.common.system_helpers import DhcpHelpers

pytestmark = [
    pytest.mark.systest_dhcp_6,
    pytest.mark.dhcp_relay_6,
    pytest.mark.test_verify_relay_with_dhcp_servers_configured_across_interfaces_2tg
]
class TestDhcpRelayConfigTwoTG(SystemVxoaDhcpRelayTemp1, TestCase):
    """
    dhcp-relay_20:Verification of DHCP Relay feature with DHCP Servers are configured across the tunnel interfaces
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
        self.howmuch = 6  #not include default
        self.vlanbegin = int(re.split(r'\.', self.sp1lan0)[1])+1  # 13
        self.severvlan = True
        self.relayvlan = True
        self.clientvlan = True

    def test_verify_relay_with_dhcp_servers_configured_across_interfaces_2tg(self):
        self.systemVxoaDhcpRelayTemp1()

    def after(self):
        self.step.genStep("2.Verify the flows on ECVA and on ECVB and ECVD")
        # Verify that DHCP requests are classified as "BOOTP-DHCP" in the flows
        # with dhcp messages traversing through SP tunnels and as passthrough tunnel traffic
        self.step.genInfo("==========Wait 60s==========")
        time.sleep(60)
        self.verifyFlow1(self.ipresult[-1], self.dhcpserver[-1], port1=67, port2=68, sp=self.sps[0],
                         appExp='Bootp-dhcp')
        self.verifyFlow1(self.dhcpserver[0], self.ipresult[0], port1=67, port2=68, sp=self.sps[0],
                         appExp='Bootp-dhcp')
        self.verifyFlow1(self.dhcpserver[0], self.ipresult[0], port1=67, port2=68, sp=self.sps[1],
                         appExp='Bootp-dhcp')
        self.verifyFlow1(self.ipresult[-1], self.dhcpserver[-1], port1=67, port2=68, sp=self.sps[3],
                         appExp='Bootp-dhcp')
        self.step.genStep("3.Initiate a release/renew from all the clients")
        # Verify that DHCP release/renew messages generated from the clients are relayed to the Servers by appliance and renewal is successful.
        # no release message sent to server
        self.step.genStep(
            "4.Verify that the DHCP flows does not affect the CPU usage or trigger memory leak on the appliance")
        # Since the BOOTP packets are flooded from the appliance, there should not be any memory leak or high CPU spike seen
        self.verifyCPUusageAndmemoryleak(spsession=self.spsessions[0])