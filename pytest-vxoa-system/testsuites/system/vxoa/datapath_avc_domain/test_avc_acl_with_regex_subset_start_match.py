import pytest
from api.common.apmgm_dependency import *
from api.common.temp_dependency import *


pytestmark = [
    pytest.mark.systemtest_vxoa_avc,
    pytest.mark.systemtest_vxoa_avc_domain_inline_route,
    pytest.mark.datapath_avc_domain,
    pytest.mark.systemtest_vxoa_avc_domain_inline_route_min_reg,
    pytest.mark.test_avc_acl_with_regex_subset_start_match
]
class TestAVCAclWithRegexSubsetStartMatch(SystemVxoaAvcDomainTemp,TestCase):
    """
    vxoa-4156:Domain name using regex subset *,verify ACL can be used to direct domain traffic to a tunnel
    #Enter a domain name using regex subset * in the ACL policy, use the ACL in a route policy, verify it can be used to direct domain traffic to a tunnel, check CLI, logs for errors
    author: xkong
    """
    def configACLPolicy(self):
        for i,sess in enumerate(self.spsessions):
            app = 'A'
            if i != 0:app = 'B'
            self.step.genStep("Add a ACL policy rule on appliance %s, set Domain with regex subset *" % app)
            sess.execute('access-list %s 10 permit matchstr either_dns:*' % self.acl_name)
            sess.execute('access-list %s 20 permit matchstr application:dns' % self.acl_name)
        time.sleep(3)

    def test_AVCAclWithRegexSubsetStartMatch(self):
        self.systemVxoaAvcDomainTemp()
