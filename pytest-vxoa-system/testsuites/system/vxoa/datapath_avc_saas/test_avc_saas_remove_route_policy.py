import pytest
from api.common.apmgm_dependency import *
from api.common.temp_dependency import *


pytestmark = [
    pytest.mark.systemtest_vxoa_avc,
    pytest.mark.datapath_avc_saas,
    pytest.mark.test_avc_saas_remove_route_policy
]
class TestAVCSaasRemoveRoutePolicy(SystemVxoaAvcSaasTemp,TestCase):
    """
    vxoa-4551:Remove route policy, verify the SaaS traffic is not matched and traffic isn't optimized
    #Enter dest SaaS name in the route policy to pass optimized traffic, remove RPL, verify the SaaS traffic is not matched and traffic isn't optimized
    author: xkong
    """
    def configRoutePolicy(self):
        self.step.genStep('Add Route policy on both appliance.')
        for i,sess in enumerate(self.spsessions):
            deleteRoutePolicies(sess)
            sess.execute('route-map map1 10 match matchstr dst_service:%s' % self.saas_application_name)
            sess.execute('route-map map1 10 set tunnel %s if-down pass-through' % self.tunnelName[i])
        time.sleep(3)

    def after(self):
        self.abortOpensslFlows()
        self.step.genStep('Wait for 60 seconds')
        time.sleep(60)
        self.step.genStep('Delete route policy on both appliance')
        deleteRoutePolicies(self.spsessions[0])
        deleteRoutePolicies(self.spsessions[1])
        assert_true(self.verifyFlowsDetailsPolicySection(priority='default',other_app='no'))

    def test_AVCSaasRemoveRoutePolicy(self):
        self.systemVxoaAvcDomainTemp()
