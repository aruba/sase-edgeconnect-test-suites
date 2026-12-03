import pytest
from api.common.apmgm_dependency import *
from api.common.temp_dependency import *

pytestmark = [
    pytest.mark.appliancemanager,
    pytest.mark.vxoa_policies2,
    pytest.mark.natpolicy,
    pytest.mark.test_natpolicy_mc_dscp
]
class TestNATPolicyMcDSCP(VxoaPolicyMcSelectTemp, unittest.TestCase):
    """
    sel-1260:Verify all operation about "DSCP" in window "Match Criteria" works well.
    author: yizhang
    """
    def init(self):
        self.page = Nat()
        self.mc_name = self.page.be.el['vxoa_conf_policy']['checkbox dscp']
        self.els = dict(list(self.page.el.items()) + list(self.page.ens.items()))
        self.def_val = 'any'
        self.org_vals = ['Match Everything']
        self.rest_all_values = self.drive_data['def_dscp_vals']
        self.rest_all_values_tmp = list(self.rest_all_values)
        self.rest_all_values_tmp.remove('any')
        self.sel_vals = [random.choice(self.rest_all_values_tmp), random.choice(self.rest_all_values_tmp), random.choice(self.rest_all_values_tmp)]

    def before(self):
        self.step.genStep('Click icon of "Advanced Settings".')
        ctn_sec = self.page.be.icon(attr=self.els['icon ctn_sec']).xpath
        self.page.be.icon(attr=self.els['icon adv_btn'], section=ctn_sec).click(1)
        
        self.step.genStep('Click button "Add Rule" to add a new rule.')
        self.page.tb.delete()
        self.page.be.button(ui_name=self.els['button add_rule']).click()
        
    def getRestMc(self, pri):
        rest_data = self.page.getMapsDataFromRest()['map1']
        chk_dt = [x for x in rest_data if x[0] == pri]
        self.rest_mc = chk_dt[0][1]
        
    def test_natpolicy_mc_dscp(self):
        self.vxoaPolicyMcSelectTemp()
        
