import pytest
from api.common.apmgm_dependency import *
from api.common.temp_dependency import *


pytestmark = [
    pytest.mark.systemtest_vxoa_avc,
    pytest.mark.systemtest_vxoa_avc_domain_bridge,
    pytest.mark.datapath_avc_domain,
    pytest.mark.test_avc_opt_acl_src_dst_domain_traffic_remove_acl
]
class TestAVCOptAclSrcDstDomainTrafficRemoveAcl(SystemVxoaAvcDomainTemp,TestCase):
    """
    vxoa-4338 : ACL-Set default opt rule to verify the domain traffic is accelerated, then remove the ACL
    #Enter src and dst domain name in the ACL policy, use the ACL in a Opt policy to accelerate traffic, verify the domain traffic is accelerated, remove the ACL, verify the trafffic isn't accelerated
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

    def configOptPolicy(self):
        for i,sess in enumerate(self.spsessions):
            app = 'A'
            if i != 0:app = 'B'
            deleteOptPolicies(sess)
            self.step.genStep("Using the acl %s to add Opt policy on appliance %s " % (self.acl_name, app))
            sess.execute('opt-map map1 10 match acl %s' % self.acl_name)
            self.step.genStep('Set default opt rule to check whether traffic is accelerated or not')
            sess.execute('opt-map map1 10 set protocol-specific none network-memory balanced payload enable header enable tcp enable')
        time.sleep(3)

    def verifyFlowsDetails(self):
        self.header_compression = 'Yes'
        self.payload_compression = 'Yes'
        self.payload_compression = 'Yes'
        self.tcp_accel_configured = 'Yes'
        self.tcp_accel = 'Yes'
        assert_true(self.verifyFlowsDetailsPolicySection(priority='10', other_app='no', policy='Optimization'))

    def after(self):
        self.step.genStep('Restore some settings to remove the ACL')
        self.abortOpensslFlows()
        self.step.genStep('Wait for 60 seconds')
        time.sleep(60)
        self.step.genStep('Delete route policy on both appliance')
        deleteRoutePolicies(self.spsessions[0])
        deleteRoutePolicies(self.spsessions[1])
        deleteOptPolicies(self.spsessions[0])
        deleteOptPolicies(self.spsessions[1])
        self.deleteAllACLPolicies()
        if not self.beyond817: self.tcp_accel = 'No'
        assert_true(self.verifyFlowsDetailsPolicySection(priority='default', other_app='yes', policy='Optimization'))

    def test_AVCOptAclSrcDstDomainTrafficRemoveAcl(self):
        self.systemVxoaAvcDomainTemp()
