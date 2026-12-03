import pytest
from api.common.apmgm_dependency import *
from api.common.temp_dependency import *

pytestmark = [
    pytest.mark.appliancemanager,
    pytest.mark.vxoa_policies,
    pytest.mark.optpolicy,
    pytest.mark.test_optpolicy_mc_dscp
]
class TestOptPolicyMcDSCP(VxoaPolicyMcSelectTemp, unittest.TestCase):
    """
    Sel-1195:Verify all operation about "DSCP" in window "Match Criteria" works well.
    author: zzhou
    """
    def init(self):
        self.page = Optimization()
        self.mc_name = self.page.be.el['vxoa_conf_policy']['checkbox dscp']
        self.els = dict(list(self.page.el.items()) + list(self.page.be.el['vxoa_conf_policy'].items()))
        self.def_val = 'any'
        self.org_vals = ['Match Everything']
        self.rest_all_values = ['any', 'be', 'af11', 'af12', 'af13', 'af21', 'af22', 'af23', 'af31', 'af32', 'af33', 'af41', 'af42', 'af43', 'cs1', 'cs2', 'cs3', 'cs4', 'cs5', 'cs6', 'cs7', 'ef', '0', '1', '2', '3', '4', '5', '6', '7', '8', '9', '10', '11', '12', '13', '14', '15', '16', '17', '18', '19', '20', '21', '22', '23', '24', '25', '26', '27', '28', '29', '30', '31', '32', '33', '34', '35', '36', '37', '38', '39', '40', '41', '42', '43', '44', '45', '46', '47', '48', '49', '50', '51', '52', '53', '54', '55', '56', '57', '58', '59', '60', '61', '62', '63']
        self.sel_vals = [random.choice(self.rest_all_values), random.choice(self.rest_all_values), random.choice(self.rest_all_values)]
        
    def before(self):
        self.step.genStep('Verify the default rule can not be deleted.')
        self.page.delAllRules()
        self.page.be.button(ui_name=self.els['button def_apply']).click(0.5)
        self.step.genStep('Click button "Add Rule" to add a new rule.')
        self.page.be.button(ui_name=self.els['button add_rule']).click()
        
    def getRestMc(self, pri):
        rest_data = self.page.parseData(applianceGet(RestURL.OPTIMIZATION_MAPS))['map1']
        chk_dt = [x for x in rest_data if x[0] == pri]
        self.rest_mc = chk_dt[0][1]
        
    def test_optPolicyMcDSCP(self):
        self.vxoaPolicyMcSelectTemp()
