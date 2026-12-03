import pytest
from api.common.gms_dependency import *
from api.common.temp_dependency import *

pytestmark = [
    pytest.mark.gms,
    pytest.mark.gms_configuration,
    pytest.mark.gms_configuration_policies,
    pytest.mark.aclstab,
    pytest.mark.test_aclstab_edit_default_view
]
class TestACLSTabEditDefaultView(GmsEditDefaultViewTemp,unittest.TestCase):
    """
    Verify the default view of "Access Lists" Edit dialog is correct.
    author: rwei
    """
    def init(self):
        self.report = ACLSTab()
        self.report.vel = self.report.be.el['vxoa_conf_acl']
        self.exp_btn_status = {self.report.vel['button def_add_acl']:True, self.report.vel['button def_del_acl']:False, 
                               self.report.vel['button def_rename_acl']:False, self.report.vel['button def_add_entry']:False}
        
    def after(self):
        self.step.genStep("Verify Select box is displayed.")
        assert_true(self.report.be.select(comment='Select Acls', section=self.edit_section).is_displayed())
        
    def test_ACLSTabEditDefaultView(self):
        self.gmsEditDefaultViewTemp()
