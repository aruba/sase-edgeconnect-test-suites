import pytest
from api.common.apmgm_dependency import *
from api.common.temp_dependency import *


pytestmark = [
    pytest.mark.systemtest_vxoa_avc,
    pytest.mark.systemtest_vxoa_avc_domain_inline_route,
    pytest.mark.datapath_avc_domain,
    pytest.mark.test_avc_qos_no_acl_traffic_to_traffic_class_per_wan_qos_be
]
class TestAVCNoAclTrafficToTrafficClassPerWanQosBe(SystemVxoaAvcDomainTemp,TestCase):
    """
    vxoa-4246:Select a WAN QOS options (be),verify classify the domain traffic to a traffic class per WAN QOS
    # Enter a domain name in the QOS policy, select WAN QOS options,  verify it can be used to classify the domain traffic to a traffic class per WAN QOS, check CLI, logs for errors
    author: xkong
    """
    def init(self):
        self.wan_dscp_configured = self.drive_data['wan_dscp_configured'][1]

    def configQosPolicy(self):
        for i,sess in enumerate(self.spsessions):
            app = 'A'
            if i != 0:app = 'B'
            deleteQoSPolicies(sess)
            self.step.genStep("Add QOS policy and select a WAN QOS options (be) on appliance %s " % (app))
            sess.execute('qos-map map1 10 match matchstr either_dns:%s' % self.domain)
            sess.execute('qos-map map1 10 set traffic-class 1 lan-qos trust-lan wan-qos %s' % self.wan_dscp_configured)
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
        assert_true(self.verifyFlowsDetailsPolicySection(priority='10',other_app='no', policy='QoS'))

    def test_AVCQosNoAclTrafficToTrafficClassPerWanQosBe(self):
        self.systemVxoaAvcDomainTemp()

