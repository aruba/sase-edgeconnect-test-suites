import lab_credentials
import pytest
from api.common.apmgm_dependency import *
from api.common.temp_dependency import *


pytestmark = [
    pytest.mark.systemtest_vxoa_avc,
    pytest.mark.datapath_overlays_avc_domain,
    pytest.mark.test_avc_acl_traffic_to_overlay_tunnel_change
]
class TestAVCAclTrafficToOverlayTunnelChange(SystemVxoaOverlaysAVCDomainTemp,TestCase):
    """
    vxoa-4153:Change a domain name,verify ACL can be used to direct domain traffic to the Overlay Tunnel
    #Change a domain names in the ACL policy, use the ACL in a route policy, verify it can be used to direct domain traffic to an overlay tunnel, check CLI, logs for errors
    author: jli
    """
    def init(self):
        self.domain_baidu = self.drive_data['domain'][1]
        self.beyond819 = compareApplianceVersion(self.spsessions[0], (lab_credentials.get('ip_0356')))
    def configACLPolicy(self):
        for i,sess in enumerate(self.spsessions):
            app = 'A'
            if i != 0:app = 'B'
            self.step.genStep("Add a ACL %s and ACL policy on appliance %s, set Domain with %s" % (self.acl_name,app,self.domain))
            sess.execute('access-list %s 10 permit matchstr either_dns:%s' % (self.acl_name,self.domain))
            sess.execute('access-list %s 20 permit matchstr application:dns' % self.acl_name)
        time.sleep(3)

    def verifyFlowsDetails(self):
        assert_true(self.verifyFlowsDetailsPolicySection(priority='20000', other_app='no'))

    def after(self):
        self.abortOpensslFlows()
        time.sleep(10)

        for i,sess in enumerate(self.spsessions):
            app = 'A'
            if i != 0:app = 'B'
            self.step.genStep("Change a domain names in the ACL %s policy on appliance %s, set Domain with %s" % (self.acl_name,app,self.domain_baidu))
            sess.execute('access-list %s 10 permit matchstr either_dns:%s' % (self.acl_name,self.domain_baidu))
            sess.execute('access-list %s 20 permit matchstr application:dns' % self.acl_name)
        time.sleep(3)

        self.server_name = self.drive_data['baidu_server'][0]
        assert_true(self.verifyFlowsDetailsPolicySection(priority='20000', other_app='no'))

    def test_AVCAclTrafficToOverlayTunnelChange(self):
        self.SystemVxoaOverlaysAVCDomainTemp()
