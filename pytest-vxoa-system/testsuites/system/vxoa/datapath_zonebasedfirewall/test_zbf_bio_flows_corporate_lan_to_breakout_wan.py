import pytest
from api.common.apmgm_dependency import *
from api.common.temp_dependency import *


pytestmark = [
    pytest.mark.systemtest_vxoa_zbf,
    pytest.mark.systemtest_vxoa_zbf_mini,
    pytest.mark.test_zbf_bio_flows_corporate_lan_to_breakout_wan
]
class TestZbfBioFlowsCorporateLanToBreakoutWan(SystemVxoaZoneBasedFirewallTemp, TestCase):
    """
    VXOA-44202: Send BIO traffic from zone Corporate(LAN) to zone Breakout(WAN), verify traffic is sent as per the firewall policies.

    Allow for flows matched below criteria:
    Allow All

    author: yizhang
    """

    def init(self):
        self.tgs_name = ['TG3', 'TG1']
        self.tunnelUpCount = 6
        self.apply_overlays = {self.overlays[0]:None} # Overlay Business
        self.intf_zone = {'lan0': self.zone_ids[2], 'wan0': self.zone_ids[5]} # Zone Corporate, Breakout
        self.ports += list(self.drive_data['ports_for_allow_all'])
        self.route_priority = '20000'
        self.route_rx_action = self.passthrough
        self.route_tx_action = self.passthrough
        self.security_priority = '10'
        self.security_map = '%s to %s (%s_%s)' % (self.zones[2], self.zones[5], self.zone_ids[2], self.zone_ids[5])
        self.security_action = 'Allow'
        self.security_reason = 'Policy'
        self.dst_sess = createWanemCliSession()
        self.dst_ip = self.tb_params['wanem1-eth2']

    def before(self):
        if self.beyond830:
            self.route_priority = '20001'
            self.passthrough = 'Passthrough_INET1_Business'
            self.route_rx_action = self.passthrough
            self.route_tx_action = self.passthrough

    def test_zbf_bio_flows_corporate_lan_to_breakout_wan(self):
        self.systemVxoaZoneBasedFirewallBIOFlowsTemp()
