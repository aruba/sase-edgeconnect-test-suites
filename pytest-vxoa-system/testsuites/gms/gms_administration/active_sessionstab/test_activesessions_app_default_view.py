import pytest
from api.common.gms_dependency import *
from api.common.temp_dependency import *
pytestmark = [
    pytest.mark.gms,
    pytest.mark.gms_administration,
    pytest.mark.activesessions,
    pytest.mark.test_activesessions_app_default_view
]

class TestActiveSessionsAppDefaultView(ReportDefaultViewTemp,unittest.TestCase):
    """
    Verify the default view of Active sessions-Appliance tab
    author: zzhou
    """
    def init(self):
        self.report = ActiveSessions(False)
        self.exp_btn_status = {self.report.el['button def_orch']:True,self.report.el['button def_app']:True,self.report.el['button def_refresh']:True}
    
    def before(self):
        self.step.genStep("click Appliance button first")
        self.report.be.button(ui_name=self.report.el['button def_app']).click(1)
        
    def test_ActiveSessionsAppDefaultView(self):
        self.reportDefaultViewTemp()
