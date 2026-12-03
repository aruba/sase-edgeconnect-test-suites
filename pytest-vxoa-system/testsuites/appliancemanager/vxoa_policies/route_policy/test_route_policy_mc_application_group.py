import pytest
from api.common.apmgm_dependency import *
from api.common.temp_dependency import *

pytestmark = [
    pytest.mark.appliancemanager,
    pytest.mark.vxoa_policies,
    pytest.mark.routepolicy,
    pytest.mark.test_route_policy_mc_app_group
]
class TestRoutePolicyMcAppGroup(VxoaPolicyMcIpbTemp, unittest.TestCase):
    """
    Verify all operation about "Application Group" in window "Match Criteria" works well.
    author: yizhang
    """
    def init(self):
        self.page = Route()
        self.mc_name = self.page.be.el['vxoa_conf_policy']['checkbox app_grp']
        self.els = dict(list(self.page.el.items()) + list(self.page.be.el['vxoa_conf_policy'].items()))
        self.org_vals = [self.els['text def_mc_val1']]
        self.val_msg  = self.els['text val_msg_app_grp']
        self.filter_str = None

    def before(self):
        self.step.genStep('Get total applications by rest.')
        cag = ConfAppGroup()
        app_grp_list = [x[0] for x in cag.parseAGRest()]
        self.random_values = random.sample(app_grp_list, 2) + ['any']
        
        self.step.genStep('switch to route policy page.')
        self.page.menu.select()
        
        self.step.genStep('Click button "Add Rule" to add a new rule.')
        self.page.tb.delete()
        self.page.be.button(ui_name=self.els['button add_rule']).click()
        
    def test_routePolicyMcAppGroup(self):
        self.vxoaPolicyMcIpbTemp()
