import pytest
from api.common.apmgm_dependency import *
from api.common.temp_dependency import *


pytestmark = [
    pytest.mark.systemtest_vxoa_zbf,
    pytest.mark.systemtest_vxoa_zbf_common,
    pytest.mark.test_zbf_non_bio_sdwan_flows_corporate_lan_to_breakout_wan
]
class TestZbfNonBioSdwanFlowsCorporateLanToBreakoutWan(SystemVxoaZoneBasedFirewallTemp, TestCase):
    """
    VXOA-44437: Send Non BIO SD-WAN traffic from zone Corporate(LAN) to zone Breakout(WAN), verify traffic is sent as per the firewall policies.

    Allow for flows matched below criteria:
    Allow All

    author: yizhang
    """

    def init(self):
        self.tgs_name = ['TG3', 'TG1']
        self.tunnelUpCount = 1
        self.intf_zone = {'lan0': self.zone_ids[2], 'wan0': self.zone_ids[5]} # Zone Corporate, Breakout
        self.ports += list(self.drive_data['ports_for_allow_all'])
        self.route_priority = 'default'
        self.route_rx_action = self.sdwan_tunnel
        self.route_tx_action = self.sdwan_tunnel
        self.security_priority = '10'
        self.security_map = '%s to %s (%s_%s)' % (self.zones[2], self.zones[5], self.zone_ids[2], self.zone_ids[5])
        self.security_action = 'Allow'
        self.security_reason = 'Policy'
        self.spa_session = ApplianceSession(self.sps[0])

    def before(self):
        self.spa_session.execute("system router rtr1 ip %s zone %s" % (self.tb_params['ecva-lan0'], self.zone_ids[5]))

    def restore(self):
        self.spa_session.execute("system router rtr1 ip %s zone %s" % (self.tb_params['ecva-lan0'], self.zone_ids[6]))

    def test_zbf_non_bio_sdwan_flows_corporate_lan_to_breakout_wan(self):
        self.systemVxoaZoneBasedFirewallNonBIOSdwanFlowsTemp()
