import pytest
from api.common.apmgm_dependency import *
from api.common.temp_dependency import *


pytestmark = [
    pytest.mark.systemtest_vxoa_avc,
    pytest.mark.datapath_overlays_avc_domain,
    pytest.mark.test_avc_acl_src_dst_domain_traffic_to_overlay_tunnel
]
class TestAVCAclSrcDstDomainTrafficToOverlayTunnel(SystemVxoaOverlaysAVCDomainTemp,TestCase):
    """
    vxoa-4276:Verify ACL(src and dst domain name) can be used to direct domain traffic to the Overlay Tunnel
    #Enter a src and dst domain name in the ACL policy, use the ACL in a route policy, verify it can be used to direct domain traffic to the Overlay Tunnel, check CLI, logs for errors
    author: jli
    """
    def configACLPolicy(self):
        for i,sess in enumerate(self.spsessions):
            app = 'A'
            if i != 0:app = 'B'
            self.step.genStep("Add a ACL %s and ACL policy on appliance %s, set Domain with %s" % (self.acl_name,app,self.domain))
            sess.execute('access-list %s 10 permit matchstr dst_dns:%s' % (self.acl_name,self.domain))
            sess.execute('access-list %s 20 permit matchstr application:dns' % self.acl_name)
        time.sleep(3)

    def verifyFlowsDetails(self):
        assert_true(self.verifyFlowsDetailsPolicySection(priority='20000', other_app='no'))


    def test_AVCAclSrcDstDomainTrafficToOverlayTunnel(self):
        self.SystemVxoaOverlaysAVCDomainTemp()
