import pytest
from api.common.apmgm_dependency import *
from api.common.temp_dependency import *

pytestmark = [
    pytest.mark.systemtest_dhcp,
    pytest.mark.dhcp_client,
    pytest.mark.dhcp_client_compact_reg,
    pytest.mark.test_dhcp_configured_multiple_wan_vlan_sub_interfaces_configured_as_client,
    pytest.mark.skip()
]
class TestDhcpClientConfiguredMultipleWanVlanSubInterfacesConfiguredAsClient(SystemVxoaDhcpClientTemp, TestCase):
    """
    VXOA-49890:Verify the DHCP Client functionality when multiple WAN VLAN sub-interfaces are configured as DHCP Client
    author: Roxanne
    Verification below can be ignored, because in UI, appliance only allow single dhcp ip address on an interface
    "If the DHCP Servers configured in the network Offers IP address in the same network
    (WAN sub-interfaces gets Offer in the same network range),
    the DHCP IP address assignment on first requested interface (Ex: WAN0) should be successful
    and the IP address assignment on other sub-interfaces should fail due to network conflict."
    """
    def init(self):
        pass

    def test_dhcp_configured_multiple_wan_vlan_sub_interfaces_configured_as_client(self):
        self.configVlanSubInterfaces()
        self.configVlanOnWanem()
        self.setupDHCPServer(self.wanemsessions[0], self.vxa_wan0, self.vxa_wan0_vlan, self.vxb_wan0, self.vxb_wan0_vlan)
        self.writeDHCPLogOnServer(self.wanemsessions[0])
        self.step.genStep(
            "Enable DHCP for wan0 and wan0.120, and configure security mode: %s. on vxa" % self.security_text)
        self.enableDHCPWithSecurityMode(self.spsessions[0], self.sps[0], 'wan0', 120, self.security_mode)

        self.step.genStep(
            "Enable DHCP for wan0 and wan0.10, and configure security mode: %s. on vxb" % self.security_text)
        self.enableDHCPWithSecurityMode(self.spsessions[1], self.sps[1], 'wan0', 10, self.security_mode)

        time.sleep(60)

        self.verifyDHCPClientProcessIsStarted(self.spsessions[0], 'wan0', isStarted=True)
        self.verifyDHCPClientProcessIsStarted(self.spsessions[0], 'wan0.120', isStarted=True)
        self.verifyDHCPClientProcessIsStarted(self.spsessions[1], 'wan0', isStarted=True)
        self.verifyDHCPClientProcessIsStarted(self.spsessions[1], 'wan0.10', isStarted=True)

        self.step.genStep("Verify IP allocation")
        self.dhcp_vxa_wan0_ip = self.verifyIPAllocation(self.spsessions[0], 'wan0', self.vxa_wan0)
        self.dhcp_vxa_wan0_vlan_ip = self.verifyIPAllocation(self.spsessions[0], 'wan0.120', self.vxa_wan0_vlan)
        self.dhcp_vxb_wan0_ip = self.verifyIPAllocation(self.spsessions[1], 'wan0', self.vxb_wan0)
        self.dhcp_vxb_wan0_vlan_ip = self.verifyIPAllocation(self.spsessions[1], 'wan0.10', self.vxb_wan0_vlan)

        self.vxa_wan0_mac = self.getApplianceInterfaceMacAddress(self.spsessions[0], interface="wan0")
        self.vxb_wan0_mac = self.getApplianceInterfaceMacAddress(self.spsessions[1], interface="wan0")

        log = self.saveDHCPLogOnServer(self.wanemsessions[0])
        self.verifyDHCPStatusOnServer(self.dhcp_vxa_wan0_ip, self.vxa_wan0_mac, log)
        self.verifyDHCPStatusOnServer(self.dhcp_vxa_wan0_vlan_ip, self.vxa_wan0_mac, log)
        self.verifyDHCPStatusOnServer(self.dhcp_vxb_wan0_ip, self.vxb_wan0_mac, log)
        self.verifyDHCPStatusOnServer(self.dhcp_vxb_wan0_vlan_ip, self.vxb_wan0_mac, log)