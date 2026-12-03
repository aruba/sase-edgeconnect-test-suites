import pytest
from api.common.apmgm_dependency import *
from api.common.temp_dependency import *


pytestmark = [
    pytest.mark.systemtest_vxoa_zbf,
    pytest.mark.systemtest_vxoa_zbf_common,
    pytest.mark.test_zbf_bio_flows_corporate_lan_to_wireless_lan
]
class TestZbfBioFlowsCorporateLanToWirelessLan(SystemVxoaZoneBasedFirewallTemp, TestCase):
    """
    VXOA-44180: Send BIO traffic from zone Corporate(LAN) to zone Wireless(LAN), verify traffic is sent as per the firewall policies.

    Allow for flows matched below criteria:
    Block All

    author: yizhang
    """

    def init(self):
        self.tgs_name = ['TG3', 'TG4']
        self.tunnelUpCount = 6
        self.apply_overlays = {self.overlays[0]:None} # Overlay Business
        self.intf_zone = {'lan0': self.zone_ids[2], 'lan1': self.zone_ids[1]} # Zone Corporate, Wireless
        self.ports += list(self.drive_data['ports_for_allow_all'])
        self.route_priority = '20000'
        self.route_rx_action = 'None'
        #self.route_tx_action = self.passthrough
        self.route_tx_action="Passthrough_Voice_lan1"
        self.security_action = 'Deny'
        self.security_reason = 'Implicit Policy'
        self.security_egress_zone = self.zones[1]
        self.security_ingress_zone = self.zones[2]

    def test_zbf_bio_flows_corporate_lan_to_wireless_lan(self):
        self.systemVxoaZoneBasedFirewallBIOFlowsTemp()
