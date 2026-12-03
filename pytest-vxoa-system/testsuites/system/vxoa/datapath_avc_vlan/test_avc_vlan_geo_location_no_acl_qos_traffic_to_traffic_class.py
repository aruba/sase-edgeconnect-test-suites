import pytest
from api.common.apmgm_dependency import *
from api.common.temp_dependency import *


pytestmark = [
    pytest.mark.systemtest_vxoa_avc,
    pytest.mark.systemtest_vxoa_avc_geo_inline_route,
    pytest.mark.datapath_avc_vlan,
    pytest.mark.test_avc_vlan_geo_location_no_acl_qos_traffic_to_traffic_class
]
class TestAVCVlanGeoLocationNoAclQosTrafficToTrafficClass(SystemVxoaAvcDomainTemp,TestCase):
    """
    VXOA-27771:Vlan - No ACL - verify Qos can be used to direct location traffic to a tunnel
    #Enter a dest GEO Location name and VLan interface in a QoS policy,
    #verify it can be used to classify the location traffic to a traffic class, check CLI, logs for errors
    author: xkong
    """
    def init(self):
         self.isVLan = True

    def configQosPolicy(self):
        for i,sess in enumerate(self.spsessions):
            deleteQoSPolicies(sess)
            app = 'A'
            if i != 0:
                app = 'B'
                self.step.genStep('Add Qos policy on appliance %s, set dest GEO-Location with %s and interface lan0.%s' % (app, self.geo_location, self.vlan_id))
                sess.execute('qos-map map1 10 match matchstr vlan:lan0.%s,dst_geo:"%s"' % (self.vlan_id, self.geo_location))
            else:
                self.step.genStep("Add route policy on appliance %s, set dest GEO-Location with %s " % (app,self.geo_location))
                sess.execute('qos-map map1 10 match matchstr dst_geo:"%s"' % (self.geo_location))
            sess.execute('qos-map map1 10 set traffic-class %s lan-qos trust-lan wan-qos trust-lan' % self.traffic_class_number)
        time.sleep(3)

    def configRoutePolicy(self):
        self.step.genStep('Add Route policy on both appliance.')
        for i,sess in enumerate(self.spsessions):
            deleteRoutePolicies(sess)
            sess.execute('route-map map1 10 match matchstr dst_geo:"%s"' % self.geo_location)
            sess.execute('route-map map1 10 set tunnel %s if-down pass-through' % self.tunnelName[i])
        time.sleep(3)

    def verifyFlowsDetails(self):
        assert_true(self.verifyFlowsDetailsPolicySection(priority='10',other_app='no', policy='QoS'))

    def test_AVCVlanGeoLocationNoAclQosTrafficToTrafficClass(self):
        self.systemVxoaAvcDomainTemp()
