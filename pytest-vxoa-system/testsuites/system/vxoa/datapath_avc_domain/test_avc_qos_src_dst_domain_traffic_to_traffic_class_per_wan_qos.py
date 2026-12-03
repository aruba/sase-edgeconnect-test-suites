import pytest
from api.common.apmgm_dependency import *
from api.common.temp_dependency import *


pytestmark = [
    pytest.mark.systemtest_vxoa_avc,
    pytest.mark.systemtest_vxoa_avc_domain_bridge,
    pytest.mark.datapath_avc_domain,
    pytest.mark.test_avc_qos_src_dst_domain_traffic_to_traffic_class_per_wan_qos
]
class TestAVCQosSrcDstDomainTrafficToTrafficClassPerWanQos(SystemVxoaAvcDomainTemp,TestCase):
    """
    vxoa-4356:Verify QOS(src&dst) can be used to classify the domain traffic to a traffic class per WAN QOS
    #Enter a src and dst domain name in the ACL policy, use the ACL in a QOS policy, select WAN QOS options,  verify it can be used to classify the domain traffic to a traffic class per WAN QOS, check CLI, logs for errors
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
        assert_true(self.verifyFlowsDetailsPolicySection(priority='10',other_app='no', policy='QoS'))

    def after(self):
        opton_list = self.drive_data['wan_dscp_configured']
        # default opton_list[0](trust-lan) has been checked, start from opton_list[1]
        opton_list = self.splitOptons(opton_list[1:])
        for option in opton_list:
            self.wan_dscp_configured = str(option)
            self.__configQosPolicyByAction(option)
            assert_true(self.verifyFlowsDetailsPolicySection(priority='10',other_app='no', policy='QoS'))
            self.abortOpensslFlows()
            time.sleep(5)

    def __configQosPolicyByAction(self,option='trust-lan'):
        for i,sess in enumerate(self.spsessions):
            app = 'A'
            if i != 0:app = 'B'
            deleteQoSPolicies(sess)
            self.step.genStep("Select WAN QOS option: %s to add QOS policy on appliance %s " % (option, app))
            sess.execute('qos-map map1 10 match acl %s' % self.acl_name)
            sess.execute('qos-map map1 10 set traffic-class %s lan-qos trust-lan wan-qos %s' % (self.traffic_class_number,option))
        time.sleep(3)

    def test_AVCQosSrcDstDomainTrafficToTrafficClassPerWanQos(self):
        self.systemVxoaAvcDomainTemp()

