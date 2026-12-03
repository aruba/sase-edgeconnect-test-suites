import pytest
from api.common.apmgm_dependency import *
from api.common.temp_dependency import *

pytestmark = [
    pytest.mark.appliancemanager,
    pytest.mark.vxoa_policies,
    pytest.mark.routepolicy,
    pytest.mark.test_route_policy_mc_port
]
class TestRoutePolicyMcPort(VxoaPolicyMcSdTemp, unittest.TestCase):
    """
    sel-1190:Verify all operation about "Port" in window "Match Criteria" works well.
    author: bdong
    """
    def init(self):
        self.page = Route()
        self.mc_name = self.page.be.el['vxoa_conf_policy']['checkbox port']
        self.els = dict(list(self.page.el.items()) + list(self.page.be.el['vxoa_conf_policy'].items()))
        self.val_msg = self.els['text val_msg_port']
        self.filter_str = None
        
    def genRandomInputValue(self):
        self.random_value = random.randint(1025, 65535)
        
    def before(self):
        self.step.genStep('Click button "Add Rule" to add a new rule.')
        self.page.be.button(ui_name=self.els['button add_rule']).click()
        
    def test_routePolicyMcPort(self):
        self.vxoaPolicyMcSdTemp()
