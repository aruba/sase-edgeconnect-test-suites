import pytest
from api.common.apmgm_dependency import *
from api.common.temp_dependency import *


pytestmark = [
    pytest.mark.systemtest_vxoa_zbf,
    pytest.mark.systemtest_vxoa_zbf_common,
    pytest.mark.test_zbf_non_bio_internet_flows_store_lan_to_wireless_lan
]
class TestZbfNonBioInternetFlowsStoreLanToWirelessLan(SystemVxoaZoneBasedFirewallTemp, TestCase):
    """
    VXOA-44454: Send Non BIO internet traffic from zone Store(LAN) to zone Wireless(LAN), verify traffic is sent as per the firewall policies.

    Allow for flows matched below criteria:
    Block All

    author: yizhang
    """

    def init(self):
        self.tgs_name = ['TG3', 'TG4']
        self.tunnelUpCount = 1
        self.intf_zone = {'lan0': self.zone_ids[0], 'lan1': self.zone_ids[1]} # Zone Store, Wireless
        self.ports += list(self.drive_data['ports_for_allow_all'])
        self.route_priority = '10'
        self.route_rx_action = 'None'
        self.route_tx_action = self.pt_tunnel
        self.security_action = 'Deny'
        self.security_reason = 'Implicit Policy'
        self.security_egress_zone = self.zones[1]
        self.security_ingress_zone = self.zones[0]
        self.pt_tunnel_local_ip = self.tb_params["evcb-lan1-ip"]

    def test_zbf_non_bio_internet_flows_store_lan_to_wireless_lan(self):
        self.systemVxoaZoneBasedFirewallNonBIOInternetFlowsTemp()
