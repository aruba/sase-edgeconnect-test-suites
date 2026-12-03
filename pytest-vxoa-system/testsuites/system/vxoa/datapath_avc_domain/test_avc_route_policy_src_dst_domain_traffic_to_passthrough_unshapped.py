import pytest
from api.common.apmgm_dependency import *
from api.common.temp_dependency import *


pytestmark = [
    pytest.mark.systemtest_vxoa_avc,
    pytest.mark.systemtest_vxoa_avc_domain_bridge,
    pytest.mark.datapath_avc_domain,
    pytest.mark.test_avc_route_policy_src_dst_domain_traffic_to_passthrough_unshapped
]
class TestAVCRoutePolicySrcDstDomainTrafficToPassthroughUnshapped(SystemVxoaAvcDomainTemp,TestCase):
    """
    vxoa-4326:Verify RP (src and dst domain name) can be used to direct domain traffic to Passthrough Unshaped
    #Enter a src and dst domain name in route policy, verify it can be used to direct domain traffic to Passthrough Unshaped, check CLI, logs for errors
    author: xkong
    """
    def init(self):
        self.traffic_to_type = self.drive_data['traffic_to_type'][2]

    def configRoutePolicy(self):
        self.step.genStep('Add Route policy on appliance B.')
        deleteRoutePolicies(self.spsessions[1])
        self.spsessions[1].execute('route-map map1 10 match matchstr dst_dns:%s' % self.domain)
        self.spsessions[1].execute('route-map map1 10 set pass-through unshaped')
        time.sleep(3)

    def verifyFlowsDetails(self):
        assert_true(self.verifyFlowsDetailsPolicySection(priority='10',other_app='yes'))

    def test_AVCRoutePolicySrcDstDomainTrafficToPassthroughUnshapped(self):
        self.systemVxoaAvcDomainTemp()
