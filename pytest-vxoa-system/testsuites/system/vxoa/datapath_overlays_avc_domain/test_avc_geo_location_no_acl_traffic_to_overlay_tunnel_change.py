import pytest
from api.common.apmgm_dependency import *
from api.common.temp_dependency import *


pytestmark = [
    pytest.mark.systemtest_vxoa_avc,
    pytest.mark.datapath_overlays_avc_domain,
    pytest.mark.test_avc_geo_location_no_acl_traffic_to_overlay_tunnel_change
]
class TestAVCGeoLocationNoAclTrafficToOverlayTunnelChange(SystemVxoaOverlaysAVCDomainTemp,TestCase):
    """
    vxoa-4401:Change a dest GEO Local name,verify ACL can be used to direct location traffic to the Overlay tunnel
    #Change a dest GEO Location name in the ACL policy, use the ACL in a route policy, verify it can be used to direct location traffic to an overlay tunnel, check CLI, logs for errors
    author: jli
    """
    def init(self):
        self.geo_location2 = self.drive_data['geo_location'][1]

    def overlaysSetupAndApply(self):
        self.step.genStep("Delete original tunnels")
        deleteTunnel(self.spsessions)

        ol = genRandomChar("alphabet", 8)
        self.step.genStep("Add a new overlay '%s' and apply it to appliances." % ol)
        wan_labels = self.gmsrest.getWANLabels()
        lan_labels = self.gmsrest.getLANLabels()
        data = {"name": ol, "match": {"interfaceLabel": lan_labels[self.drive_data['lan_labels'][0]]},
                "wanPorts": {"primary": [wan_labels[self.drive_data['wan_labels'][0]]],
                             "backup": [wan_labels[self.drive_data['wan_labels'][1]]]},
                "internetPolicy": {"policyList": ["backhaul_via_overlay"],
                                   "localBreakout": {"primary": [], "backup": []}},
                'overlayFallbackOption': 1}
        self.ol_id = self.gmsrest.addOverlay(data)
        self.gmsrest.addApplyOverlays(overlayid=self.ol_id)

        self.step.genStep("Verify overlay(count:1)/underlay(count:2) tunnels are applied by overlay.")
        self.verifyTunnelsUpCount(self.spsessions, max_tun=3)
        self.step.genStep("Wait for 60 secs.")
        time.sleep(60)

    def configRoutePolicy(self):
        self.step.genStep('Add Route policy on both appliance.')
        for i,sess in enumerate(self.spsessions):
            deleteRoutePolicies(sess)
            sess.execute('route-map map1 10 match matchstr dst_geo:"%s"' % self.geo_location)
            sess.execute('route-map map1 10 set auto-opt-overlay 1 if-down pass-through')
        time.sleep(3)

    def verifyFlowsDetails(self):
        assert_true(self.verifyFlowsDetailsPolicySection(priority='10', other_app='no'))



    def test_AVCGeoLocationNoAclTrafficToOverlayTunnelChange(self):
        self.SystemVxoaOverlaysAVCDomainTemp()
