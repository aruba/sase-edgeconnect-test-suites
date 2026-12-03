import pytest
from api.common.gms_dependency import *
from api.common.temp_dependency import *

pytestmark = [
    pytest.mark.gms,
    pytest.mark.gms_configuration,
    pytest.mark.gms_configuration_networking,
    pytest.mark.shapertab,
    pytest.mark.test_shapertab_inbound_edit_search
]
class TestShaperTabInboundEditSearch(ReportEditSearchTemp,unittest.TestCase):
    """
    Verify "Search" field can filter correctlty in inbound page after click edit
    author: zzhou
    """
    def init(self):
        self.report = ShaperTab(False)
        self.report.vel = self.report.be.el['vxoa_conf_shaper']
        self.search_column = self.report.vel['table hdr_min_mb']

    def before(self):
        self.step.genStep("click inbound first")
        self.report.be.button(ui_name=self.report.el['button inbound']).click(1)
    
    def config(self):    
        self.report.be.button(ui_name=self.report.vel['button def_add_shaper'],section=self.edit_section).click(1)

    def test_shaperTab_InboundEditSearch(self):
        self.reportEditSearchTemp()
