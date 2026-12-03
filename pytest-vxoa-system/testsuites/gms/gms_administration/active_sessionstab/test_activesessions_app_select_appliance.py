import pytest
from api.common.gms_dependency import *
from api.common.temp_dependency import *
pytestmark = [
    pytest.mark.gms,
    pytest.mark.gms_administration,
    pytest.mark.activesessions,
    pytest.mark.test_activesessions_app_select_appliance
]
class TestActiveSessionsAppSelectAppliances(ReportSelAppliancesTemp,unittest.TestCase):
    """
    Verify authentication view of 'Active sessions-Appliance' tab is displayed correctly when selecting different appliances.
    author: zzhou
    """
    def init(self):
        self.report = ActiveSessions(False)
        
    def before(self):
        self.step.genStep("click Appliance button first")
        self.report.be.button(ui_name=self.report.el['button def_app']).click(1)
        
    def test_activesessionsAppSelectAppliances(self):
        self.reportSelAppliancesTemp()

