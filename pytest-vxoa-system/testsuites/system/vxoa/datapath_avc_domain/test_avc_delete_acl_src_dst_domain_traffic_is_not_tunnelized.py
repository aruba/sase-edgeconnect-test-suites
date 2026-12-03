import pytest
from api.common.apmgm_dependency import *
from api.common.temp_dependency import *


pytestmark = [
    pytest.mark.systemtest_vxoa_avc,
    pytest.mark.systemtest_vxoa_avc_domain_bridge,
    pytest.mark.datapath_avc_domain,
    pytest.mark.test_avc_delete_acl_src_dst_domain_traffic_is_not_tunnelized
]
class TestAVCDeleteAclSrcDstDomainTrafficIsNotTunnelized(SystemVxoaAvcDomainTemp,TestCase):
    """
    vxoa-4279:Remove ACL(src and dst domain name),verify the traffic is not matched and traffic isn't optimized
    #Enter a domain name in the ACL policy, use the ACL in a route policy to pass optimized traffic, remove ACL, verify the domain traffic is not tunnelized
    author: xkong
    """
    def configACLPolicy(self):
        for i,sess in enumerate(self.spsessions):
            app = 'A'
            if i != 0:app = 'B'
            self.step.genStep("Add a ACL %s and ACL policy on appliance %s, set Domain with %s" % (self.acl_name,app,self.domain))
            sess.execute('access-list %s 10 permit matchstr dst_dns:%s' % (self.acl_name,self.domain))
            sess.execute('access-list %s 20 permit matchstr application:dns' % self.acl_name)
        time.sleep(3)

    def after(self):
        self.abortOpensslFlows()
        self.step.genStep('Wait for 60 seconds')
        time.sleep(60)
        self.step.genStep('Delete route policy on both appliance')
        deleteRoutePolicies(self.spsessions[0])
        deleteRoutePolicies(self.spsessions[1])
        self.deleteAllACLPolicies()
        self.port = '53'
        assert_true(self.verifyFlowsDetailsPolicySection(priority='default',other_app='yes'))

    def test_AVCDeleteAclSrcDstDomainTrafficIsNotTunnelized(self):
        self.systemVxoaAvcDomainTemp()
