import pytest
from api.common.gms_dependency import *
from api.common.temp_dependency import *

pytestmark = [
    pytest.mark.gms,
    pytest.mark.gms_configuration,
    pytest.mark.gms_configuration_networking,
    pytest.mark.shapertab,
    pytest.mark.test_shapertab_edit_search
]
class TestShaperTabEditSearch(ReportEditSearchTemp,unittest.TestCase):
    """
    Verify "Search" field can filter correctlty in outbound page after click edit
    author: zzhou
    """
    def init(self):
        self.report = ShaperTab()
        self.report.vel = self.report.be.el['vxoa_conf_shaper']
        self.search_column = self.report.vel['table hdr_min_mb']
        
    def before(self):
        self.step.genStep("click outbound first")
        self.report.be.button(ui_name=self.report.el['button outbound']).click(1)
    
    def test_shaperTabEditSearch(self):
        self.reportEditSearchTemp()
