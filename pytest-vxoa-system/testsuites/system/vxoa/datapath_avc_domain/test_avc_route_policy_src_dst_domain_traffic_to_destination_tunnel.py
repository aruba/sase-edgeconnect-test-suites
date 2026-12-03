import pytest
from api.common.apmgm_dependency import *
from api.common.temp_dependency import *


pytestmark = [
    pytest.mark.systemtest_vxoa_avc,
    pytest.mark.systemtest_vxoa_avc_domain_bridge,
    pytest.mark.datapath_avc_domain,
    pytest.mark.test_avc_route_policy_src_dst_domain_traffic_to_destination_tunnel
]
class TestAVCRoutePolicySrcDstDomainTrafficToDestinationTunnel(SystemVxoaAvcDomainTemp,TestCase):
    """
    vxoa-4323:Verify route policy(src and dst domain name) can be used to direct domain traffic to the Dest Tunnel
    #Enter a src and dst domain name in the route policy dialog, verify it can be used to direct domain traffic to the Destination Tunnel, check CLI, logs for errors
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

    def test_AVCRoutePolicySrcDstDomainTrafficToDestinationTunnel(self):
        self.systemVxoaAvcDomainTemp()
