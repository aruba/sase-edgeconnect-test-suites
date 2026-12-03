import pytest
from api.common.apmgm_dependency import *
from api.common.temp_dependency import *


pytestmark = [
    pytest.mark.systemtest_vxoa_avc,
    pytest.mark.systemtest_vxoa_avc_geo_inline_route,
    pytest.mark.datapath_avc_geo_location,
    pytest.mark.test_avc_geo_location_delete_route_policy_traffic_is_not_tunnelized
]
class TestAVCGeoDeleteRoutePolicyTrafficIsNotTunnelized(SystemVxoaAvcDomainTemp,TestCase):
    """
    vxoa-4402:Remove route policy which is pass optimized traffic,verify the location traffic is not tunnel
    #Enter dest Geo name in the ACL policy, use the ACL in a route policy to pass optimized traffic, remove ACL, verify the Geo traffic is not matched and traffic isn't optimized
    author: xkong
    """
    def configACLPolicy(self):
        for i,sess in enumerate(self.spsessions):
            app = 'A'
            if i != 0:app = 'B'
            self.step.genStep("Add a ACL %s and ACL policy on appliance %s, set dest GEO-Location with %s" % (self.acl_name, app, self.geo_location))
            sess.execute('access-list %s 10 permit matchstr dst_geo:"%s"' % (self.acl_name,self.geo_location))
        time.sleep(3)

    def after(self):
        self.abortOpensslFlows()
        self.step.genStep('Wait for 60 seconds')
        time.sleep(60)
        self.step.genStep('Delete route policy on both appliance')
        deleteRoutePolicies(self.spsessions[0])
        deleteRoutePolicies(self.spsessions[1])
        self.deleteAllACLPolicies()
        assert_true(self.verifyFlowsDetailsPolicySection(priority='default',other_app='yes'))

    def test_AVCGeoDeleteRoutePolicyTrafficIsNotTunnelized(self):
        self.systemVxoaAvcDomainTemp()
