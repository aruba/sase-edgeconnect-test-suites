import pytest
from api.common.apmgm_dependency import *
from api.common.temp_dependency import *

pytestmark = [
    pytest.mark.appliancemanager,
    pytest.mark.vxoa_policies,
    pytest.mark.qospolicy,
    pytest.mark.test_qospolicy_mc_port
]
class TestqospolicyMcPort(VxoaPolicyMcSdTemp, unittest.TestCase):
    """
    sel-1225:Verify all operation about "Port" in window "Match Criteria" works well.
    author: llei
    """
    def init(self):
        self.page = QoS()
        self.mc_name = self.page.be.el['vxoa_conf_policy']['checkbox port']
        self.els = dict(list(self.page.el.items()) + list(self.page.be.el['vxoa_conf_policy'].items()))
        self.val_msg = self.els['text val_msg_port']
        self.rest_all_values = []
        self.filter_str = None
        
    def before(self):
        self.step.genStep('Click button "Add Rule" to add a new rule.')
        self.page.be.button(ui_name=self.els['button add_rule']).click()
    
    def genRandomInputValue(self):
        self.random_value = random.randint(1025, 65535)
    
    def getRestMc(self):
        rest_data = self.page.parseQoSRest('no')['map1']
        self.rest_mc = rest_data[0][1]
    
    def test_qospolicyMcPort(self):
        self.vxoaPolicyMcSdTemp()
