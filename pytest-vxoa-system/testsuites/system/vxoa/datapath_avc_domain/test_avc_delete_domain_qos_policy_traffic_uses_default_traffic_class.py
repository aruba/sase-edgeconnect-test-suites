import pytest
from api.common.apmgm_dependency import *
from api.common.temp_dependency import *


pytestmark = [
    pytest.mark.systemtest_vxoa_avc,
    pytest.mark.systemtest_vxoa_avc_domain_inline_route,
    pytest.mark.datapath_avc_domain,
    pytest.mark.test_avc_delete_domain_qos_policy_traffic_uses_default_traffic_class
]
class TestAVCDeleteDomainQosPolicyTrafficUsesDefaultTrafficClass(SystemVxoaAvcDomainTemp,TestCase):
    """
    vxoa-4247:Remove the domain names, verify the domain traffic is set to default traffic class
    # Enter a domain name in the QoS policy to classify the domain traffic, remove the domain names, verify the domain traffic is set to default traffic class and default set actions trust-lan
    author: xkong
    """
    def configQosPolicy(self):
        for i,sess in enumerate(self.spsessions):
            app = 'A'
            if i != 0:app = 'B'
            deleteQoSPolicies(sess)
            self.step.genStep("Add QOS policy on appliance %s " % (app))
            sess.execute('qos-map map1 10 match matchstr either_dns:%s' % self.domain)
            sess.execute('qos-map map1 10 set traffic-class 1 lan-qos trust-lan wan-qos trust-lan')
        time.sleep(3)

    def configRoutePolicy(self):
        #Add route policy both appliance, so as that flow traffic can pass though tunnel.
        self.step.genStep('Add Route policy on both appliance.')
        for i,sess in enumerate(self.spsessions):
            deleteRoutePolicies(sess)
            sess.execute('route-map map1 10 match matchstr either_dns:%s' % self.domain)
            sess.execute('route-map map1 10 set tunnel %s if-down pass-through' % self.tunnelName[i])
        time.sleep(3)

    def verifyFlowsDetails(self):
        assert_true(self.verifyFlowsDetailsPolicySection(priority='10',other_app='yes', policy='QoS'))

    def after(self):
        self.abortOpensslFlows()
        self.step.genStep('Wait for 30 seconds')
        time.sleep(30)
        deleteQoSPolicies(self.spsessions[0])
        deleteQoSPolicies(self.spsessions[1])
        assert_true(self.verifyFlowsDetailsPolicySection(priority='default',other_app='yes', policy='QoS'))

    def test_AVCDeleteDomainQosPolicyTrafficUsesDefaultTrafficClass(self):
        self.systemVxoaAvcDomainTemp()
