import pytest
from api.common.apmgm_dependency import *
from api.common.temp_dependency import *


pytestmark = [
    pytest.mark.systemtest_vxoa_avc,
    pytest.mark.systemtest_vxoa_avc_domain_inline_route,
    pytest.mark.datapath_avc_domain,
    pytest.mark.test_avc_qos_no_acl_with_application_traffic_to_traffic_class
]
class TestAVCQosNoAclWithApplicationTrafficToTrafficClass(SystemVxoaAvcDomainTemp,TestCase):
    """
    vxoa-4510:Verify QOS (App "https" and domain) can be used to classify the domain traffic to a traffic class
    #Add an application (https) in a traffic class, enter the TC and domain name in a QOS policy, browse the domain name web page using the application,
    #verify it can be used to classify the domain traffic to a traffic class in flow details, check CLI, logs for errors
    author: xkong
    """
    def init(self):
        self.traffic_class_number ='3'

    def configQosPolicy(self):
        for i,sess in enumerate(self.spsessions):
            app = 'A'
            if i != 0:app = 'B'
            deleteQoSPolicies(sess)
            self.step.genStep("Using the acl %s to add QOS policy on appliance %s " % (self.acl_name, app))
            sess.execute('qos-map map1 10 match matchstr application:%s,either_dns:%s' % (self.app_definition_name, self.domain))
            sess.execute('qos-map map1 10 set traffic-class %s lan-qos trust-lan wan-qos trust-lan' % (self.traffic_class_number))
        time.sleep(3)

    def configRoutePolicy(self):
        #Add route policy both appliance, so as that flow traffic can pass though tunnel.
        self.step.genStep('Add Route policy on both appliance.')
        for i,sess in enumerate(self.spsessions):
            deleteRoutePolicies(sess)
            sess.execute('route-map map1 10 match matchstr either_dns:%s' % self.domain)
            sess.execute('route-map map1 10 set tunnel %s if-down pass-through' % self.tunnelName[i])
            sess.execute('route-map map1 20 match matchstr application:dns')
            sess.execute('route-map map1 20 set tunnel %s if-down pass-through' % self.tunnelName[i])
        time.sleep(3)

    def verifyFlowsDetails(self):
        assert_true(self.verifyFlowsDetailsPolicySection(priority='10',other_app='no', policy='QoS'))

    def test_AVCQosNoAclWithApplicationTrafficToTrafficClass(self):
        self.systemVxoaAvcDomainTemp()
