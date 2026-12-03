import pytest
from api.common.apmgm_dependency import *
from api.common.temp_dependency import *

pytestmark = [
    pytest.mark.systemtest_dhcp,
    pytest.mark.dhcp_client,
    pytest.mark.dhcp_client_compact_reg,
    pytest.mark.test_dhcp_wan_interface_with_firewall_mode_stateful_snat
]
class TestDhcpClientWanInterfaceConfiguredWithFirewallModeStatefulSnat(SystemVxoaDhcpClientTemp, TestCase):
    """
    VXOA-49893:Verify DHCP Client functionality when WAN interface is configured with Firewall mode "Stateful + SNAT"
    author: Roxanne
    """

    def init(self):
        self.security_mode = self.security_modes[3]
        self.security_text = self.security_mode_text[3]

    def test_dhcp_wan_interface_with_firewall_mode_stateful_snat(self):
        self.systemVxoaDhcpClientTemp()