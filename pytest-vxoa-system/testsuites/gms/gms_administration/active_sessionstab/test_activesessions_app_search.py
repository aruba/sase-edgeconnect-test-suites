import pytest
from api.common.gms_dependency import *
from api.common.temp_dependency import *
pytestmark = [
    pytest.mark.gms,
    pytest.mark.gms_administration,
    pytest.mark.activesessions,
    pytest.mark.test_activesessions_app_search
]
class TestActiveSessionsAppSearch(ReportSearchTemp,unittest.TestCase):
    """
    Verify "Search" field can filter correctly.
    author: zzhou
    """
    def init(self):
        self.report = ActiveSessions(False)
        self.search_column = self.report.el['table appliance_name']

    def before(self):
        self.step.genStep("click Orchestrator button first")
        self.report.be.button(ui_name=self.report.el['button def_app']).click(1)
        
    def test_activesessionsAppSearch(self):
        self.reportSearchTemp()
