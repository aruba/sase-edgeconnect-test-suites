import pytest
from api.common.apmgm_dependency import *
from api.common.temp_dependency import *


pytestmark = [
    pytest.mark.systemtest_vxoa_zbf,
    pytest.mark.systemtest_vxoa_zbf_common,
    pytest.mark.test_zbf_bio_flows_breakout_wan_to_catchall_overlay
]
class TestZbfBioFlowsBreakoutWanToCatchallOverlay(SystemVxoaZoneBasedFirewallTemp, TestCase):
    """
    VXOA-44209: Send BIO traffic from zone Breakout(WAN) to zone Catchall(Overlay), verify traffic is sent as per the firewall policies.

    Allow for flows matched below criteria:
    Allow All

    author: yizhang
    """

    def init(self):
        self.tgs_name = ['TG3', 'TG1']
        self.tunnelUpCount = 6
        self.apply_overlays = {self.overlays[1]:None} # Overlay Catchall
        self.intf_zone = {'wan0': self.zone_ids[5]} # Zone Breakout
        self.ports += list(self.drive_data['ports_for_allow_all'])
        self.route_priority = '20000'
        self.route_rx_action = "to_%s_%s" % (self.sps[0]['name'], self.overlays[1])
        self.route_tx_action = "to_%s_%s" % (self.sps[0]['name'], self.overlays[1])
        self.security_priority = '10'
        self.security_map = '%s to %s (%s_%s)' % (self.zones[5], self.zones[4], self.zone_ids[5], self.zone_ids[4])
        self.security_action = 'Allow'
        self.security_reason = 'Policy'
        self.src_sess = createWanemCliSession()
        self.src_ip = self.tb_params['wanem1-eth2']
        self.flow_count = 2
        self.flow_index = 1

    def before(self):
        self.src_sess.execute("ip route add %s via %s" % (self.dst_ip, self.tb_params['SP2_APPIP']))
        self.spa_session.execute("system router rtr1 ip %s zone %s" % (self.tb_params['ecva-lan0'], self.zone_ids[4]))

    def restore(self):
        self.src_sess.execute("ip route del %s via %s" % (self.dst_ip, self.tb_params['SP2_APPIP']))
        self.spa_session.execute("system router rtr1 ip %s zone %s" % (self.tb_params['ecva-lan0'], self.zone_ids[6]))

    def test_zbf_bio_flows_breakout_wan_to_catchall_overlay(self):
        self.systemVxoaZoneBasedFirewallBIOFlowsTemp()
