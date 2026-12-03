import pytest
from api.common.gms_dependency import *
from api.common.temp_dependency import *
pytestmark = [
    pytest.mark.gms,
    pytest.mark.gms_configuration,
    pytest.mark.gms_configuration_policies,
    pytest.mark.optimizationtab,
    pytest.mark.test_optimizationtab_edit_search
]
class TestOptimizationTabEditSearch(ReportEditSearchTemp,unittest.TestCase):
    """
    Verify "Search" field can filter correctly after click edit
    author: zzhou
    """
    def init(self):
        self.report = OptimizationTab()
        self.report.vel = self.report.be.el['vxoa_conf_opt']

    def config(self):
        self.report.vtb.delete()
        self.report.be.button(ui_name=self.report.vel['button def_add_entry'],section=self.edit_section).click(1)
        self.report.be.button(ui_name=self.report.vel['button def_add_entry'],section=self.edit_section).click(1)

    def restore(self):
        self.report.vtb.delete()
    
    def test_OptimizationTabEditSearch(self):
        self.reportEditSearchTemp()
