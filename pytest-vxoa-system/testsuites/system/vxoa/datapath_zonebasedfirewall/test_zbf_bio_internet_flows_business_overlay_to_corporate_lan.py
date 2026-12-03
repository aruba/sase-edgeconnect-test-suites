import pytest
from api.common.apmgm_dependency import *
from api.common.temp_dependency import *


pytestmark = [
    pytest.mark.systemtest_vxoa_zbf,
    pytest.mark.systemtest_vxoa_zbf_common,
    pytest.mark.test_zbf_bio_internet_flows_business_overlay_to_corporate_lan
]
class TestZbfBioInternetFlowsBusinessOverlayToCorporateLan(SystemVxoaZoneBasedFirewallTemp, TestCase):
    """
    VXOA-44368: Send BIO internet traffic from zone Business(Overlay) to zone Corporate(LAN), verify traffic is sent as per the firewall policies.

    Allow for flows matched below criteria(acl_business):
    Application Ventrilo UDP Port: 3785
    Application Microsoft TCP Port: 4125
    Application Netiq TCP Port: 10116
    Protocol icmp

    author: yizhang
    """

    def init(self):
        self.tgs_name = ['TG1', 'TG3']
        self.tunnelUpCount = 6
        self.apply_overlays = {self.overlays[0]:None} # Overlay Business
        self.intf_zone = {'lan0': self.zone_ids[2]} # Zone Corporate
        self.ports += list(self.drive_data['ports_business'])
        self.route_priority = '20000'
        self.route_rx_action = "to_%s_%s" % (self.sps[1]['name'], self.overlays[0])
        self.route_tx_action = "to_%s_%s" % (self.sps[1]['name'], self.overlays[0])
        # self.route_rx_action = "to_%s_%s" % (self.sps[0]['name'], self.overlays[0])
        # self.route_tx_action = "to_%s_%s" % (self.sps[0]['name'], self.overlays[0])
        self.security_priority = '10'
        self.security_map = '%s to %s (%s_%s)' % (self.zones[3], self.zones[2], self.zone_ids[3], self.zone_ids[2])
        self.security_action = 'Allow'
        self.security_reason = 'Policy'
        self.internal_subnets = self.drive_data['internal_subnets']
        self.route_internet_flow = 'Yes'

    def before(self):
        self.spa_session.execute("system router rtr1 ip %s zone %s" % (self.tb_params['ecva-lan0'], self.zone_ids[3]))

    def restore(self):
        self.spa_session.execute("system router rtr1 ip %s zone %s" % (self.tb_params['ecva-lan0'], self.zone_ids[6]))

    def test_zbf_bio_internet_flows_business_overlay_to_corporate_lan(self):
        self.step.genStep("Positive test: test flows match the allow criteria, verify the flows are allowed.")
        self.systemVxoaZoneBasedFirewallBIOInternetFlowsTemp1()

        self.step.genStep("Negative test: test flows not match the allow criteria, verify the flows are denied.")
        self.ports = self.drive_data['ports_for_negative']
        self.route_priority = None
        self.route_tx_action = None
        self.route_internet_flow = None
        self.security_priority = 'default'
        self.security_action = 'Deny'
        self.route_rx_action = 'None'
        self.systemVxoaZoneBasedFirewallBIOInternetFlowsTemp1()
