import pytest
from api.common.apmgm_dependency import *
from api.common.temp_dependency import *

pytestmark = [
    pytest.mark.appliancemanager,
    pytest.mark.vxoa_policies,
    pytest.mark.accesslists,
    pytest.mark.testAccessListsMcDefView
]
class TestAccessListsMcDefVeiw(VxoaPolicyMcDefViewTemp, unittest.TestCase):
    """
    sel-1235:Verify default view of Match Criteria is right.
    author: yizhang
    """
    def init(self):
        self.page = Acl()
        self.els = dict(list(self.page.ens.items()) + list(self.page.be.el['vxoa_conf_acl'].items()) + list(self.page.be.el['common_element'].items()))
    
    def before(self):
        self.step.genStep('Add an ACL')
        self.map_name = genRandomChar('alphabet', 8)
        self.page.be.button(ui_name=self.page.el['button def_add_acl']).click(1)
        self.page.be.inputbox(ui_name=self.page.el['inputbox acl_name'], ignore_hidden=True).set(self.map_name)
        self.page.be.button(ui_name=self.page.el['button add']).click(1)
        self.step.genStep('Click button "Add Rule" to add a new rule.')
        self.page.be.button(ui_name=self.els['button def_add_entry']).click()
        
    def test_accessListsMcDefView(self):
        self.vxoaPolicyMcDefViewTemp()
