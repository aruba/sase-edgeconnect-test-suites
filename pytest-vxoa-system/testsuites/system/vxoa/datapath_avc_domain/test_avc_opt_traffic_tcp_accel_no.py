import pytest
from api.common.apmgm_dependency import *
from api.common.temp_dependency import *


pytestmark = [
    pytest.mark.systemtest_vxoa_avc,
    pytest.mark.systemtest_vxoa_avc_domain_inline_route,
    pytest.mark.datapath_avc_domain,
    pytest.mark.test_avc_opt_traffic_tcp_accel_no
]
class TestAVCOptTrafficTCPAccelNo(SystemVxoaAvcDomainTemp,TestCase):
    """
    vxoa-4262:Deselect TCP Accel, verify the domain traffic is not accelerated in the flow details
    #EEnter a domain name in the ACL policy, use the ACL in a OPT policy, Deselect TCP Accel, verify the domain traffic is not accelerated in the flow details, check CLI, logs for errors
    author: jli
    """

    def configACLPolicy(self):
        for i,sess in enumerate(self.spsessions):
            app = 'A'
            if i != 0:app = 'B'
            self.step.genStep("Add a ACL %s and ACL policy on appliance %s, set Domain with %s" % (self.acl_name,app,self.domain))
            sess.execute('access-list %s 10 permit matchstr either_dns:%s' % (self.acl_name,self.domain))
            sess.execute('access-list %s 20 permit matchstr application:dns' % self.acl_name)
        time.sleep(3)

    def configOptPolicy(self):
        for i,sess in enumerate(self.spsessions):
            app = 'A'
            if i != 0:app = 'B'
            deleteOptPolicies(sess)
            self.step.genStep("Using the acl %s to add Opt policy on appliance %s " % (self.acl_name, app))
            sess.execute('opt-map map1 10 match acl %s' % self.acl_name)
            self.step.genStep('Disable TCP Accel')
            sess.execute('opt-map map1 10 set protocol-specific ssl network-memory balanced payload disable header disable tcp disable')
        time.sleep(3)

    def verifyFlowsDetails(self):
        self.tcp_accel = 'No'
        self.tcp_accel_configured = 'No'
        assert_true(self.verifyFlowsDetailsPolicySection(priority='10',other_app='no', policy='Optimization'))

    def test_AVCOptTrafficTCPAccelNo(self):
        self.systemVxoaAvcDomainTemp()
