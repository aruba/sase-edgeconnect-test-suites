import pytest
from api.common.apmgm_dependency import *
from api.common.temp_dependency import *


pytestmark = [
    pytest.mark.systemtest_vxoa_avc,
    pytest.mark.systemtest_vxoa_avc_domain_inline_route,
    pytest.mark.datapath_avc_domain,
    pytest.mark.test_avc_qos_traffic_to_traffic_class_5
]
class TestAVCQosTrafficToTrafficClass5(SystemVxoaAvcDomainTemp,TestCase):
    """
    vxoa-4236:CLI command:qos-map map1 20 set traffic-class 5 lan-qos trust-lan wan-qos trust-lan
    #  Enter the CLI commands: "qos-map map1 20 comment "test qos", "qos-map map1 20 match acl EkAcl1", "qos-map map1 20 set traffic-class 5 lan-qos trust-lan wan-qos trust-lan
    author: xkong
    """
    def init(self):
        self.traffic_class_number ='5'

    def configACLPolicy(self):
        for i,sess in enumerate(self.spsessions):
            app = 'A'
            if i != 0:app = 'B'
            self.step.genStep("Add a ACL %s and ACL policy on appliance %s, set Domain with %s" % (self.acl_name,app,self.domain))
            sess.execute('access-list %s 10 permit matchstr either_dns:%s' % (self.acl_name,self.domain))
            sess.execute('access-list %s 20 permit matchstr application:dns' % self.acl_name)
        time.sleep(3)

    def configQosPolicy(self):
        for i,sess in enumerate(self.spsessions):
            app = 'A'
            if i != 0:app = 'B'
            deleteQoSPolicies(sess)
            self.step.genStep("Using the acl %s to add QOS policy on appliance %s " % (self.acl_name, app))
            sess.execute('qos-map map1 20 comment "test qos"')
            sess.execute('qos-map map1 20 match acl %s' % self.acl_name)
            sess.execute('qos-map map1 20 set traffic-class %s lan-qos trust-lan wan-qos trust-lan' % self.traffic_class_number)
        time.sleep(3)

    def verifyFlowsDetails(self):
        assert_true(self.verifyFlowsDetailsPolicySection(priority='20',other_app='no', policy='QoS'))

    def test_AVCQosTrafficToTrafficClass5(self):
        self.systemVxoaAvcDomainTemp()
