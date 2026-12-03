import pytest
from api.common.apmgm_dependency import *
from api.common.temp_dependency import *
import copy

pytestmark = [
    pytest.mark.appliancemanager,
    pytest.mark.vxoa_policies,
    pytest.mark.accesslists,
    pytest.mark.TestAccessListsMcIntf
]
class TestAccessListsMcIntf(VxoaPolicyMcIpbTemp, unittest.TestCase):
    """
    sel-1241:Verify all operation about "Interface" in window "Match Criteria" works well.
    author: yizhang
    """
    def init(self):
        self.page = Acl()
        self.mc_name = self.page.be.el['vxoa_conf_policy']['checkbox intf']
        self.els = dict(list(self.page.el.items()) + list(self.page.be.el['vxoa_conf_policy'].items()))
        self.org_vals = []
        self.rest_all_values = self.drive_data['def_intf_vals']
        self.val_msg  = self.els['text val_msg_intf']
        valid_opts = copy.deepcopy(self.rest_all_values)
        valid_opts.remove('any.<#>')
        valid_opts.remove('lan0.<#>')
        valid_opts.remove('lan1.<#>')
        valid_opts.remove('lan2.<#>')
        valid_opts = valid_opts + ['any.'+str(random.randint(1,4094)), 'lan0.'+str(random.randint(1,4094)), 'lan1.'+str(random.randint(1,4094)), 'lan2.'+str(random.randint(1,4094))]
        self.random_values = [random.choice(valid_opts), random.choice(valid_opts), random.choice(valid_opts)]
        self.filter_str = ['lan1','lan0.a']

    def before(self):
        self.step.genStep('Add an ACL')
        self.map_name = genRandomChar('alphabet', 8)
        self.page.be.button(ui_name=self.page.el['button def_add_acl']).click(1)
        self.page.be.inputbox(ui_name=self.page.el['inputbox acl_name'], ignore_hidden=True).set(self.map_name)
        self.page.be.button(ui_name=self.page.el['button add']).click(1)
        self.step.genStep('Click button "Add Rule" to add a new rule.')
        self.page.be.button(ui_name=self.els['button add_rule']).click()
    
    def getRestMc(self, pri):
        rest_data = self.page.parseACLRest()[self.map_name]
        chk_dt = [x for x in rest_data if x[0] == pri]
        self.rest_mc = chk_dt[0][1]
        if self.rest_mc == 'Interface 5':
            self.rest_mc = 'Interface Data'
        elif self.rest_mc == 'Interface 4':
            self.rest_mc = 'Interface Voice'
    
    def restore(self):
        self.step.genStep('Delete all ACLs.')
        self.page.delAllACLs()
    
    def test_accessListsMcIntf(self):
        self.vxoaPolicyMcIpbTemp()
