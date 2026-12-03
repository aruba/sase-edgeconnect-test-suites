import pytest
from api.common.apmgm_dependency import *
from api.common.temp_dependency import *


pytestmark = [
    pytest.mark.systemtest_vxoa_zbf,
    pytest.mark.systemtest_vxoa_zbf_mini,
    pytest.mark.test_zbf_bio_internet_flows_business_overlay_to_breakout_wan,
    pytest.mark.skip()
]
class TestZbfBioInternetFlowsBusinessOverlayToBreakoutWan(SystemVxoaZoneBasedFirewallTemp, TestCase):
    """
    VXOA-44390: Send BIO internet traffic from zone Business(Overlay) to zone Breakout(WAN), verify traffic is sent as per the firewall policies.

    Allow for flows matched below criteria:
    Allow All

    author: yizhang
    """

    def init(self):
        self.tgs_name = ['TG1', 'TG3']
        self.tunnelUpCount = 9
        self.service_name = self.drive_data['service_name'][0]
        self.pt_tunnel = "pt_tunnel_%s" % self.service_name
        self.passthroughinclude = True
        self.apply_overlays = {self.overlays[0]:None} # Overlay Business
        self.intf_zone = {'wan1': self.zone_ids[5]} # Zone Breakout
        self.ports += list(self.drive_data['ports_for_allow_all'])
        self.route_priority = '20000'
        self.route_rx_action = "to_%s_%s" % (self.sps[0]['name'], self.overlays[0])
        self.route_tx_action = "to_%s_%s" % (self.sps[0]['name'], self.overlays[0])
        self.security_priority = '10'
        self.security_map = '%s to %s (%s_%s)' % (self.zones[3], self.zones[5], self.zone_ids[3], self.zone_ids[5])
        self.security_action = 'Allow'
        self.security_reason = 'Policy'
        self.dst_sess = createWanemCliSession(1)
        self.dst_ip = self.tb_params['wanem2-eth2']
        self.flow_count = 2
        self.internal_subnets = self.drive_data['internal_subnets']
        self.route_internet_flow = 'Yes'

    def before(self):
        if self.beyond819:
            self.tunnelUpCount = 13
        self.dst_sess.execute("ip route add %s via %s" % (self.src_ip, self.tb_params['SP5_APPIP']))

    def restore(self):
        self.dst_sess.execute("ip route del %s via %s" % (self.src_ip, self.tb_params['SP5_APPIP']))

    def addPtTunnelWithServiceName(self):
        self.spb_session.execute("interface tunnel %s create %s 0.0.0.0 100 auto no_encap %s"
                                 % (self.pt_tunnel, self.tb_params['SP5_APPIP'], self.service_name))
        self.spb_session.execute("interface tunnel %s admin up" % self.pt_tunnel)

    def test_zbf_bio_internet_flows_business_overlay_to_breakout_wan(self):
        self.systemVxoaZoneBasedFirewallBIOInternetFlowsTemp()
