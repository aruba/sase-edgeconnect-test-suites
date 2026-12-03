import pytest
from api.common.apmgm_dependency import *
from api.common.temp_dependency import *


pytestmark = [
    pytest.mark.systemtest_vxoa_avc,
    pytest.mark.datapath_avc_saas,
    pytest.mark.test_avc_saas_qos_no_acl_traffic_to_traffic_class_per_wan_qos
]
class TestAVCSaasQosTrafficToTrafficClassPerWanQos(SystemVxoaAvcSaasTemp,TestCase):
    """
    vxoa-4559:No ACL, verify QOS can be used to classify the SaaS traffic to a traffic class per WAN QOS
    # Enter a dest SaaS application name in the ACL policy, use the ACL in a QOS policy, select WAN QOS options,
    #verify it can be used to classify the SaaS traffic to a traffic class per WAN QOS, check CLI, logs for errors
    author: xkong
    """
    def configQosPolicy(self):
        for i,sess in enumerate(self.spsessions):
            app = 'A'
            if i != 0:app = 'B'
            deleteQoSPolicies(sess)
            self.step.genStep("Add QOS policy on appliance %s " % ( app))
            sess.execute('qos-map map1 10 match matchstr dst_service:%s' % self.saas_application_name)
            sess.execute('qos-map map1 10 set traffic-class %s lan-qos trust-lan wan-qos trust-lan' % self.traffic_class_number)
        time.sleep(3)

    def configRoutePolicy(self):
        #Add route policy both appliance, so as that flow traffic can pass though tunnel.
        self.step.genStep('Add Route policy on both appliance.')
        for i,sess in enumerate(self.spsessions):
            deleteRoutePolicies(sess)
            sess.execute('route-map map1 10 match matchstr dst_service:"%s"' % self.saas_application_name)
            sess.execute('route-map map1 10 set tunnel %s if-down pass-through' % self.tunnelName[i])
        time.sleep(3)

    def verifyFlowsDetails(self):
        assert_true(self.verifyFlowsDetailsPolicySection(priority='10',other_app='yes', policy='QoS'))

    def after(self):
        opton_list = self.drive_data['wan_dscp_configured']
        # default opton_list[0](trust-lan) has been checked, start from opton_list[1]
        opton_list = self.splitOptons(opton_list[1:])
        for option in opton_list[1:]:
            self.wan_dscp_configured = option
            self.__configQosPolicyByAction(option)
            assert_true(self.verifyFlowsDetailsPolicySection(priority='10',other_app='yes', policy='QoS'))
            self.abortOpensslFlows()
            time.sleep(3)

    def __configQosPolicyByAction(self,option='trust-lan'):
        for i,sess in enumerate(self.spsessions):
            app = 'A'
            if i != 0:app = 'B'
            deleteQoSPolicies(sess)
            self.step.genStep("Select WAN QOS option: %s to add QOS policy on appliance %s " % (option, app))
            sess.execute('qos-map map1 10 match matchstr dst_service:%s' % self.saas_application_name)
            sess.execute('qos-map map1 10 set traffic-class %s lan-qos trust-lan wan-qos %s' % (self.traffic_class_number,option))
        time.sleep(3)

    def test_AVCSaasQosTrafficToTrafficClassPerWanQos(self):
        self.systemVxoaAvcDomainTemp()

