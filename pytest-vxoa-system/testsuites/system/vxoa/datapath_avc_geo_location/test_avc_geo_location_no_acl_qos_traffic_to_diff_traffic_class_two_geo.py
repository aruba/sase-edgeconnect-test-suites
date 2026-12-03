import pytest
from api.common.apmgm_dependency import *
from api.common.temp_dependency import *


pytestmark = [
    pytest.mark.systemtest_vxoa_avc,
    pytest.mark.systemtest_vxoa_avc_geo_inline_route,
    pytest.mark.datapath_avc_geo_location,
    pytest.mark.test_avc_geo_location_no_acl_qos_traffic_to_diff_traffic_class_two_geo
]
class TestAVCGeoLocationNoAclQosTrafficToDiffTrafficClassTwoGeo(SystemVxoaAvcDomainTemp,TestCase):
    """
    vxoa-4507:No ACL-verify QOS(2 GEO) can be used to classify the Geo traffic to different traffic classes
    #Using 4 dest port inroute mode lan0, wan0, lan1, wan1, create a tunnel for each wan interface, create 2 Qos policies with different Geo names in each, set Qos policies to specify different traffic classes,
    #verify it can be used to classify the Geo traffic to specific traffic class's per WAN QOS, check CLI, logs for errors
    author: xkong
    """
    def init(self):
        self.lan_dscp_configured = self.drive_data['lan_dscp_configured'][1]
        self.wan_dscp_configured = self.drive_data['lan_dscp_configured'][1]
        self.lan_dscp_configured2 = self.drive_data['lan_dscp_configured'][2]
        self.wan_dscp_configured2 = self.drive_data['lan_dscp_configured'][2]
        self.geo_location2 = self.drive_data['geo_location'][1] #China

    def configQosPolicy(self):
        for i,sess in enumerate(self.spsessions):
            app = 'A'
            if i != 0:app = 'B'
            deleteQoSPolicies(sess)
            self.step.genStep("Add QOS policy with dest Geo %s on appliance %s " % (self.geo_location, app))
            sess.execute('qos-map map1 10 match matchstr dst_geo:"%s"' % self.geo_location)
            sess.execute('qos-map map1 10 set traffic-class 1 lan-qos %s wan-qos %s' %(self.lan_dscp_configured, self.wan_dscp_configured))
            self.step.genStep("Add QOS policy with dest Geo %s on appliance %s " % (self.geo_location2, app))
            sess.execute('qos-map map1 20 match matchstr dst_geo:"%s"' % self.geo_location2)
            sess.execute('qos-map map1 20 set traffic-class 2 lan-qos %s wan-qos %s' %(self.lan_dscp_configured2, self.wan_dscp_configured2))
        time.sleep(3)

    def configRoutePolicy(self):
        self.step.genStep('Add Route policy on both appliance.')
        for i,sess in enumerate(self.spsessions):
            deleteRoutePolicies(sess)
            sess.execute('route-map map1 10 match matchstr dst_geo:"%s"' % self.geo_location)
            sess.execute('route-map map1 10 set tunnel %s if-down pass-through' % self.tunnelName[i])
            sess.execute('route-map map1 20 match matchstr dst_geo:"%s"' % self.geo_location2)
            sess.execute('route-map map1 20 set tunnel %s if-down pass-through' % self.tunnelName[i])
        time.sleep(3)



    def test_AVCGeoLocationNoAclQosTrafficToDiffTrafficClassTwoGeo(self):
        self.systemVxoaAvcDomainTemp()

