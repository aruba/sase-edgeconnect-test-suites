import pytest
from api.common.apmgm_dependency import *
from api.common.temp_dependency import *


pytestmark = [
    pytest.mark.systemtest_vxoa_zbf,
    pytest.mark.systemtest_vxoa_zbf_common,
    pytest.mark.test_zbf_non_bio_internet_flows_store_lan_to_corporate_lan
]
class TestZbfBioInternetFlowsStoreLanToCorporateLan(SystemVxoaZoneBasedFirewallTemp, TestCase):
    """
    VXOA-44459: Send Non BIO internet traffic from zone Store(LAN) to zone Corporate(LAN), verify traffic is sent as per the firewall policies.

    Allow for flows matched below criteria(acl_store_to_corporate):
    Port: 80
    Port: 21
    Port: 443
    Protocol icmp

    author: yizhang
    """

    def init(self):
        self.tgs_name = ['TG3', 'TG4']
        self.tunnelUpCount = 1
        self.intf_zone = {'lan0': self.zone_ids[0], 'lan1': self.zone_ids[2]} # Zone Store, Corporate
        self.ports += list(self.drive_data['ports_store_to_corporate'])
        self.route_priority = '10'
        self.route_rx_action = self.pt_tunnel
        self.route_tx_action = self.pt_tunnel
        self.security_priority = '10'
        self.security_map = '%s to %s (%s_%s)' % (self.zones[0], self.zones[2], self.zone_ids[0], self.zone_ids[2])
        self.security_action = 'Allow'
        self.security_reason = 'Policy'
        self.pt_tunnel_local_ip = self.tb_params["evcb-lan1-ip"]
        self.passthroughinclude = False

    def test_zbf_non_bio_internet_flows_store_lan_to_corporate_lan(self):
        self.step.genStep("Positive test: test flows match the allow criteria, verify the flows are allowed.")
        self.systemVxoaZoneBasedFirewallNonBIOInternetFlowsTemp()

        self.step.genStep("Negative test: test flows not match the allow criteria, verify the flows are denied.")
        self.ports = self.drive_data['ports_for_negative']
        self.route_tx_action = self.pt_tunnel
        self.route_rx_action = "None"
        self.security_priority = 'default'
        self.security_action = 'Deny'
        self.systemVxoaZoneBasedFirewallNonBIOInternetFlowsTemp()