import pytest
from api.common.apmgm_dependency import *
from api.common.temp_dependency import *


pytestmark = [
    pytest.mark.systemtest_vxoa_avc,
    pytest.mark.datapath_overlays_avc_domain,
    pytest.mark.test_avc_geo_location_acl_traffic_to_overlay_tunnel
]
class TestAVCGeoLocationAclTrafficToOverlayTunnel(SystemVxoaOverlaysAVCDomainTemp,TestCase):
    """
    vxoa-4391:Verify ACL can be used to direct location traffic to the Overlay Tunnel
    #Enter a dest GEO Location name in the ACL policy, use the ACL in a route policy, verify it can be used to direct location traffic to an Overlay Tunnel, check CLI, logs for errors
    author: jli
    """
    def configACLPolicy(self):
        for i,sess in enumerate(self.spsessions):
            app = 'A'
            if i != 0:app = 'B'
            self.step.genStep("Add a ACL %s and ACL policy on appliance %s, set dest GEO-Location with %s" % (self.acl_name,app,self.geo_location))
            sess.execute('access-list %s 10 permit matchstr dst_geo:"%s"' % (self.acl_name, self.geo_location))
        time.sleep(3)

    def verifyFlowsDetails(self):
        assert_true(self.verifyFlowsDetailsPolicySection(priority='20000', other_app='no'))

    def test_AVCGeoLocationAclTrafficToOverlayTunnel(self):
        self.SystemVxoaOverlaysAVCDomainTemp()
