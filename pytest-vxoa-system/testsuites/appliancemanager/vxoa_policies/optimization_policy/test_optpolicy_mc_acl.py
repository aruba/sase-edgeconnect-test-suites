import pytest
from api.common.apmgm_dependency import *
from api.common.temp_dependency import *

pytestmark = [
    pytest.mark.appliancemanager,
    pytest.mark.vxoa_policies,
    pytest.mark.optpolicy,
    pytest.mark.test_optpolicy_mc_acl
]
class TestOptPolicyMcAcl(VxoaPolicyMcAclTemp, unittest.TestCase):
    """
    Sel-1200:Verify all operation about "ACL" in window "Match Criteria" works well.
    author: zzhou
    """
    def init(self):
        self.page = Optimization()
        self.mc_name = self.page.be.el['vxoa_conf_policy']['checkbox acl']
        self.els = dict(list(self.page.el.items()) + list(self.page.be.el['vxoa_conf_policy'].items()))
        self.val_msg = self.els['text val_msg_acl']
        self.org_vals = ['Match Everything']
        
    def before(self):
        self.step.genStep('Verify the default rule can not be deleted.')
        self.page.delAllRules()
        self.page.be.button(ui_name=self.els['button def_apply']).click(0.5)
        self.step.genStep('Click button "Add Rule" to add a new rule.')
        self.page.be.button(ui_name=self.els['button add_rule']).click()
        
    def getRestMc(self,pri):
        rest_data = self.page.parseData(applianceGet(RestURL.OPTIMIZATION_MAPS))['map1']
        chk_dt = [x for x in rest_data if x[0] == pri]
        self.rest_mc = chk_dt[0][1]
        
    def test_optPolicyMcAcl(self):
        self.vxoaPolicyMcAclTemp()
        
