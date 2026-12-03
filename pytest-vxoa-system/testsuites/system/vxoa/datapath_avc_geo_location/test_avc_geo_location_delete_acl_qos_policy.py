import pytest
from api.common.apmgm_dependency import *
from api.common.temp_dependency import *


pytestmark = [
    pytest.mark.systemtest_vxoa_avc,
    pytest.mark.systemtest_vxoa_avc_domain_inline_route,
    pytest.mark.datapath_avc_domain,
    pytest.mark.test_avc_geo_location_delete_acl_qos_policy
]
class TestAVCGeoLocationDeleteAclQosPolicyTrafficUsesDefaultTrafficClass(SystemVxoaAvcDomainTemp,TestCase):
    """
    vxoa-4469:Remove ACL which is pass optimized traffic,verify the Geo traffic uses the default traffic class
    #Enter dest Geo name in the ACL policy, use the ACL in a QoS policy to classify the Geo traffic, remove ACL, verify the Geo traffic uses the default traffic class
    author: xkong
    """
    def configACLPolicy(self):
        for i,sess in enumerate(self.spsessions):
            app = 'A'
            if i != 0:app = 'B'
            self.step.genStep("Add a ACL %s and ACL policy on appliance %s, set dest GEO-Location with %s" % (self.acl_name,app,self.geo_location))
            sess.execute('access-list %s 10 permit matchstr dst_geo:"%s"' % (self.acl_name,self.geo_location))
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
        assert_true(self.verifyFlowsDetailsPolicySection(priority='default',other_app='yes', policy='QoS'))

    def test_AVCGeoLocationDeleteAclQosPolicyTrafficUsesDefaultTrafficClass(self):
        self.systemVxoaAvcDomainTemp()
