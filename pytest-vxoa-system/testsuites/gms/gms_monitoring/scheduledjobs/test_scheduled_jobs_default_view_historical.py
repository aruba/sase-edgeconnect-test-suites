import pytest
from api.common.gms_dependency import *
from api.common.temp_dependency import *

pytestmark = [
    pytest.mark.gms,
    pytest.mark.gms_monitoring,
    pytest.mark.scheduledjobs,
    pytest.mark.TestScheduledJobsDefaultViewHistorical,
    pytest.mark.sanity_test
]
class TestScheduledJobsDefaultViewHistorical(ReportDefaultViewTemp, unittest.TestCase):
    """
    Verify the default view of historical Jobs tab.
    author: bdong
    """
    
    def init(self):
        self.report = ScheduledJobsTab(False)
        self.exp_btn_status = {self.report.el['button def_export']:True, self.report.el['button def_refresh']:True,
                                self.report.el['button def_scheduled_jobs']:True, self.report.el['button def_historical_jobs']:True}
    
    def before(self):
        self.step.genStep('Select view mode %s.' % self.report.el['button def_historical_jobs'])
        self.report.be.button(ui_name=self.report.el['button def_historical_jobs'], ignore_hidden=True).click(1)
        
    def test_ScheduledJobsDefaultViewHistorical(self):
        self.reportDefaultViewTemp()

