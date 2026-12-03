import lab_credentials
import pytest
from api.common.apmgm_dependency import *
from api.common.temp_dependency import *


pytestmark = [
    pytest.mark.systemtest_vxoa_avc,
    pytest.mark.datapath_overlays_avc_domain,
    pytest.mark.test_avc_qos_traffic_to_traffic_class_overlay
]
class TestAVCQosTrafficToTrafficClassOverlay(SystemVxoaOverlaysAVCDomainTemp,TestCase):
    """
    vxoa-4237:Verify QOS policy with ACL can be used to classify domain traffic to the Overlay Tunnel
    #Enter a domain name in the ACL policy use the ACL in the QOS policy, verify it can be used to classify domain traffic to the Overlay Tunnel, check CLI, logs for errors
    author: jli
    """
    def init(self):
        self.wan_dscp_configured = self.drive_data['wan_dscp_configured'][1]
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
        assert_true(self.verifyFlowsDetailsPolicySection(priority='20000', other_app='no', policy='QoS'))

    def test_AVCQosTrafficToTrafficClassOverlay(self):
        self.SystemVxoaOverlaysAVCDomainTemp()
