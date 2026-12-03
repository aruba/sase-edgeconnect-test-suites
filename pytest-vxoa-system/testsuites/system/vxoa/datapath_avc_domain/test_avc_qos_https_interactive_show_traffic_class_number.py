import pytest
from api.common.apmgm_dependency import *
from api.common.temp_dependency import *


pytestmark = [
    pytest.mark.systemtest_vxoa_avc,
    pytest.mark.systemtest_vxoa_avc_domain_inline_route,
    pytest.mark.systemtest_vxoa_avc_domain_inline_route_min_reg,
    pytest.mark.datapath_avc_domain,
    pytest.mark.test_avc_qos_https_interactive_show_traffic_class_number
]
class TestAVCQosHttpsInteractiveShowTrafficClassNumber(SystemVxoaAvcDomainTemp,TestCase):
    """
    vxoa-4216:Http(s) in a traffic class as interactive,verify QoS details shows the correct traffic class numbers
    Enter a domain name in the ACL policy, put http and https in a traffic class as interactive, use the ACL in a route policy,
    verify the flows details that QoS shows the correct traffic class number
    author: xkong
    """
    def init(self):
        self.traffic_class_number = '3'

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
            self.step.genStep("Put https in a traffic class as interactive to add QOS policy on appliance %s " % app)
            sess.execute('qos-map map1 10 match matchstr application:%s' % self.app_definition_name)
            sess.execute('qos-map map1 10 set traffic-class %s lan-qos trust-lan wan-qos trust-lan' % self.traffic_class_number )
        time.sleep(3)

    def verifyFlowsDetails(self):
        assert_true(self.verifyFlowsDetailsPolicySection(priority='10',other_app='no', policy='QoS'))

    def after(self):
        self.traffic_class_number = '1'
        for i,sess in enumerate(self.spsessions):
            app = 'A'
            if i != 0:app = 'B'
            deleteQoSPolicies(sess)
            self.step.genStep("Put http in a traffic class as interactive to add QOS policy on appliance %s " % app)
            sess.execute('qos-map map1 10 match matchstr application:%s' % self.app_definition_name)
            sess.execute('qos-map map1 10 set traffic-class %s lan-qos trust-lan wan-qos trust-lan' % self.traffic_class_number )
        time.sleep(3)

        assert_true(self.verifyFlowsDetailsPolicySection(priority='10',other_app='no', policy='QoS'))

    def test_AVCQosHttpsInteractiveShowTrafficClassNumber(self):
        self.systemVxoaAvcDomainTemp()
