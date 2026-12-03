import pytest
from api.common.apmgm_dependency import *
from api.common.temp_dependency import *


pytestmark = [
    pytest.mark.systemtest_vxoa_zbf,
    pytest.mark.systemtest_vxoa_zbf_mini,
    pytest.mark.test_zbf_bio_flows_rename_overlay_after_binding_zone
]
class TestZbfBioFlowsRenameOverlayAfterBindingZone(SystemVxoaZoneBasedFirewallTemp, TestCase):
    """
    VXOA-44767: Change overlay name after binding to zone, verify traffic is sent as per the firewall policies.
    author: yizhang
    """

    def init(self):
        self.tgs_name = ['TG3', 'TG1']
        self.tunnelUpCount = 6
        self.orig_ol = self.overlays[0]
        self.changed_ol = self.overlays[0] + "_changed"
        self.apply_overlays = {self.changed_ol:None} # Overlay Business
        self.intf_zone = {'lan0': self.zone_ids[0]} # Zone Store
        self.ports += list(self.drive_data['ports_business'])
        self.route_priority = '20000'
        self.route_rx_action = "to_%s_%s" % (self.sps[0]['name'], self.changed_ol)
        self.route_tx_action = "to_%s_%s" % (self.sps[0]['name'], self.changed_ol)
        self.security_priority = '10'
        self.security_map = '%s to %s (%s_%s)' % (self.zones[0], self.zones[3], self.zone_ids[0], self.zone_ids[3])
        self.security_action = 'Allow'
        self.security_reason = 'Policy'

    def __renameOverlay(self, orig, after):
        self.step.genStep("Rename overlay from %s to %s." % (orig, after))
        ols = self.gms_rest.getOverlays()
        ol = [x for x in ols if x['name'] == orig][0]
        ol['name'] = after
        ol['match'] = {"overlayAcl": "{\"data\":{\"Overlay_%s\":{\"entry\":{\"1000\":{\"permit\":true,\"comment\":\"\"}}}},\"options\":{\"merge\":true,\"delDependent\":true}}" % after}

        self.gms_rest.updateOverlay(ol['id'], ol)

    def before(self):
        self.spa_session.execute("system router rtr1 ip %s zone %s" % (self.tb_params['ecva-lan0'], self.zone_ids[3]))

    def restore(self):
        self.__renameOverlay(self.changed_ol, self.orig_ol)
        self.spa_session.execute("system router rtr1 ip %s zone %s" % (self.tb_params['ecva-lan0'], self.zone_ids[6]))

    def test_zbf_bio_flows_rename_overlay_after_binding_zone(self):
        self.__renameOverlay(self.orig_ol, self.changed_ol)

        self.step.genStep("Positive test: test flows match the allow criteria, verify the flows are allowed.")
        self.systemVxoaZoneBasedFirewallBIOFlowsTemp()

        self.step.genStep("Negative test: test flows not match the allow criteria, verify the flows are denied.")
        self.ports = self.drive_data['ports_for_negative']
        self.route_rx_action = "None"
        self.security_priority = 'default'
        self.security_action = 'Deny'
        self.systemVxoaZoneBasedFirewallBIOFlowsTemp()
