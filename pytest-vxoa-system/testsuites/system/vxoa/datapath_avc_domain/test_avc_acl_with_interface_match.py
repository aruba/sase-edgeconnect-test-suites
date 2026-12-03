import pytest
from api.common.apmgm_dependency import *
from api.common.temp_dependency import *


pytestmark = [
    pytest.mark.systemtest_vxoa_avc,
    pytest.mark.systemtest_vxoa_avc_domain_inline_route,
    pytest.mark.systemtest_vxoa_avc_domain_inline_route_min_reg,
    pytest.mark.datapath_avc_domain,
    pytest.mark.test_avc_acl_with_interface_match
]
class TestAVCAclWithInterfaceMatch(SystemVxoaAvcDomainTemp,TestCase):
    """
    vxoa-4155:ACL use:Interface,verify ACL fields: Interface
    # Enter a domain name and Interface in the ACL policy, use the ACL in a route policy, verify, ACL fields: Interface, check CLI, logs for errors
    author: xkong
    """
    def configACLPolicy(self):
        for i,sess in enumerate(self.spsessions):
            app = 'A'
            if i != 0:app = 'B'
            self.step.genStep("Add a ACL policy rule on appliance %s, set Domain with %s" % (app, self.domain))
            sess.execute('access-list %s 10 permit matchstr vlan:lan0,either_dns:*microsoftonline.com' % self.acl_name)
            sess.execute('access-list %s 20 permit matchstr application:dns' % self.acl_name)
        time.sleep(3)

    def test_AVCAclWithInterfaceMatch(self):
        self.systemVxoaAvcDomainTemp()
