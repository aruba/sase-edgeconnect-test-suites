import pytest
from api.common.apmgm_dependency import *
from api.common.temp_dependency import *


pytestmark = [
    pytest.mark.systemtest_vxoa_zbf,
    pytest.mark.systemtest_vxoa_zbf_common,
    pytest.mark.test_zbf_non_bio_internet_flows_corporate_lan_to_breakout_wan
]
class TestZbfNonBioInternetFlowsCorporateLanToBreakoutWan(SystemVxoaZoneBasedFirewallTemp, TestCase):
    """
    VXOA-44468: Send Non BIO internet traffic from zone Corporate(LAN) to zone Breakout(WAN), verify traffic is sent as per the firewall policies.

    Allow for flows matched below criteria:
    Allow All

    author: yizhang
    """

    def init(self):
        self.tgs_name = ['TG3', 'TG1']
        self.tunnelUpCount = 1
        self.intf_zone = {'lan0': self.zone_ids[2], 'wan0': self.zone_ids[5]} # Zone Corporate, Breakout
        self.ports += list(self.drive_data['ports_for_allow_all'])
        self.route_priority = '10'
        self.route_rx_action = self.pt_tunnel
        self.route_tx_action = self.pt_tunnel
        self.security_priority = '10'
        self.security_map = '%s to %s (%s_%s)' % (self.zones[2], self.zones[5], self.zone_ids[2], self.zone_ids[5])
        self.security_action = 'Allow'
        self.security_reason = 'Policy'
        self.passthroughinclude = False

    def test_zbf_non_bio_internet_flows_corporate_lan_to_breakout_wan(self):
        self.systemVxoaZoneBasedFirewallNonBIOInternetFlowsTemp()
