import pytest
from api.common.gms_dependency import *
from api.common.temp_dependency import *
pytestmark = [
    pytest.mark.gms,
    pytest.mark.gms_configuration,
    pytest.mark.gms_configuration_policies,
    pytest.mark.qospolicytab,
    pytest.mark.test_qospolicytab_edit_search
]
class TestQosPolicyTabEditSearch(ReportEditSearchTemp,unittest.TestCase):
    """
    Verify "Search" field can filter correctly after click edit.
    author: zzhou
    """
    def init(self):
        self.report = QosTab()
        self.report.vel = self.report.be.el['vxoa_conf_qos']

    def config(self):
        self.report.vtb.delete()
        self.report.be.button(ui_name=self.report.vel['button def_add_entry'],section=self.edit_section).click(1)
        self.report.be.button(ui_name=self.report.vel['button def_add_entry'],section=self.edit_section).click(1)

    def restore(self):
        self.report.vtb.delete()
    
    def test_QosPolicyTabEditSearch(self):
        self.reportEditSearchTemp()
