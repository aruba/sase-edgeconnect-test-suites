import pytest
from api.common.apmgm_dependency import *
from api.common.temp_dependency import *


pytestmark = [
    pytest.mark.systemtest_vxoa_zbf,
    pytest.mark.systemtest_vxoa_zbf_common,
    pytest.mark.test_zbf_bio_internet_flows_breakout_wan_to_corporate_lan
]
class TestZbfBioInternetFlowsBreakoutWanToCorporateLan(SystemVxoaZoneBasedFirewallTemp, TestCase):
    """
    VXOA-44373: Send BIO internet traffic from zone Breakout(WAN) to zone Corporate(LAN), verify traffic is sent as per the firewall policies.

    Allow for flows matched below criteria:
    Allow All

    author: yizhang
    """

    def init(self):
        self.tgs_name = ['TG1', 'TG3']
        self.intf_zone = {'lan0': self.zone_ids[2], 'wan0': self.zone_ids[5]} # Zone Corporate, Breakout
        self.ports += list(self.drive_data['ports_for_allow_all'])
        self.tunnelUpCount = 6
        self.apply_overlays = {self.overlays[0]: None}  # Overlay Business
        self.route_priority = '20000'
        self.route_rx_action = 'Passthrough_%s_%s' % (self.labels[2], self.overlays[0])
        self.route_tx_action = 'Passthrough_%s_%s' % (self.labels[2], self.overlays[0])
        self.security_priority = '10'
        self.security_map = '%s to %s (%s_%s)' % (self.zones[5], self.zones[2], self.zone_ids[5], self.zone_ids[2])
        self.security_action = 'Allow'
        self.security_reason = 'Policy'
        self.src_sess = createWanemCliSession()
        self.src_ip = self.tb_params['wanem1-eth2']
        self.internal_subnets = self.drive_data['internal_subnets']
        self.route_internet_flow = 'Yes'

    def test_zbf_bio_internet_flows_breakout_wan_to_corporate_lan(self):
        self.systemVxoaZoneBasedFirewallBIOInternetFlowsTemp()
