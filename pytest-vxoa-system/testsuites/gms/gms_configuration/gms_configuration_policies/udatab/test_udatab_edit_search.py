import pytest
from api.common.gms_dependency import *
from api.common.temp_dependency import *

pytestmark = [
    pytest.mark.gms,
    pytest.mark.gms_configuration,
    pytest.mark.gms_configuration_policies,
    pytest.mark.udatab,
    pytest.mark.test_udatab_edit_search
]
class TestUDAtabEditSearch(ReportEditSearchTemp,unittest.TestCase):
    """
    Verify "Search" field can filter correctly after click edit
    author: yizhang
    """
    def init(self):
        self.report = UDATab()
        self.report.vel = self.report.be.el['vxoa_conf_app_user_defined']
        
    def config(self):
        self.report.be.button(ui_name=self.report.vel['button add_rule'],section=self.edit_section).click(1)
        self.report.be.button(ui_name=self.report.vel['button add_rule'],section=self.edit_section).click(1)

    def restore(self):
        self.report.vtb.delete()
        
    def test_UDAtabEditSearch(self):
        self.reportEditSearchTemp()
