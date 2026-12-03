import pytest
from api.common.apmgm_dependency import *
from api.common.temp_dependency import *


pytestmark = [
    pytest.mark.systemtest_vxoa_zbf,
    pytest.mark.systemtest_vxoa_zbf_common,
    pytest.mark.test_zbf_bio_internet_flows_store_lan_to_breakout_wan
]
class TestZbfBioInternetFlowsStoreLanToBreakoutWan(SystemVxoaZoneBasedFirewallTemp, TestCase):
    """
    VXOA-44293: Send BIO internet traffic from zone Store(LAN) to zone Breakout(WAN), verify traffic is sent as per the firewall policies.

    Allow for flows matched below criteria:
    Allow All

    author: yizhang
    """

    def init(self):
        self.tgs_name = ['TG3', 'TG1']
        self.tunnelUpCount = 8
        self.passthroughinclude = True
        self.apply_overlays = {self.overlays[0]:None} # Overlay Business
        self.intf_zone = {'lan0': self.zone_ids[0], 'wan0': self.zone_ids[5]} # Zone Store, Breakout
        self.ports += list(self.drive_data['ports_for_allow_all'])
        self.route_priority = '20000'
        self.route_rx_action = 'Passthrough_%s_%s' % (self.labels[2], self.overlays[0])
        self.route_tx_action = 'Passthrough_%s_%s' % (self.labels[2], self.overlays[0])
        self.security_priority = '10'
        self.security_map = '%s to %s (%s_%s)' % (self.zones[0], self.zones[5], self.zone_ids[0], self.zone_ids[5])
        self.security_action = 'Allow'
        self.security_reason = 'Policy'
        self.dst_sess = createWanemCliSession()
        self.dst_ip = self.tb_params['wanem1-eth2']
        self.internal_subnets = self.drive_data['internal_subnets']
        self.route_internet_flow = 'Yes'

    def before(self):
        if self.beyond819:
            self.tunnelUpCount = 12
        self.spa_session.execute("system router rtr1 ip %s zone %s" % (self.tb_params['ecva-lan0'], self.zone_ids[5]))

    def restore(self):
        self.spa_session.execute("system router rtr1 ip %s zone %s" % (self.tb_params['ecva-lan0'], self.zone_ids[6]))

    def test_zbf_bio_internet_flows_store_lan_to_breakout_wan(self):
        self.systemVxoaZoneBasedFirewallBIOInternetFlowsTemp()
