import pytest
from api.common.apmgm_dependency import *
from api.common.temp_dependency import *

pytestmark = [
    pytest.mark.appliancemanager,
    pytest.mark.vxoa_policies,
    pytest.mark.routepolicy,
    pytest.mark.test_route_policy_mc_acl
]
class TestRoutePolicyMcAcl(VxoaPolicyMcAclTemp, unittest.TestCase):
    """
    Sel-1200:Verify all operation about "ACL" in window "Match Criteria" works well.
    author: bdong
    """
    def init(self):
        self.page = Route()
        self.mc_name = self.page.be.el['vxoa_conf_policy']['checkbox acl']
        self.els = dict(list(self.page.el.items()) + list(self.page.be.el['vxoa_conf_policy'].items()))
        self.val_msg = self.els['text val_msg_acl']
        self.org_vals = ['Match Everything']
        
    def test_routePolicyMcAcl(self):
        self.vxoaPolicyMcAclTemp()
        
