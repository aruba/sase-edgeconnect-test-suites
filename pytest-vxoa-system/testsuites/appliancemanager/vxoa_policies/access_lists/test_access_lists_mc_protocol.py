import pytest
from api.common.apmgm_dependency import *
from api.common.temp_dependency import *

pytestmark = [
    pytest.mark.appliancemanager,
    pytest.mark.vxoa_policies,
    pytest.mark.accesslists,
    pytest.mark.TestAccessListsMcProtocol
]
class TestAccessListsMcProtocol(VxoaPolicyMcSelectTemp, unittest.TestCase):
    """
    sel-1242:Verify all operation about "Protocol" in window "Match Criteria" works well.
    author: yizhang
    """
    def init(self):
        self.page = Acl()
        self.mc_name = self.page.be.el['vxoa_conf_policy']['checkbox protocol']
        self.els = dict(list(self.page.el.items()) + list(self.page.be.el['vxoa_conf_policy'].items()))
        self.def_val = self.drive_data['def_protocol_vals'][0]
        self.org_vals = []
        self.rest_all_values = self.drive_data['def_protocol_vals']
        self.sel_vals = [random.choice(self.rest_all_values), random.choice(self.rest_all_values), random.choice(self.rest_all_values)]
        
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
    
    def restore(self):
        self.step.genStep('Delete all ACLs.')
        self.page.delAllACLs()
    
    def test_accessListsMcProtocol(self):
        self.vxoaPolicyMcSelectTemp()
