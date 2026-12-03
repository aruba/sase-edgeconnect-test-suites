import pytest
from api.common.apmgm_dependency import *
from api.common.temp_dependency import *


pytestmark = [
    pytest.mark.systemtest_vxoa_zbf,
    pytest.mark.systemtest_vxoa_zbf_common,
    pytest.mark.test_zbf_bio_internet_flows_breakout_wan_to_business_overlay
]
class TestZbfBioInternetFlowsBreakoutWanToBusinessOverlay(SystemVxoaZoneBasedFirewallTemp, TestCase):
    """
    VXOA-44391: Send BIO internet traffic from zone Breakout(WAN) to zone Business(Overlay), verify traffic is sent as per the firewall policies.

    Allow for flows matched below criteria(acl_business):
    Application Ventrilo UDP Port: 3785
    Application Microsoft TCP Port: 4125
    Application Netiq TCP Port: 10116
    Protocol icmp

    author: yizhang
    """

    def init(self):
        self.tgs_name = ['TG3', 'TG1']
        self.tunnelUpCount = 9
        self.service_name = self.drive_data['service_name'][0]
        self.pt_tunnel = "pt_tunnel_%s" % self.service_name
        self.passthroughinclude = True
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
        self.internal_subnets = self.drive_data['internal_subnets']
        self.route_internet_flow = 'Yes'

    def before(self):
        if self.beyond819:
            self.tunnelUpCount = 13  # +4:Ptlan0,1 wan0,1 underlay*2
        self.src_sess.execute("ip route add %s via %s" % (self.dst_ip, self.tb_params['SP5_APPIP']))
        self.changeInterfaceZone(intf_zone={'lan0': '4'}, sp=self.sps[0], sp_sess=self.spa_session)
        self.app_ecva_zone_change = True

    def restore(self):
        self.src_sess.execute("ip route del %s via %s" % (self.dst_ip, self.tb_params['SP5_APPIP']))

    def addPtTunnelWithServiceName(self):
        self.spb_session.execute("interface tunnel %s create %s 0.0.0.0 100 auto no_encap %s"
                                 % (self.pt_tunnel, self.tb_params['SP5_APPIP'], self.service_name))
        self.spb_session.execute("interface tunnel %s admin up" % self.pt_tunnel)

    def test_zbf_bio_internet_flows_breakout_wan_to_business_overlay(self):
        self.step.genStep("Positive test: test flows match the allow criteria, verify the flows are allowed.")
        self.systemVxoaZoneBasedFirewallBIOInternetFlowsTemp()

        self.step.genStep("Negative test: test flows not match the allow criteria, verify the flows are denied.")
        self.ports = self.drive_data['ports_for_negative']

        self.route_rx_action = "None"
        self.route_lan_routing = "HAIRPIN2"
        # self.route_rx_action = self.passthrough  # hairpin1 Rx Action:pass-through

        self.security_priority = 'default'
        self.security_action = 'Deny'
        self.systemVxoaZoneBasedFirewallBIOInternetFlowsTemp()