import pytest
from api.common.apmgm_dependency import *
from api.common.temp_dependency import *


pytestmark = [
    pytest.mark.systemtest_vxoa_avc,
    pytest.mark.systemtest_vxoa_avc_domain_bridge,
    pytest.mark.datapath_avc_domain,
    pytest.mark.test_avc_delete_acl_qos_policy_src_dst_domain
]
class TestAVCDeleteAclQosPolicySrcDstDomainTrafficUsesDefaultTrafficClass(SystemVxoaAvcDomainTemp,TestCase):
    """
    vxoa-4359:Remove ACL(src and dst domain name),verify the domain traffic is not matched/classified
    #Enter src and dst domain name in the ACL policy, use the ACL in a QoS policy to classify the domain traffic, remove ACL, verify the domain traffic is not matched/classified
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

    def configQosPolicy(self):
        for i,sess in enumerate(self.spsessions):
            app = 'A'
            if i != 0:app = 'B'
            deleteQoSPolicies(sess)
            self.step.genStep("Using the acl %s to add QOS policy on appliance %s " % (self.acl_name, app))
            sess.execute('qos-map map1 10 match acl %s' % self.acl_name)
            sess.execute('qos-map map1 10 set traffic-class %s lan-qos trust-lan wan-qos trust-lan' % self.traffic_class_number)
        time.sleep(3)

    def verifyFlowsDetails(self):
        assert_true(self.verifyFlowsDetailsPolicySection(priority='10',other_app='yes', policy='QoS'))

    def after(self):
        self.abortOpensslFlows()
        self.step.genStep('Wait for 60 seconds')
        time.sleep(60)
        self.step.genStep('Delete route policy on both appliance')
        deleteRoutePolicies(self.spsessions[0])
        deleteRoutePolicies(self.spsessions[1])
        deleteQoSPolicies(self.spsessions[0])
        deleteQoSPolicies(self.spsessions[1])
        self.deleteAllACLPolicies()
        self.port = '53'
        assert_true(self.verifyFlowsDetailsPolicySection(priority='default',other_app='yes', policy='QoS'))

    def test_AVCDeleteAclQosPolicySrcDstDomainTrafficUsesDefaultTrafficClass(self):
        self.systemVxoaAvcDomainTemp()
