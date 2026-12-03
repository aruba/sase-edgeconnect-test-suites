import pytest
from api.common.gms_dependency import *
from api.common.temp_dependency import *

pytestmark = [
    pytest.mark.gms,
    pytest.mark.gms_monitoring,
    pytest.mark.scheduledjobs,
    pytest.mark.test_scheduled_jobs_default_view,
    pytest.mark.sanity_test
]
class TestScheduledJobsDefaultView(ReportDefaultViewTemp, unittest.TestCase):
    """
    Verify the default view of Scheduled Jobs tab.
    author: rwei
    """
    def init(self):
        self.report = ScheduledJobsTab()
        self.exp_btn_status = {self.report.el['button def_export']:True, self.report.el['button def_refresh']:True,
                                self.report.el['button def_scheduled_jobs']:True, self.report.el['button def_historical_jobs']:True}

    def test_ScheduledJobsDefaultView(self):
        self.reportDefaultViewTemp()
