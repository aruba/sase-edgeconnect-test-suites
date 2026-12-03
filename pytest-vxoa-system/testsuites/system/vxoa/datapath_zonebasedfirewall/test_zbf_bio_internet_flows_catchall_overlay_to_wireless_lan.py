import pytest
from api.common.apmgm_dependency import *
from api.common.temp_dependency import *


pytestmark = [
    pytest.mark.systemtest_vxoa_zbf,
    pytest.mark.systemtest_vxoa_zbf_mini,
    pytest.mark.test_zbf_bio_internet_flows_catchall_overlay_to_wireless_lan
]
class TestZbfBioInternetFlowsCatchallOverlayToWirelessLan(SystemVxoaZoneBasedFirewallTemp, TestCase):
    """
    VXOA-44348: Send BIO internet traffic from zone Catchall(Overlay) to zone Wireless(LAN), verify traffic is sent as per the firewall policies.

    Allow for flows matched below criteria:
    Block All

    author: yizhang
    """

    def init(self):
        self.tgs_name = ['TG1', 'TG3']
        self.tunnelUpCount = 6
        self.apply_overlays = {self.overlays[1]:None} # Overlay Catchall
        self.intf_zone = {'lan0': self.zone_ids[1]} # Zone Wireless
        self.ports += list(self.drive_data['ports_for_allow_all'])
        self.route_rx_action = 'None'
        # self.route_rx_action = "to_%s_%s" % (self.sps[0]['name'], self.overlays[1])
        self.security_action = 'Deny'
        self.security_reason = 'Implicit Policy'
        self.security_egress_zone = self.zones[1]
        self.security_ingress_zone = self.zones[4]
        self.internal_subnets = self.drive_data['internal_subnets']

    def before(self):
        self.spa_session.execute("system router rtr1 ip %s zone %s" % (self.tb_params['ecva-lan0'], self.zone_ids[4]))

    def restore(self):
        self.spa_session.execute("system router rtr1 ip %s zone %s" % (self.tb_params['ecva-lan0'], self.zone_ids[6]))

    def test_zbf_bio_internet_flows_catchall_overlay_to_wireless_lan(self):
        self.systemVxoaZoneBasedFirewallBIOInternetFlowsTemp1()
        # self.systemVxoaZoneBasedFirewallBIOInternetFlowsTemp()

