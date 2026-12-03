import pytest
from api.common.apmgm_dependency import *
from api.common.temp_dependency import *


pytestmark = [
    pytest.mark.systemtest_vxoa_avc,
    pytest.mark.systemtest_vxoa_avc_domain_inline_route,
    pytest.mark.systemtest_vxoa_avc_domain_inline_route_min_reg,
    pytest.mark.datapath_avc_domain,
    pytest.mark.test_avc_route_policy_traffic_to_passthrough_shapped
]
class TestAVCRoutePolicyTrafficToPassthroughShapped(SystemVxoaAvcDomainTemp,TestCase):
    """
    vxoa-4181:Verify route policy can be used to direct domain traffic to Passthrough Shapped
    Pos: Enter a domain name in the route policy, verify it can be used to direct domain traffic to Passthrough Shapped, check CLI, logs for errors
    author: xkong
    """
    def init(self):
        if self.beyond942:
            self.traffic_to_type = self.drive_data['traffic_to_type'][1]
        if self.beyond912:
            self.traffic_to_type = self.drive_data['traffic_to_type'][4]
        elif self.beyond9114:
            self.traffic_to_type = self.drive_data['traffic_to_type'][4]
        elif self.beyond9110:
            self.traffic_to_type = self.drive_data['traffic_to_type'][1]
        elif self.beyond8360 or self.beyond9100:
            self.traffic_to_type = self.drive_data['traffic_to_type'][4]
        else:
            self.traffic_to_type = self.drive_data['traffic_to_type'][1]

    def configRoutePolicy(self):
        self.step.genStep('Add Route policy on appliance B.')
        deleteRoutePolicies(self.spsessions[1])
        self.spsessions[1].execute('route-map map1 10 match matchstr either_dns:%s' % self.domain)
        self.spsessions[1].execute('route-map map1 10 set pass-through shaped')
        time.sleep(3)

    def verifyFlowsDetails(self):
        assert_true(self.verifyFlowsDetailsPolicySection(priority='10',other_app='yes'))

    def test_AVCRoutePolicyTrafficToPassthroughShapped(self):
        self.systemVxoaAvcDomainTemp()
