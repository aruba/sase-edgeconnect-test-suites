import pytest
from api.common.apmgm_dependency import *
from api.common.temp_dependency import *


pytestmark = [
    pytest.mark.systemtest_vxoa_avc,
    pytest.mark.datapath_avc_saas,
    pytest.mark.test_avc_saas_route_policy_traffic_to_destination_tunnel
]
class TestAVCSaasRoutePolicyTrafficToDestinationTunnel(SystemVxoaAvcSaasTemp,TestCase):
    """
    vxoa-4544:Verify route policy can be used to direct SaaS traffic to a tunnel
    #Enter a dest SaaS application name in the route policy, verify it can be used to direct SaaS traffic to a tunnel, check CLI, logs for errors
    author: xkong
    """
    def configRoutePolicy(self):
        self.step.genStep('Add Route policy on both appliance.')
        for i,sess in enumerate(self.spsessions):
            deleteRoutePolicies(sess)
            sess.execute('route-map map1 10 match matchstr dst_service:%s' % self.saas_application_name)
            sess.execute('route-map map1 10 set tunnel %s if-down pass-through' % self.tunnelName[i])
        time.sleep(3)

    def test_AVCSaasRoutePolicyTrafficToDestinationTunnel(self):
        self.systemVxoaAvcDomainTemp()
