import pytest
from api.common.gms_dependency import *
from api.common.temp_dependency import *

pytestmark = [
    pytest.mark.gms,
    pytest.mark.gms_configuration,
    pytest.mark.gms_configuration_networking,
    pytest.mark.shapertab,
    pytest.mark.test_shaperTabRefreshInbd
]
class TestShaperTabRefreshInbd(ReportRefreshTemp,unittest.TestCase):
    """
    Verify correct data will be displayed when clicking "Refresh" button for inbound.
    author: bdong
    """
    def init(self):
        self.report = ShaperTab(False)

    def before(self):
        self.sec_grid_ctn = self.report.be.icon(attr=self.report.el['icon sec_inbd']).xpath
        self.step.genStep("click inbound first")
        self.report.be.button(ui_name=self.report.el['button inbound']).click(1)
        
    def config(self):
        self.step.genStep("click inbound and add a new shaper.")
        self.report.be.button(ui_name=self.report.be.el['gms_templates_shaper']['button def_inbound']).click(1)
        self.report.be.button(ui_name=self.report.be.el['gms_templates_shaper']['button def_add_shaper']).click(1)
        settings = [None,genRandomChar('alphabet', 8),random.randint(1,10),random.randint(0,100),random.randint(0,10000),random.randint(1,100),random.randint(0,1000), random.randint(0,4000000000)]
        self.tg.tb.set(row=1, value=settings)
        
    def test_shaperTabRefreshInbd(self):
        self.reportRefreshTemp()
