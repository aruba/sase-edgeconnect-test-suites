import pytest
from api.common.apmgm_dependency import *
from api.common.temp_dependency import *


pytestmark = [
    pytest.mark.systemtest_vxoa_zbf,
    pytest.mark.systemtest_vxoa_zbf_common,
    pytest.mark.test_zbf_non_bio_internet_flows_corporate_lan_to_store_lan
]
class TestZbfBioInternetFlowsCorporateLanToStoreLan(SystemVxoaZoneBasedFirewallTemp, TestCase):
    """
    VXOA-44461: Send Non BIO internet traffic from zone Corporate(LAN) to zone Store(LAN), verify traffic is sent as per the firewall policies.

    Allow for flows matched below criteria:
    Allow All

    author: yizhang
    """

    def init(self):
        self.tgs_name = ['TG4', 'TG3']
        self.tunnelUpCount = 1
        self.intf_zone = {'lan0': self.zone_ids[0], 'lan1': self.zone_ids[2]} # Zone Store, Corporate
        self.ports += list(self.drive_data['ports_store_to_corporate'])
        self.route_priority = '10'
        self.route_rx_action = self.pt_tunnel
        self.route_tx_action = self.pt_tunnel
        self.security_priority = '10'
        self.security_map = '%s to %s (%s_%s)' % (self.zones[2], self.zones[0], self.zone_ids[2], self.zone_ids[0])
        self.security_action = 'Allow'
        self.security_reason = 'Policy'
        self.pt_tunnel_local_ip = self.tb_params["evcb-lan0-ip"]

    def test_zbf_non_bio_internet_flows_corporate_lan_to_store_lan(self):
        self.systemVxoaZoneBasedFirewallNonBIOInternetFlowsTemp()