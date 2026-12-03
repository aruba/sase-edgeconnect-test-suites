import pytest
from api.common.apmgm_dependency import *
from api.common.temp_dependency import *


pytestmark = [
    pytest.mark.systemtest_vxoa_avc,
    pytest.mark.systemtest_vxoa_avc_geo_inline_route,
    pytest.mark.datapath_avc_geo_location,
    pytest.mark.test_avc_geo_location_route_policy_traffic_to_destination_tunnel
]
class TestAVCGeoLocationRoutePolicyTrafficToDestinationTunnel(SystemVxoaAvcDomainTemp,TestCase):
    """
    vxoa-4395:Verify route policy can be used to direct location traffic to a tunnel
    #Enter a dest GEO Location name in a route policy, verify it can be used to direct location traffic to a tunnel, check CLI, logs for errors
    author: xkong
    """
    def configRoutePolicy(self):
        self.step.genStep('Add Route policy on both appliance.')
        for i,sess in enumerate(self.spsessions):
            deleteRoutePolicies(sess)
            sess.execute('route-map map1 10 match matchstr dst_geo:"%s"' % self.geo_location)
            sess.execute('route-map map1 10 set tunnel %s if-down pass-through' % self.tunnelName[i])
        time.sleep(3)

    def test_AVCGeoLocationRoutePolicyTrafficToDestinationTunnel(self):
        self.systemVxoaAvcDomainTemp()
