import pytest
from api.common.apmgm_dependency import *
from api.common.temp_dependency import *


pytestmark = [
    pytest.mark.systemtest_vxoa_avc,
    pytest.mark.systemtest_vxoa_avc_domain_inline_route,
    pytest.mark.datapath_avc_domain,
    pytest.mark.test_avc_geo_location_delete_qos_policy
]
class TestAVCGeoLocationDeleteQosPolicyTrafficUsesDefaultTrafficClass(SystemVxoaAvcDomainTemp,TestCase):
    """
    vxoa-4491:Remove Qos which is pass optimized traffic,verify the Geo traffic uses the default traffic class
    #Enter dest Geo name in a QoS policy to classify the Geo traffic, remove Qos, verify the Geo traffic uses the default traffic class
    author: xkong
    """
    def configQosPolicy(self):
        for i,sess in enumerate(self.spsessions):
            app = 'A'
            if i != 0:app = 'B'
            deleteQoSPolicies(sess)
            self.step.genStep('Add QOS policy on appliance %s ' % app)
            sess.execute('qos-map map1 10 match matchstr dst_geo:"%s"' % self.geo_location)
            sess.execute('qos-map map1 10 set traffic-class %s lan-qos trust-lan wan-qos trust-lan' % self.traffic_class_number)
        time.sleep(3)

    def configRoutePolicy(self):
        #Add route policy both appliance, so as that flow traffic can pass though tunnel.
        self.step.genStep('Add Route policy on both appliance.')
        for i,sess in enumerate(self.spsessions):
            deleteRoutePolicies(sess)
            sess.execute('route-map map1 10 match matchstr dst_geo:"%s"' % self.geo_location)
            sess.execute('route-map map1 10 set tunnel %s if-down pass-through' % self.tunnelName[i])
        time.sleep(3)

    def verifyFlowsDetails(self):
        assert_true(self.verifyFlowsDetailsPolicySection(priority='10',other_app='yes', policy='QoS'))

    def after(self):
        self.abortOpensslFlows()
        self.step.genStep('Wait for 60 seconds')
        time.sleep(60)
        self.step.genStep('Delete route policy on both appliance')
        deleteRoutePolicies(self.spsessions[0])
        deleteRoutePolicies(self.spsessions[1])
        deleteQoSPolicies(self.spsessions[0])
        deleteQoSPolicies(self.spsessions[1])
        assert_true(self.verifyFlowsDetailsPolicySection(priority='default',other_app='yes', policy='QoS'))

    def test_AVCGeoLocationDeleteQosPolicyTrafficUsesDefaultTrafficClass(self):
        self.systemVxoaAvcDomainTemp()
