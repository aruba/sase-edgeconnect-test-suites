import pytest
from api.common.apmgm_dependency import *
from api.common.temp_dependency import *


pytestmark = [
    pytest.mark.systemtest_vxoa_avc,
    pytest.mark.systemtest_vxoa_avc_domain_bridge,
    pytest.mark.datapath_avc_domain,
    pytest.mark.test_avc_delete_route_policy_src_dst_domain_traffic_is_not_tunnelized
]
class TestAVCDeleteRoutePolicySrcDstDomainTrafficIsNotTunnelized(SystemVxoaAvcDomainTemp,TestCase):
    """
    vxoa-4331:Remove RP (src and dst domain name),verify the traffic is not matched and traffic isn't optimized
    #Enter dest domain name in route policy to pass optimized traffic, remove ACL, verify the domain traffic is not matched and traffic isn't optimized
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
        self.step.genStep('Wait for 60 seconds')
        time.sleep(60)
        self.step.genStep('Delete route policy on both appliance')
        deleteRoutePolicies(self.spsessions[0])
        deleteRoutePolicies(self.spsessions[1])
        assert_true(self.verifyFlowsDetailsPolicySection(priority='default',other_app='yes'))

    def test_AVCDeleteRoutePolicySrcDstDomainTrafficIsNotTunnelized(self):
        self.systemVxoaAvcDomainTemp()
