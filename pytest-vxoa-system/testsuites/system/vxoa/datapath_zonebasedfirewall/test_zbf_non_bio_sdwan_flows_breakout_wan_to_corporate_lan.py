import pytest
from api.common.apmgm_dependency import *
from api.common.temp_dependency import *


pytestmark = [
    pytest.mark.systemtest_vxoa_zbf,
    pytest.mark.systemtest_vxoa_zbf_common,
    pytest.mark.test_zbf_non_bio_sdwan_flows_breakout_wan_to_corporate_lan
]
class TestZbfNonBioSdwanFlowsBreakoutWanToCorporateLan(SystemVxoaZoneBasedFirewallTemp, TestCase):
    """
    VXOA-44438: Send Non BIO SD-WAN traffic from zone Breakout(WAN) to zone Corporate(LAN), verify traffic is sent as per the firewall policies.

    Allow for flows matched below criteria:
    Allow All

    author: yizhang
    """

    def init(self):
        self.tgs_name = ['TG1', 'TG3']
        self.tunnelUpCount = 1
        self.intf_zone = {'lan0': self.zone_ids[2], 'wan0': self.zone_ids[5]} # Zone Corporate, Breakout
        self.ports += list(self.drive_data['ports_for_allow_all'])
        self.route_priority = 'default'
        self.route_rx_action = self.sdwan_tunnel
        self.route_tx_action = self.sdwan_tunnel
        self.security_priority = None
        # self.security_map = '%s to %s (%s_%s)' % (self.zones[5], self.zones[2], self.zone_ids[5], self.zone_ids[2])
        self.security_map = None
        self.security_action = 'Allow'
        self.security_reason = 'Allowed by peer'
        self.spa_session = ApplianceSession(self.sps[0])

    def test_zbf_non_bio_sdwan_flows_breakout_wan_to_corporate_lan(self):
        self.changeInterfaceZone(intf_zone={'lan0': '6'}, sp=self.sps[0], sp_sess=self.spa_session)
        self.systemVxoaZoneBasedFirewallNonBIOSdwanFlowsTemp()

    def restore(self):
        self.changeInterfaceZone(intf_zone={'lan0': '0'}, sp=self.sps[0], sp_sess=self.spa_session)
