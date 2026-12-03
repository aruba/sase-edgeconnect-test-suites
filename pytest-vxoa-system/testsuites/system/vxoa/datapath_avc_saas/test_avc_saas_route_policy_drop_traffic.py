import pytest
from api.common.apmgm_dependency import *
from api.common.temp_dependency import *


pytestmark = [
    pytest.mark.systemtest_vxoa_avc,
    pytest.mark.datapath_avc_saas,
    pytest.mark.test_avc_saas_route_policy_drop_traffic
]
class TestAVCSaasRoutePolicyDropTraffic(SystemVxoaAvcSaasTemp,TestCase):
    """
    vxoa-4549:Verify route policy can be used to drop the SaaS traffic
    #Enter a dest SaaS application name in the route policy, verify it can be used to drop the SaaS traffic, check CLI, logs for errors
    author: xkong
    """
    def init(self):
        self.traffic_to_type = self.drive_data['traffic_to_type'][3]

    def configRoutePolicy(self):
        self.step.genStep('Add Route policy on appliance A.')
        deleteRoutePolicies(self.spsessions[1])
        self.spsessions[0].execute('route-map map1 10 match matchstr dst_service:%s' % self.saas_application_name)
        self.spsessions[0].execute('route-map map1 10 set drop')
        time.sleep(3)

    def verifyFlowsDetails(self):
        assert_true(self.verifyFlowsDetailsPolicySection(priority='10',other_app='no'))

    def test_AVCSaasRoutePolicyDropTraffic(self):
        self.systemVxoaAvcDomainTemp()
