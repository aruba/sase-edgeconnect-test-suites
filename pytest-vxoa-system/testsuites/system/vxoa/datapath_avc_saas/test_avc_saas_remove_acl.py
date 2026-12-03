import pytest
from api.common.apmgm_dependency import *
from api.common.temp_dependency import *


pytestmark = [
    pytest.mark.systemtest_vxoa_avc,
    pytest.mark.datapath_avc_saas,
    pytest.mark.test_avc_saas_remove_acl
]
class TestAVCSaasRemoveAcl(SystemVxoaAvcSaasTemp,TestCase):
    """
    vxoa-4521:Verify ACL can be used to direct SaaS traffic to a tunnel
    #Enter a dest SaaS application name in the ACL policy, use the ACL in a route policy, verify it can be used to direct SaaS traffic to a tunnel, check CLI, logs for errors
    author: xkong
    """
    def configACLPolicy(self):
        for i,sess in enumerate(self.spsessions):
            app = 'A'
            if i != 0:app = 'B'
            self.step.genStep("Add a ACL %s and ACL policy on appliance %s" % (self.acl_name,app))
            sess.execute('access-list %s 10 permit matchstr dst_service:%s' % (self.acl_name, self.saas_application_name))
        time.sleep(3)

    def after(self):
        self.abortOpensslFlows()
        self.step.genStep('Wait for 60 seconds')
        time.sleep(60)
        self.step.genStep('Delete route policy on both appliance')
        deleteRoutePolicies(self.spsessions[0])
        deleteRoutePolicies(self.spsessions[1])
        self.deleteAllACLPolicies()
        assert_true(self.verifyFlowsDetailsPolicySection(priority='default',other_app='no'))

    def test_AVCSaasRemoveAcl(self):
        self.systemVxoaAvcDomainTemp()
