import pytest
from api.common.apmgm_dependency import *
from api.common.temp_dependency import *


pytestmark = [
    pytest.mark.systemtest_vxoa_avc,
    pytest.mark.systemtest_vxoa_avc_geo_inline_route,
    pytest.mark.systemtest_vxoa_avc_geo_inline_route_min_reg,
    pytest.mark.datapath_avc_geo_location,
    pytest.mark.test_avc_geo_location_acl_traffic_to_passthrough_shapped
]
class TestAVCGeoLocationAclTrafficToPassthroughShapped(SystemVxoaAvcDomainTemp,TestCase):
    """
    vxoa-4387:Verify ACL can be used to direct location traffic to Passthrough Shapped
    #Enter a dest GEO Location name in the ACL policy, use the ACL in a route policy, verify it can be used to direct location traffic Passthrough Shapped, check CLI, logs for errors
    author: xkong
    """
    def init(self):
        if self.beyond942:
            self.traffic_to_type = self.drive_data['traffic_to_type'][4]
        elif self.beyond912:
            self.traffic_to_type = self.drive_data['traffic_to_type'][1]
        elif self.beyond9114:
            self.traffic_to_type = self.drive_data['traffic_to_type'][1]
        elif self.beyond9110:
            self.traffic_to_type = self.drive_data['traffic_to_type'][4]
        else:
            self.traffic_to_type = self.drive_data['traffic_to_type'][1]
    def configACLPolicy(self):
        self.step.genStep("Add a ACL %s and ACL policy on appliance B, set dest GEO-Location with %s" % (self.acl_name, self.geo_location))
        self.spsessions[1].execute('access-list %s 10 permit matchstr dst_geo:"%s"' % (self.acl_name,self.geo_location))
        time.sleep(3)

    def configRoutePolicy(self):
        self.step.genStep('Add Route policy on appliance B.')
        deleteRoutePolicies(self.spsessions[1])
        self.spsessions[1].execute('route-map map1 10 match acl %s' % self.acl_name)
        self.spsessions[1].execute('route-map map1 10 set pass-through shaped')
        time.sleep(3)

    def verifyFlowsDetails(self):
        assert_true(self.verifyFlowsDetailsPolicySection(priority='10',other_app='yes'))

    def test_AVCGeoLocationAclTrafficToPassthroughShapped(self):
        self.systemVxoaAvcDomainTemp()
