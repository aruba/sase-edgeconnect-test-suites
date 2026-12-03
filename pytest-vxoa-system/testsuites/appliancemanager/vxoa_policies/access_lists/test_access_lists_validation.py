import pytest
from api.common.apmgm_dependency import *
from api.common.temp_dependency import *

pytestmark = [
    pytest.mark.appliancemanager,
    pytest.mark.vxoa_policies,
    pytest.mark.accesslists,
    pytest.mark.test_access_lists_validation
]
class TestAccessListsValidation(VxoaPolicyRuleValidationTemp, unittest.TestCase):
    """
    Verify Priority, Source/Subnet, Destination/Subnet, Port and VLAN Validations -- Access Lists
    author: rwei
    """
    def init(self):
        self.page = Acl()
        
    def before(self):
        self.step.genStep('Add an ACL')
        self.page.delAllACLs()
        self.page.be.button(ui_name=self.page.el['button def_add_acl']).click(1)
        self.page.be.inputbox(ui_name=self.page.el['inputbox acl_name'], ignore_hidden=True).set(self.els['text def_map_name'])
        self.page.be.button(ui_name=self.page.el['button add']).click()
        self.els['button add_map'] = self.page.el['button def_add_acl']
        self.els['button rename_map'] = self.page.el['button def_rename_acl']
        self.els['inputbox map_name'] = self.page.el['inputbox acl_name']
        
    def test_AccessListsValidation(self):
        self.vxoaPolicyRuleValidationTemp()
