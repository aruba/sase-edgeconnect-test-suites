import pytest
from api.common.apmgm_dependency import *
from api.common.temp_dependency import *


pytestmark = [
    pytest.mark.systemtest_vxoa_avc,
    pytest.mark.datapath_avc_saas,
    pytest.mark.test_avc_saas_opt_traffic_tcp_accel_no
]
class TestAVCSaasOptTrafficTCPAccelNo(SystemVxoaAvcSaasTemp,TestCase):
    """
    vxoa-4525:Deselect TCP Accel, verify the SaaS traffic is not accelerated
    #Enter a dest SaaS application name in the ACL policy, use the ACL in a OPT policy, Deselect TCP Accel, verify the SaaS traffic is not accelerated, check CLI, logs for errors
    author: jli
    """

    def configACLPolicy(self):
        for i,sess in enumerate(self.spsessions):
            app = 'A'
            if i != 0:app = 'B'
            self.step.genStep("Add a ACL %s and ACL policy on appliance %s" % (self.acl_name, app))
            sess.execute('access-list %s 10 permit matchstr dst_service:%s' % (self.acl_name, self.saas_application_name))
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
        assert_true(self.verifyFlowsDetailsPolicySection(priority='10',other_app='yes', policy='Optimization'))

    def test_AVCSaasOptTrafficTCPAccelNo(self):
        self.systemVxoaAvcDomainTemp()
