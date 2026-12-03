import pytest
from api.common.apmgm_dependency import *
from api.common.temp_dependency import *


pytestmark = [
    pytest.mark.systemtest_vxoa_zbf,
    pytest.mark.systemtest_vxoa_zbf_common,
    pytest.mark.test_zbf_non_bio_internet_flows_breakout_wan_to_corporate_lan
]
class TestZbfBioInternetFlowsBreakoutWanToCorporateLan(SystemVxoaZoneBasedFirewallTemp, TestCase):
    """
    VXOA-44469: Send Non BIO internet traffic from zone Breakout(WAN) to zone Corporate(LAN), verify traffic is sent as per the firewall policies.

    Allow for flows matched below criteria:
    Allow All

    author: yizhang
    """

    def init(self):
        self.tgs_name = ['TG1', 'TG3']
        self.intf_zone = {'lan0': self.zone_ids[2], 'wan0': self.zone_ids[5]} # Zone Corporate, Breakout
        self.ports += list(self.drive_data['ports_for_allow_all'])
        self.tunnelUpCount = 1
        self.route_priority = '10'
        self.route_rx_action = self.pt_tunnel
        self.route_tx_action = self.pt_tunnel
        self.security_priority = '10'
        self.security_map = '%s to %s (%s_%s)' % (self.zones[5], self.zones[2], self.zone_ids[5], self.zone_ids[2])
        self.security_action = 'Allow'
        self.security_reason = 'Policy'

    def test_zbf_non_bio_internet_flows_breakout_wan_to_corporate_lan(self):
        self.systemVxoaZoneBasedFirewallNonBIOInternetFlowsTemp()
