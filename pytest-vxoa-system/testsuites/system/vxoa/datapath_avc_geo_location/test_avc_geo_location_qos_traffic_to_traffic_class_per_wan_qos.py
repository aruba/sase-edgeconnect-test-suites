import pytest
from api.common.apmgm_dependency import *
from api.common.temp_dependency import *


pytestmark = [
    pytest.mark.systemtest_vxoa_avc,
    pytest.mark.systemtest_vxoa_avc_geo_inline_route,
    pytest.mark.datapath_avc_geo_location,
    pytest.mark.test_avc_geo_location_qos_traffic_to_traffic_class_per_wan_qos
]
class TestAVCGeoLocationQosTrafficToTrafficClassPerWanQos(SystemVxoaAvcDomainTemp,TestCase):
    """
    vxoa-4467:Verify QOS can be used to classify the location traffic to a traffic class per WAN QOS
    #Enter a dest GEO Location name in the ACL policy, use the ACL in a QOS policy, select WAN QOS options,  verify it can be used to classify the location traffic to a traffic class per WAN QOS, check CLI, logs for errors
    author: xkong
    """
    def configACLPolicy(self):
        for i,sess in enumerate(self.spsessions):
            app = 'A'
            if i != 0:app = 'B'
            self.step.genStep("Add a ACL %s and ACL policy on appliance %s, set dest GEO-Location with %s" % (self.acl_name,app,self.geo_location))
            sess.execute('access-list %s 10 permit matchstr dst_geo:"%s"' % (self.acl_name,self.geo_location))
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
            self.wan_dscp_configured = option
            self.__configQosPolicyByAction(option)
            assert_true(self.verifyFlowsDetailsPolicySection(priority='10',other_app='no', policy='QoS'))
            self.abortOpensslFlows()
            time.sleep(3)

    def __configQosPolicyByAction(self,option='trust-lan'):
        for i,sess in enumerate(self.spsessions):
            app = 'A'
            if i != 0:app = 'B'
            deleteQoSPolicies(sess)
            self.step.genStep("Select WAN QOS option: %s to add QOS policy on appliance %s " % (option, app))
            sess.execute('qos-map map1 10 match acl %s' % self.acl_name)
            sess.execute('qos-map map1 10 set traffic-class %s lan-qos trust-lan wan-qos %s' % (self.traffic_class_number,option))
        time.sleep(3)

    def test_AVCGeoLocationQosTrafficToTrafficClassPerWanQos(self):
        self.systemVxoaAvcDomainTemp()

