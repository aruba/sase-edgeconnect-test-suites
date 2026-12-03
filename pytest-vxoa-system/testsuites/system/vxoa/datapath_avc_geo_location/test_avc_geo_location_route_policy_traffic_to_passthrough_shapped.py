import pytest
from api.common.apmgm_dependency import *
from api.common.temp_dependency import *


pytestmark = [
    pytest.mark.systemtest_vxoa_avc,
    pytest.mark.systemtest_vxoa_avc_geo_inline_route,
    pytest.mark.datapath_avc_geo_location,
    pytest.mark.test_avc_geo_location_route_policy_traffic_to_passthrough_shapped
]
class TestAVCGeoLocationRoutePolicyTrafficToPassthroughShapped(SystemVxoaAvcDomainTemp,TestCase):
    """
    vxoa-4396:Verify route policy can be used to direct location traffic to Passthrough Shapped
    #Enter a dest GEO Location name in a route policy, verify it can be used to direct location traffic Passthrough Shapped, check CLI, logs for errors
    author: xkong
    """
    def init(self):
        self.traffic_to_type = self.drive_data['traffic_to_type'][1]

    def configRoutePolicy(self):
        self.step.genStep('Add Route policy on appliance B.')
        deleteRoutePolicies(self.spsessions[1])
        self.spsessions[1].execute('route-map map1 10 match matchstr dst_geo:"%s"' % self.geo_location)
        self.spsessions[1].execute('route-map map1 10 set pass-through shaped')
        time.sleep(3)

    def verifyFlowsDetails(self):
        assert_true(self.verifyFlowsDetailsPolicySection(priority='10',other_app='yes'))

    def test_AVCGeoLocationRoutePolicyTrafficToPassthroughShapped(self):
        self.systemVxoaAvcDomainTemp()
