import pytest
from api.common.gms_dependency import *
from api.common.temp_dependency import *
pytestmark = [
    pytest.mark.gms,
    pytest.mark.gms_administration,
    pytest.mark.activesessions,
    pytest.mark.test_activesessions_orch_default_view
]

class TestActiveSessionsOrchDefaultView(ReportDefaultViewTemp,unittest.TestCase):
    """
    Verify the default view of Active sessions-Orchestrator tab
    author: zzhou
    """
    def init(self):
        self.report = ActiveSessions(True)
        self.exp_btn_status = {self.report.el['button def_orch']:True,self.report.el['button def_app']:True,self.report.el['button def_refresh']:True}
    
    def before(self):
        self.step.genStep("click Orchestrator button first")
        self.report.be.button(ui_name=self.report.el['button def_orch']).click(1)
        
    def test_ActiveSessionsOrchDefaultView(self):
        self.reportDefaultViewTemp()
