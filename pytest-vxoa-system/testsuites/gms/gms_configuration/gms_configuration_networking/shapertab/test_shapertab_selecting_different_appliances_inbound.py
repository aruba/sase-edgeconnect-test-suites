import pytest
from api.common.gms_dependency import *
from api.common.temp_dependency import *

pytestmark = [
    pytest.mark.gms,
    pytest.mark.gms_configuration,
    pytest.mark.gms_configuration_networking,
    pytest.mark.shapertab,
    pytest.mark.test_shaperTabSelectingDifferentAppliancesInbound
]
class TestShaperTabSelectingDifferentAppliancesInbound(ReportSelAppliancesTemp,unittest.TestCase):
    """
    Verify Shaper report is displayed correctly when selecting different appliances for inbound mode.
    author: bdong
    """
    def init(self):
        self.report = ShaperTab()
    
    def before(self):
        self.sec_grid_ctn = self.report.be.icon(attr=self.report.el['icon sec_inbd']).xpath
        self.step.genStep("click inbound first")
        self.report.be.button(ui_name=self.report.el['button inbound']).click(1)
        
    def test_shaperTabSelectingDifferentAppliancesInbound(self):
        self.reportSelAppliancesTemp()
