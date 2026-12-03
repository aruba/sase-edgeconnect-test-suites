import pytest
from api.common.apmgm_dependency import *
from api.common.temp_dependency import *


pytestmark = [
    pytest.mark.systemtest_vxoa_zbf,
    pytest.mark.systemtest_vxoa_zbf_mini,
    pytest.mark.test_zbf_bio_internet_flows_corporate_lan_to_store_lan
]
class TestZbfBioInternetFlowsCorporateLanToStoreLan(SystemVxoaZoneBasedFirewallTemp, TestCase):
    """
    VXOA-44343: Send BIO internet traffic from zone Corporate(LAN) to zone Store(LAN), verify traffic is sent as per the firewall policies.

    Allow for flows matched below criteria:
    Allow All

    author: yizhang
    """

    def init(self):
        self.tgs_name = ['TG4', 'TG3']
        self.tunnelUpCount = 9
        self.service_name = self.drive_data['service_name'][0]
        self.pt_tunnel = "pt_tunnel_%s" % self.service_name
        self.passthroughinclude = True
        self.apply_overlays = {self.overlays[0]:None} # Overlay Business
        self.intf_zone = {'lan0': self.zone_ids[0], 'lan1': self.zone_ids[2]} # Zone Store, Corporate
        self.ports += list(self.drive_data['ports_for_allow_all'])
        self.route_priority = '20000'
        self.route_rx_action = self.pt_tunnel
        self.route_tx_action = self.pt_tunnel
        self.security_priority = '10'
        self.security_map = '%s to %s (%s_%s)' % (self.zones[2], self.zones[0], self.zone_ids[2], self.zone_ids[0])
        self.security_action = 'Allow'
        self.security_reason = 'Policy'
        self.internal_subnets = self.drive_data['internal_subnets']
        self.route_internet_flow = 'Yes'

    def before(self):
        if self.beyond819:
            self.tunnelUpCount = 13

    def addPtTunnelWithServiceName(self):
        self.spb_session.execute("interface tunnel %s create %s 0.0.0.0 100 auto no_encap %s" % (
        self.pt_tunnel, self.tb_params['evcb-lan0-ip'], self.service_name))
        self.spb_session.execute("interface tunnel %s admin up" % self.pt_tunnel)

    def test_zbf_bio_internet_flows_corporate_lan_to_store_lan(self):
        self.systemVxoaZoneBasedFirewallBIOInternetFlowsTemp()