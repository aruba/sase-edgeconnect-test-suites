import pytest
from api.common.gms_dependency import *
from api.common.temp_dependency import *
pytestmark = [
    pytest.mark.gms,
    pytest.mark.gms_configuration,
    pytest.mark.gms_configuration_policies,
    pytest.mark.routepolicytab,
    pytest.mark.test_routepolicytab_edit_search
]
class TestRoutePolicyTabEditSearch(ReportEditSearchTemp,unittest.TestCase):
    """
    Verify "Search" field can filter correctly for clicking edit.
    author: zzhou
    """
    def init(self):
        self.report = RoutePolicyTab()
        self.report.vel = self.report.be.el['vxoa_conf_route_policy']
        
    def config(self):
        self.report.be.button(ui_name=self.report.vel['button def_add_entry'],section=self.edit_section).click()
        self.report.be.button(ui_name=self.report.vel['button def_add_entry'],section=self.edit_section).click()

    def restore(self):
        self.report.vtb.delete()
    
    def test_RoutePolicyTabEditSearch(self):
        self.reportEditSearchTemp()
        
    
