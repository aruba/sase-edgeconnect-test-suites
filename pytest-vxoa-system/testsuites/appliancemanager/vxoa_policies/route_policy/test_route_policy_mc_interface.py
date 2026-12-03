import pytest
from api.common.apmgm_dependency import *
from api.common.temp_dependency import *
import copy

pytestmark = [
    pytest.mark.appliancemanager,
    pytest.mark.vxoa_policies,
    pytest.mark.routepolicy,
    pytest.mark.test_route_policy_mc_intf
]
class TestRoutePolicyMcIntf(VxoaPolicyMcIpbTemp, unittest.TestCase):
    """
    Sel-1193:Verify all operation about "Interface" in window "Match Criteria" works well.
    author: bdong
    """
    def init(self):
        self.page = Route()
        self.mc_name = self.page.be.el['vxoa_conf_policy']['checkbox intf']
        self.els = dict(list(self.page.el.items()) + list(self.page.be.el['vxoa_conf_policy'].items()))
        self.org_vals = ['Match Everything']
        self.filter_str = ['lan0', 'wan0.native']
        self.val_msg  = self.els['text val_msg_intf']
        valid_opts = ['lan0', 'wan0'] + ['any.'+str(random.randint(1,4094)), 'lan0.'+str(random.randint(1,4094)), 'lan1.'+str(random.randint(1,4094)), 'lan2.'+str(random.randint(1,4094))]
        self.random_values = [random.choice(valid_opts), random.choice(valid_opts), random.choice(valid_opts)]
        
    def test_routePolicyMcIntf(self):
        self.vxoaPolicyMcIpbTemp()
