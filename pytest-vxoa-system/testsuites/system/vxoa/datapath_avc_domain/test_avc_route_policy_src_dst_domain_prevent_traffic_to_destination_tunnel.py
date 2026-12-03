import pytest
from api.common.apmgm_dependency import *
from api.common.temp_dependency import *


pytestmark = [
    pytest.mark.systemtest_vxoa_avc,
    pytest.mark.systemtest_vxoa_avc_domain_bridge,
    pytest.mark.datapath_avc_domain,
    pytest.mark.test_avc_route_policy_src_dst_domain_prevent_traffic_to_destination_tunnel
]
class TestAVCRoutePolicySrcDstDomainPreventTrafficToDestTunnel(SystemVxoaAvcDomainTemp,TestCase):
    """
    vxoa-4324:Verify route policy(src and dst domain name) can be used to prevent domain traffic to the tunnel
    #Neg: Enter a src and dst domain name in the route policy, verify it can be used to prevent domain traffic to the Destination Tunnel, check CLI, logs for errors
    author: xkong
    """
    def configRoutePolicy(self):
        self.step.genStep('Add Route policy on both appliance.')
        for i,sess in enumerate(self.spsessions):
            deleteRoutePolicies(sess)
            sess.execute('route-map map1 10 match matchstr dst_dns:%s' % self.domain)
            sess.execute('route-map map1 10 set tunnel %s if-down pass-through' % self.tunnelName[i])
            sess.execute('route-map map1 20 match matchstr application:dns')
            sess.execute('route-map map1 20 set tunnel %s if-down pass-through' % self.tunnelName[i])
        time.sleep(3)

    def after(self):
        self.abortOpensslFlows()
        self.step.genStep('Wait for 30 seconds')
        time.sleep(30)
        self.traffic_to_type = self.drive_data['traffic_to_type'][1]
        self.server_name = self.drive_data['baidu_server'][0]
        assert_true(self.verifyFlowsDetailsPolicySection(priority='default',other_app='yes'))

    def test_AVCRoutePolicySrcDstDomainPreventTrafficToDestTunnel(self):
        self.systemVxoaAvcDomainTemp()
