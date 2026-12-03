import pytest
from api.common.apmgm_dependency import *
from api.common.temp_dependency import *


pytestmark = [
    pytest.mark.systemtest_vxoa_zbf,
    pytest.mark.systemtest_vxoa_zbf_mini,
    pytest.mark.test_zbf_bio_flows_breakout_wan_to_business_overlay
]
class TestZbfBioFlowsBreakoutWanToBusinessOverlay(SystemVxoaZoneBasedFirewallTemp, TestCase):
    """
    VXOA-44211: Send BIO traffic from zone Breakout(WAN) to zone Business(Overlay), verify traffic is sent as per the firewall policies.

    Allow for flows matched below criteria(acl_business):
    Application Ventrilo UDP Port: 3785
    Application Microsoft TCP Port: 4125
    Application Netiq TCP Port: 10116
    Protocol icmp

    author: yizhang
    """

    def init(self):
        self.tgs_name = ['TG3', 'TG1']
        self.tunnelUpCount = 6
        self.apply_overlays = {self.overlays[0]:None} # Overlay Business
        self.intf_zone = {'wan1': self.zone_ids[5]} # Zone Breakout
        self.ports += list(self.drive_data['ports_business'])
        self.route_priority = '20000'
        self.route_rx_action = "to_%s_%s" % (self.sps[0]['name'], self.overlays[0])
        self.route_tx_action = "to_%s_%s" % (self.sps[0]['name'], self.overlays[0])
        self.security_priority = '10'
        self.security_map = '%s to %s (%s_%s)' % (self.zones[5], self.zones[3], self.zone_ids[5], self.zone_ids[3])
        self.security_action = 'Allow'
        self.security_reason = 'Policy'
        self.src_sess = createWanemCliSession(1)
        self.src_ip = self.tb_params['wanem2-eth2']
        self.flow_count = 2
        self.flow_index = 1

    def before(self):
        self.src_sess.execute("ip route add %s via %s" % (self.dst_ip, self.tb_params['SP5_APPIP']))
        self.spa_session.execute("system router rtr1 ip %s zone %s" % (self.tb_params['ecva-lan0'], self.zone_ids[3]))

    def restore(self):
        self.src_sess.execute("ip route del %s via %s" % (self.dst_ip, self.tb_params['SP5_APPIP']))
        self.deleteCfgSubnets(self.spb_session)
        self.spa_session.execute("system router rtr1 ip %s zone %s" % (self.tb_params['ecva-lan0'], self.zone_ids[6]))

    def addsubnets(self):
        self.step.genStep("Add subnet on spb.")
        self.spb_session.execute("subnet 0.0.0.0/0")

    def test_zbf_bio_flows_breakout_wan_to_business_overlay(self):
        self.step.genStep("Positive test: test flows match the allow criteria, verify the flows are allowed.")
        self.systemVxoaZoneBasedFirewallBIOFlowsTemp()

        self.step.genStep("Negative test: test flows not match the allow criteria, verify the flows are denied.")
        self.ports = self.drive_data['ports_for_negative']
        if self.beyond819:
            # self.route_rx_action = self.passthrough  # hairpin1 is pass-through
            self.route_lan_routing = "HAIRPIN2"
            self.route_rx_action = 'None'  # hairpin2 is None
        else:
            self.route_rx_action = self.passthrough
        self.security_priority = 'default'
        self.security_action = 'Deny'
        self.systemVxoaZoneBasedFirewallBIOFlowsTemp()