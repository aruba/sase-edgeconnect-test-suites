import pytest
from api.common.apmgm_dependency import *
from api.common.temp_dependency import *

pytestmark = [
    pytest.mark.systemtest_dhcp,
    pytest.mark.dhcp_client,
    pytest.mark.test_dhcp_wan_interface_with_firewall_mode_allow_all
]
class TestDhcpClientWanInterfaceConfiguredWithFirewallModeAllowAll(SystemVxoaDhcpClientTemp, TestCase):
    """
    VXOA-49891:Verify DHCP Client functionality when WAN interface is configured with Firewall mode "Allow All"
    author: Roxanne
    """

    def init(self):
        self.security_mode = self.security_modes[0]
        self.security_text = self.security_mode_text[0]

    def test_dhcp_wan_interface_with_firewall_mode_allow_all(self):
        self.systemVxoaDhcpClientTemp()
