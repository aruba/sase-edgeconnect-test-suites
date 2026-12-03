import pytest
from api.common.gms_dependency import *
from api.common.temp_dependency import *

pytestmark = [
    pytest.mark.gms,
    pytest.mark.gms_configuration,
    pytest.mark.gms_configuration_policies,
    pytest.mark.aclstab,
    pytest.mark.test_aclstab_edit_search
]
class TestACLSTabEditSearch(ReportEditSearchTemp,unittest.TestCase):
    """
    Verify "Search" field can filter correctly after click edit
    author: zzhou
    """
    def init(self):
        self.report = ACLSTab()
        self.report.vel = self.report.be.el['vxoa_conf_acl']

    def config(self):
        self.report.be.button(ui_name=self.report.vel['button def_add_acl'],section=self.edit_section).click(1)
        self.report.be.inputbox(ui_name=self.report.vel['inputbox acl_name'], ignore_hidden=True,section=self.report.be.text(ui_name=self.report.vel['text create_acl'])).set(genRandomChar('alphabet', 8))
        self.report.be.button(ui_name=self.report.vel['button add'],section=self.report.be.text(ui_name=self.report.vel['text create_acl'])).click()
        self.report.be.button(ui_name=self.report.vel['button def_add_entry'],section=self.edit_section).click(1)
        self.report.be.button(ui_name=self.report.vel['button def_add_entry'],section=self.edit_section).click(1)

    def restore(self):
        self.report.vtb.delete()
    
    def test_ACLSTabEditSearch(self):
        self.reportEditSearchTemp()
