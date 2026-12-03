import pytest
from api.common.apmgm_dependency import *
from api.common.temp_dependency import *


pytestmark = [
    pytest.mark.systemtest_vxoa_avc,
    pytest.mark.systemtest_vxoa_avc_domain_inline_route,
    pytest.mark.systemtest_vxoa_avc_domain_inline_route_min_reg,
    pytest.mark.datapath_avc_domain,
    pytest.mark.test_avc_route_policy_with_regex_subset_start_match
]
class TestAVCRoutePolicyWithRegexSubsetStartMatch(SystemVxoaAvcDomainTemp,TestCase):
    """
    vxoa-4189:Domain name using regex subset *,verify route policy can be used to direct domain traffic to tunnel
    #Enter a domain name using regex subset: * in the route policy, verify it can be used to direct domain traffic to a tunnel, check CLI, logs for errors
    author: xkong
    """
    def configRoutePolicy(self):
        self.step.genStep('Add Route policy on both appliance.')
        for i,sess in enumerate(self.spsessions):
            deleteRoutePolicies(sess)
            sess.execute('route-map map1 10 match matchstr either_dns:*')
            sess.execute('route-map map1 10 set tunnel %s if-down pass-through' % self.tunnelName[i])
            sess.execute('route-map map1 20 match matchstr application:dns')
            sess.execute('route-map map1 20 set tunnel %s if-down pass-through' % self.tunnelName[i])
        time.sleep(3)

    def test_AVCRoutePolicyWithRegexSubsetStartMatch(self):
        self.systemVxoaAvcDomainTemp()
