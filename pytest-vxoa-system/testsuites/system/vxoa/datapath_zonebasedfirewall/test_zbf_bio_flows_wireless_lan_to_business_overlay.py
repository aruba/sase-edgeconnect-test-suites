import pytest
from api.common.apmgm_dependency import *
from api.common.temp_dependency import *


pytestmark = [
    pytest.mark.systemtest_vxoa_zbf,
    pytest.mark.systemtest_vxoa_zbf_mini,
    pytest.mark.test_zbf_bio_flows_wireless_lan_to_business_overlay
]
class TestZbfBioFlowsWirelessLanToBusinessOverlay(SystemVxoaZoneBasedFirewallTemp, TestCase):
    """
    VXOA-44173: Send BIO traffic from zone Wireless(LAN) to zone Business(Overlay), verify traffic is sent as per the firewall policies.

    Allow for flows matched below criteria:
    Block All

    author: yizhang
    """

    def init(self):
        self.tgs_name = ['TG3', 'TG1']
        self.tunnelUpCount = 6
        self.apply_overlays = {self.overlays[0]:None} # Overlay Business
        self.intf_zone = {'lan0': self.zone_ids[1]} # Zone Wireless
        self.ports += list(self.drive_data['ports_business'])
        self.route_priority = '20000'
        self.route_rx_action = "None"
        self.route_tx_action = "to_%s_%s" % (self.sps[0]['name'], self.overlays[0])
        self.security_action = 'Deny'
        self.security_reason = 'Implicit Policy'
        self.security_egress_zone = self.zones[3]
        self.security_ingress_zone = self.zones[1]

    def before(self):
        self.spa_session.execute("system router rtr1 ip %s zone %s" % (self.tb_params['ecva-lan0'], self.zone_ids[3]))

    def after(self):
        self.spa_session.execute("system router rtr1 ip %s zone %s" % (self.tb_params['ecva-lan0'], self.zone_ids[6]))

    def test_zbf_bio_flows_wireless_lan_to_business_overlay(self):
        self.systemVxoaZoneBasedFirewallBIOFlowsTemp()
