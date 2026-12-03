import pytest
from api.common.apmgm_dependency import *
from api.common.temp_dependency import *


pytestmark = [
    pytest.mark.systemtest_vxoa_zbf,
    pytest.mark.systemtest_vxoa_zbf_common,
    pytest.mark.test_zbf_bio_flows_business_overlay_to_breakout_wan
]
class TestZbfBioFlowsBusinessOverlayToBreakoutWan(SystemVxoaZoneBasedFirewallTemp, TestCase):
    """
    VXOA-44210: Send BIO traffic from zone Business(Overlay) to zone Breakout(WAN), verify traffic is sent as per the firewall policies.

    Allow for flows matched below criteria:
    Allow All

    author: yizhang
    """

    def init(self):
        self.tgs_name = ['TG1', 'TG3']
        self.tunnelUpCount = 6
        self.apply_overlays = {self.overlays[0]:None} # Overlay Business
        self.intf_zone = {'wan1': self.zone_ids[5]} # Zone Breakout
        self.ports += list(self.drive_data['ports_for_allow_all'])
        self.route_priority = '20000'
        self.route_rx_action = "to_%s_%s" % (self.sps[1]['name'], self.overlays[0])
        self.route_tx_action = "to_%s_%s" % (self.sps[1]['name'], self.overlays[0])
        # self.route_rx_action = "to_%s_%s" % (self.sps[0]['name'], self.overlays[0])
        # self.route_tx_action = "to_%s_%s" % (self.sps[0]['name'], self.overlays[0])
        self.security_priority = '10'
        self.security_map = '%s to %s (%s_%s)' % (self.zones[3], self.zones[5], self.zone_ids[3], self.zone_ids[5])
        self.security_action = 'Allow'
        self.security_reason = 'Policy'
        self.dst_sess = createWanemCliSession(1)
        self.dst_ip = self.tb_params['wanem2-eth2']
        self.flow_count = 1
        # self.flow_count = 2

    def before(self):
        self.dst_sess.execute("ip route add %s via %s" % (self.src_ip, self.tb_params['SP5_APPIP']))
        self.spa_session.execute("system router rtr1 ip %s zone %s" % (self.tb_params['ecva-lan0'], self.zone_ids[3]))


    def restore(self):
        self.dst_sess.execute("ip route del %s via %s" % (self.src_ip, self.tb_params['SP5_APPIP']))
        self.spa_session.execute("system router rtr1 ip %s zone %s" % (self.tb_params['ecva-lan0'], self.zone_ids[6]))
        self.deleteCfgSubnets(self.spb_session)

    def addsubnets(self):
        self.step.genStep("Add subnet on spb.")
        self.spb_session.execute("subnet 0.0.0.0/0")

    def test_zbf_bio_flows_business_overlay_to_breakout_wan(self):
        self.systemVxoaZoneBasedFirewallBIOFlowsTemp1()
