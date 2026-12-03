import pytest
from api.common.apmgm_dependency import *
from api.common.temp_dependency import *
import copy

pytestmark = [
    pytest.mark.appliancemanager,
    pytest.mark.vxoa_policies2,
    pytest.mark.natpolicy,
    pytest.mark.test_natpolicy_mc_intf
]
class TestNATPolicyMcIntf(VxoaPolicyMcIpbTemp, unittest.TestCase):
    """
    sel-1258:Verify all operation about "Interface" in window "Match Criteria" works well.
    author: yizhang
    """
    def init(self):
        self.page = Nat()
        self.mc_name = self.page.be.el['vxoa_conf_policy']['checkbox intf']
        self.els = dict(list(self.page.el.items()) + list(self.page.be.el['vxoa_conf_policy'].items()))
        self.org_vals = [self.els['text def_mc_val1']]
        self.rest_all_values = self.drive_data['def_intf_vals']
        self.val_msg  = self.els['text val_msg_intf']
        valid_opts = copy.deepcopy(self.rest_all_values)
        valid_opts.remove('any.<#>')
        valid_opts = valid_opts + ['any.'+str(random.randint(1,4094)), 'lan0.'+str(random.randint(1,4094)), 'lan1.'+str(random.randint(1,4094)), 'lan2.'+str(random.randint(1,4094))]
        self.random_values = [random.choice(valid_opts), random.choice(valid_opts), random.choice(valid_opts)]
        self.filter_str = ['lan1', 'Lan0.a']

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
    
    def test_natpolicy_mc_intf(self):
        self.vxoaPolicyMcIpbTemp()
