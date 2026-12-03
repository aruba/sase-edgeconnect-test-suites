import pytest
from api.common.apmgm_dependency import *
from api.common.temp_dependency import *


pytestmark = [
    pytest.mark.systemtest_vxoa_zbf,
    pytest.mark.systemtest_vxoa_zbf_common,
    pytest.mark.test_zbf_bio_internet_flows_wireless_lan_to_corporate_lan
]
class TestZbfBioInternetFlowsWirelessLanToCorporateLan(SystemVxoaZoneBasedFirewallTemp, TestCase):
    """
    VXOA-44366: Send BIO internet traffic from zone Wireless(LAN) to zone Corporate(LAN), verify traffic is sent as per the firewall policies.

    Allow for flows matched below criteria:
    Block All

    author: yizhang
    """

    def init(self):
        self.tgs_name = ['TG4', 'TG3']
        self.tunnelUpCount = 9
        self.service_name = self.drive_data['service_name'][0]
        self.pt_tunnel = "pt_tunnel_%s" % self.service_name
        self.passthroughinclude = True
        self.apply_overlays = {self.overlays[0]:None} # Overlay Business
        self.intf_zone = {'lan0': self.zone_ids[2], 'lan1': self.zone_ids[1]} # Zone Corporate, Wireless
        self.ports += list(self.drive_data['ports_for_allow_all'])
        self.route_priority = '20000'
        self.route_rx_action = 'None'
        self.route_tx_action = self.pt_tunnel
        self.security_action = 'Deny'
        self.security_reason = 'Implicit Policy'
        self.security_egress_zone = self.zones[2]
        self.security_ingress_zone = self.zones[1]
        self.internal_subnets = self.drive_data['internal_subnets']
        self.route_internet_flow = 'Yes'

    def addPtTunnelWithServiceName(self):
        self.spb_session.execute("interface tunnel %s create %s 0.0.0.0 100 auto no_encap %s"
                                 % (self.pt_tunnel, self.tb_params['evcb-lan0-ip'], self.service_name))
        self.spb_session.execute("interface tunnel %s admin up" % self.pt_tunnel)

    def before(self):
        if self.beyond819:
            self.tunnelUpCount = 13

    def test_zbf_bio_internet_flows_wireless_lan_to_corporate_lan(self):
        self.systemVxoaZoneBasedFirewallBIOInternetFlowsTemp()
