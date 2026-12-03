import pytest
from api.common.gms_dependency import *
from api.common.temp_dependency import *
pytestmark = [
    pytest.mark.gms,
    pytest.mark.gms_configuration,
    pytest.mark.gms_configuration_policies,
    pytest.mark.natpolicytab,
    pytest.mark.test_natpolicytab_advanced_edit_search
]
class TestNatPolicyTabAdvancedEditSearch(ReportEditSearchTemp,unittest.TestCase):
    """
    Verify the button 'Search' can work well on Advanced page after click edit
    author: zzhou
    """
    def init(self):
        self.report = NatpolicyTab(False)
        self.report.vel = self.report.be.el['vxoa_conf_nat_policy']

    def before(self):
        self.report.be.button(ui_name=self.report.el['button def_advanced']).click()
        
    def config(self):
        self.report.vtb.delete()
        self.report.be.button(ui_name=self.report.vel['button def_add_entry'],section=self.edit_section).click(1)
        self.report.be.button(ui_name=self.report.vel['button def_add_entry'],section=self.edit_section).click(1)
        
    def restore(self):
        self.report.vtb.delete()
    
    def test_natPolicyTabAdvancedEditSearch(self):
        self.reportEditSearchTemp()
