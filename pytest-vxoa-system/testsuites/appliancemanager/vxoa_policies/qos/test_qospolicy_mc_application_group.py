import pytest
from api.common.apmgm_dependency import *
from api.common.temp_dependency import *

pytestmark = [
    pytest.mark.appliancemanager,
    pytest.mark.vxoa_policies,
    pytest.mark.qospolicy,
    pytest.mark.test_qos_policy_mc_app_group
]
class TestQosPolicyMcAppGroup(VxoaPolicyMcIpbTemp, unittest.TestCase):
    """
    Verify all operation about "Application Group" in window "Match Criteria" works well.
    author: yizhang
    """
    def init(self):
        self.page = QoS()
        self.mc_name = self.page.be.el['vxoa_conf_policy']['checkbox app_grp']
        self.els = dict(list(self.page.el.items()) + list(self.page.be.el['vxoa_conf_policy'].items()))
        self.org_vals = [self.els['text def_mc_val2']]
        self.val_msg  = self.els['text val_msg_app_grp']
        self.rest_all_values = []
        self.filter_str = ['Ad','Ema']

    def before(self):
        self.step.genStep('Get total applications by rest.')
        cag = ConfAppGroup()
        app_grp_list = [x[0] for x in cag.parseAGRest()]
        self.random_values = random.sample(app_grp_list, 2) + ['any']

        self.step.genStep('switch to qos policy page.')
        self.page.menu.select()
        
        self.step.genStep('Click button "Add Rule" to add a new rule.')
        self.page.tb.delete()
        self.page.be.button(ui_name=self.els['button add_rule']).click()

    def getRestMc(self, pri):
        rest_data = self.page.parseQoSRest('no')['map1']
        chk_dt = [x for x in rest_data if x[0] == pri]
        self.rest_mc = chk_dt[0][1]

    def test_qosPolicyMcAppGroup(self):
        self.vxoaPolicyMcIpbTemp()
        
