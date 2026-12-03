import pytest
from api.common.apmgm_dependency import *
from api.common.temp_dependency import *

pytestmark = [
    pytest.mark.systemtest_dhcp,
    pytest.mark.dhcp_client,
    pytest.mark.test_dhcp_wan_interface_with_firewall_mode_harden
]
class TestDhcpClientWanInterfaceConfiguredWithFirewallModeHarden(SystemVxoaDhcpClientTemp, TestCase):
    """
    VXOA-49894:Verify DHCP Client functionality when WAN interface is configured with Firewall mode "Harden"
    author: Roxanne
    """

    def init(self):
        self.security_mode = self.security_modes[1]
        self.security_text = self.security_mode_text[1]

    def test_dhcp_wan_interface_with_firewall_mode_harden(self):
        self.systemVxoaDhcpClientTemp()
