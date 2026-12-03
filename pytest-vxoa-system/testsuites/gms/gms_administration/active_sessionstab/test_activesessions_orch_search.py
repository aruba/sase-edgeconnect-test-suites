import pytest
from api.common.gms_dependency import *
from api.common.temp_dependency import *
pytestmark = [
    pytest.mark.gms,
    pytest.mark.gms_administration,
    pytest.mark.activesessions,
    pytest.mark.test_activesessions_orch_search
]
class TestActiveSessionsOrchSearch(ReportSearchTemp,unittest.TestCase):
    """
    Verify "Search" field can filter correctly.
    author: zzhou
    """
    def init(self):
        self.report = ActiveSessions(True)
        self.search_column = self.report.el['table user']
        
    def before(self):
        self.step.genStep("click Orchestrator button first")
        self.report.be.button(ui_name=self.report.el['button def_orch']).click(1)
        
    def test_activesessionsOrchSearch(self):
        self.reportSearchTemp()
