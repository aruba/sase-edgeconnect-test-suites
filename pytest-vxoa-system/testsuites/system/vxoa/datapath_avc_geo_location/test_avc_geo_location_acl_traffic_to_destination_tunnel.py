import pytest
from api.common.apmgm_dependency import *
from api.common.temp_dependency import *


pytestmark = [
    pytest.mark.systemtest_vxoa_avc,
    pytest.mark.systemtest_vxoa_avc_geo_inline_route,
    pytest.mark.datapath_avc_geo_location,
    pytest.mark.test_avc_geo_location_acl_traffic_to_destination_tunnel
]
class TestAVCGeoLocationAclTrafficToDestinationTunnel(SystemVxoaAvcDomainTemp,TestCase):
    """
    vxoa-4386:Verify ACL can be used to direct location traffic to a tunnel
    #Enter a dest GEO Location name in the ACL policy, use the ACL in a route policy, verify it can be used to direct location traffic to a tunnel, check CLI, logs for errors
    author: xkong
    """
    def configACLPolicy(self):
        for i,sess in enumerate(self.spsessions):
            app = 'A'
            if i != 0:app = 'B'
            self.step.genStep("Add a ACL %s and ACL policy on appliance %s, set dest GEO-Location with %s" % (self.acl_name, app, self.geo_location))
            sess.execute('access-list %s 10 permit matchstr dst_geo:"%s"' % (self.acl_name,self.geo_location))
        time.sleep(3)

    def test_AVCGeoLocationAclTrafficToDestinationTunnel(self):
        self.systemVxoaAvcDomainTemp()
