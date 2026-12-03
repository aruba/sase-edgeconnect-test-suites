import pytest
from api.common.apmgm_dependency import *
from api.common.temp_dependency import *


pytestmark = [
    pytest.mark.systemtest_vxoa_avc,
    pytest.mark.systemtest_vxoa_avc_domain_inline_route,
    pytest.mark.datapath_avc_domain,
    pytest.mark.test_avc_qos_no_acl_traffic_to_traffic_class_2
]
class TestAVCQosNoAclTrafficToTrafficClass2(SystemVxoaAvcDomainTemp,TestCase):
    """
    vxoa-4249:CLI command:qos-map map1 20 set traffic-class 2 lan-qos af13 wan-qos af31
    # Enter the CLI command: "qos-map map1 20 comment "dns agora", "qos-map map1 20 match matchstr protocol:tcp,either_dns:*agoracom*", "qos-map map1 20 set traffic-class 2 lan-qos af13 wan-qos af31", verify on the Web UI
    author: xkong
    """
    def init(self):
        self.traffic_class_number ='2'
        # af13
        self.lan_dscp_configured = self.drive_data['lan_dscp_configured'][4]
        # af31
        self.wan_dscp_configured = self.drive_data['lan_dscp_configured'][8]

    def configQosPolicy(self):
        for i,sess in enumerate(self.spsessions):
            app = 'A'
            if i != 0:app = 'B'
            deleteQoSPolicies(sess)
            self.step.genStep("Using the acl %s to add QOS policy on appliance %s " % (self.acl_name, app))
            sess.execute('qos-map map1 20 comment "dns agora"')
            sess.execute('qos-map map1 20 match matchstr protocol:tcp,either_dns:%s' % self.domain)
            sess.execute('qos-map map1 20 set traffic-class %s lan-qos %s wan-qos %s' % (self.traffic_class_number, self.lan_dscp_configured, self.wan_dscp_configured))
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
        assert_true(self.verifyFlowsDetailsPolicySection(priority='20',other_app='no', policy='QoS'))

    def test_AVCQosNoAclTrafficToTrafficClass2(self):
        self.systemVxoaAvcDomainTemp()
