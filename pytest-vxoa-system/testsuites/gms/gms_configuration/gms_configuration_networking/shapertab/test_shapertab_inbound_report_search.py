import pytest
from api.common.gms_dependency import *
from api.common.temp_dependency import *

pytestmark = [
    pytest.mark.gms,
    pytest.mark.gms_configuration,
    pytest.mark.gms_configuration_networking,
    pytest.mark.shapertab,
    pytest.mark.test_shapertab_inbound_search
]
class TestShaperTabInboundSearch(ReportSearchTemp,unittest.TestCase):
    """
    Verify "Search" field can filter correctlty in inbound page
    author: zzhou
    """
    def init(self):
        self.report = ShaperTab(default_view = False)
        self.search_column = self.report.el['table appliance_name']
        
    def config(self):
        num = random.randint(1,2000000)
        els = self.tg.be.el["gms_templates_shaper"]
        self.report.be.button(ui_name=self.report.el['button inbound']).click(1)
        self.tg.be.button(ui_name=els['button def_add_shaper'],ignore_hidden=True).click()
        self.tg.be.checkbox(ui_name=els['checkbox enable_shaper'],ignore_hidden=True).set(True)
        
    def before(self):
        self.step.genStep("click inbound first")
        self.report.be.button(ui_name=self.report.el['button inbound']).click(1)
        
        self.search_area = self.report.be.icon(attr=self.report.el['icon grid_contain'], ignore_hidden=True).xpath

    def test_shaperTabInboundSearch(self):
        self.reportSearchTemp(config_req=True)
