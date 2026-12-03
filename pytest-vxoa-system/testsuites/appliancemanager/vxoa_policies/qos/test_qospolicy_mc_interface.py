import pytest
from api.common.apmgm_dependency import *
from api.common.temp_dependency import *
import copy

pytestmark = [
    pytest.mark.appliancemanager,
    pytest.mark.vxoa_policies,
    pytest.mark.qospolicy,
    pytest.mark.test_qospolicy_mc_intf
]
class TestQoSPolicyMcIntf(VxoaPolicyMcIpbTemp, unittest.TestCase):
    """
    sel-1227:Verify all operation about "Interface" in window "Match Criteria" works well.
    author: llei
    """
    def init(self):
        self.page = QoS()
        self.mc_name = self.page.be.el['vxoa_conf_policy']['checkbox intf']
        self.els = dict(list(self.page.el.items()) + list(self.page.be.el['vxoa_conf_policy'].items()))
        self.org_vals = ['Protocol ip']
        self.rest_all_values = ['Voice', 'Data', 'any', 'any.any', 'any.native', 'any.<#>', 'lan0', 'lan0.any', 'lan0.native', 'lan0.<#>', 'lan1', 'lan1.any', 'lan1.native', 'lan1.<#>', 'lan2', 'lan2.any', 'lan2.native', 'lan2.<#>']
        self.val_msg  = self.els['text val_msg_intf']
        valid_opts = copy.deepcopy(self.rest_all_values)
        valid_opts.remove('any.<#>')
        valid_opts.remove('lan0.<#>')
        valid_opts.remove('lan1.<#>')
        valid_opts.remove('lan2.<#>')
        valid_opts = valid_opts + ['any.'+str(random.randint(1,4094)), 'lan0.'+str(random.randint(1,4094)), 'lan1.'+str(random.randint(1,4094)), 'lan2.'+str(random.randint(1,4094))]
        self.random_values = [random.choice(valid_opts), random.choice(valid_opts), random.choice(valid_opts)]
        self.filter_str = ['lan1','lan0.any']

    def getRestMc(self, pri):
        rest_data = self.page.parseQoSRest('no')['map1']
        chk_dt = [x for x in rest_data if x[0] == pri]
        self.rest_mc = chk_dt[0][1]
        if self.rest_mc == 'Interface 5':
            self.rest_mc = 'Interface Data'
        elif self.rest_mc == 'Interface 4':
            self.rest_mc = 'Interface Voice'

    def test_qosPolicyMcIntf(self):
        self.vxoaPolicyMcIpbTemp()
