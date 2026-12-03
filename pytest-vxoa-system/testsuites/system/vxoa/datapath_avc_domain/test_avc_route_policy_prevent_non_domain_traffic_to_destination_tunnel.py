import pytest
from api.common.apmgm_dependency import *
from api.common.temp_dependency import *


pytestmark = [
    pytest.mark.systemtest_vxoa_avc,
    pytest.mark.systemtest_vxoa_avc_domain_inline_route,
    pytest.mark.systemtest_vxoa_avc_domain_inline_route_min_reg,
    pytest.mark.datapath_avc_domain,
    pytest.mark.test_avc_route_policy_prevent_non_domain_traffic_to_destination_tunnel
]
class TestAVCRoutePolicyPreventNonDomainTrafficToDestTunnel(SystemVxoaAvcDomainTemp,TestCase):
    """
    vxoa-4180:Verify route policy can be used to prevent non domain traffic to the Destination Tunnel
    Neg: Enter a domain name in the route policy, verify it can be used to prevent non domain traffic to the Destination Tunnel, check CLI, logs for errors
    author: xkong
    """
    def init(self):
        self.traffic_to_type = self.drive_data['traffic_to_type'][0 if self.beyond817 else 1]
        self.server_name = self.drive_data['baidu_server'][0]

    def configRoutePolicy(self):
        self.step.genStep('Add Route policy on both appliance.')
        for i,sess in enumerate(self.spsessions):
            deleteRoutePolicies(sess)
            sess.execute('route-map map1 10 match matchstr either_dns:%s' % self.domain)
            sess.execute('route-map map1 10 set tunnel %s if-down pass-through' % self.tunnelName[i])
            sess.execute('route-map map1 20 match matchstr application:dns')
            sess.execute('route-map map1 20 set tunnel %s if-down pass-through' % self.tunnelName[i])
        time.sleep(3)
    
    def verifyFlowsDetails(self):
        assert_true(self.verifyFlowsDetailsPolicySection(priority='default',other_app='yes'))

    def test_AVCRoutePolicyPreventNonDomainTrafficToDestTunnel(self):
        self.systemVxoaAvcDomainTemp()
