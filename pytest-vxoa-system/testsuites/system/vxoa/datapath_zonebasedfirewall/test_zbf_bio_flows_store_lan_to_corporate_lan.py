import pytest
from api.common.apmgm_dependency import *
from api.common.temp_dependency import *


pytestmark = [
    pytest.mark.systemtest_vxoa_zbf,
    pytest.mark.systemtest_vxoa_zbf_mini,
    pytest.mark.test_zbf_bio_flows_store_lan_to_corporate_lan
]
class TestZbfBioFlowsStoreLanToCorporateLan(SystemVxoaZoneBasedFirewallTemp, TestCase):
    """
    VXOA-44171: Send BIO traffic from zone Store(LAN) to zone Corporate(LAN), verify traffic is sent as per the firewall policies.

    Allow for flows matched below criteria(acl_store_to_corporate):
    Port: 80
    Port: 21
    Port: 443
    Protocol icmp

    author: yizhang
    """

    def init(self):
        self.tgs_name = ['TG3', 'TG4']
        self.tunnelUpCount = 6
        self.apply_overlays = {self.overlays[0]:None} # Overlay Business
        self.intf_zone = {'lan0': self.zone_ids[0], 'lan1': self.zone_ids[2]} # Zone Store, Corporate
        self.ports += list(self.drive_data['ports_store_to_corporate'])
        self.route_priority = '20000'
        self.route_rx_action = self.passthroughunshaped
        self.route_tx_action = self.passthroughunshaped
        self.security_priority = '10'
        self.security_map = '%s to %s (%s_%s)' % (self.zones[0], self.zones[2], self.zone_ids[0], self.zone_ids[2])
        self.security_action = 'Allow'
        self.security_reason = 'Policy'

    def test_zbf_bio_flows_store_lan_to_corporate_lan(self):
        self.step.genStep("Positive test: test flows match the allow criteria, verify the flows are allowed.")
        self.systemVxoaZoneBasedFirewallBIOFlowsTemp()

        self.step.genStep("Negative test: test flows not match the allow criteria, verify the flows are denied.")
        self.ports = self.drive_data['ports_for_negative']
        self.route_tx_action = "Passthrough_Voice_lan1"   # Because of VXOA-76394
        self.route_rx_action = "None"
        self.security_priority = 'default'
        self.security_action = 'Deny'
        self.systemVxoaZoneBasedFirewallBIOFlowsTemp()