import pytest
from api.common.gms_dependency import *
from api.common.temp_dependency import *
pytestmark = [
    pytest.mark.gms,
    pytest.mark.gms_monitoring,
    pytest.mark.scheduledjobs,
    pytest.mark.TestScheduledJobsSearchHistorical
]
class TestScheduledJobsSearchHistorical(ReportSearchTemp,unittest.TestCase):
    """
    Sel-531:Verify "Search" field can filter correctly in table 'Historical Jobs'.
    author: bdong
    """
    def init(self):
        self.report = ScheduledJobsTab(False)
        self.search_column = self.report.el['table hj_start_time']
        
    def before(self):
        self.step.genStep('Select view mode %s.' % self.report.el['button def_historical_jobs'])
        self.report.be.button(ui_name=self.report.el['button def_historical_jobs'], ignore_hidden=True).click(1)
    
    def test_ScheduledJobsSearchHistorical(self):
        self.reportSearchTemp()
