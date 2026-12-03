import pytest
from api.common.gms_dependency import *
from api.common.temp_dependency import *
pytestmark = [
    pytest.mark.gms,
    pytest.mark.gms_monitoring,
    pytest.mark.scheduledjobs,
    pytest.mark.TestScheduledJobsSearch
]
class TestScheduledJobsSearch(ReportSearchTemp,unittest.TestCase):
    """
    Verify "Search" field can filter correctly.
    author: yizhang
    """
    def init(self):
        self.report = ScheduledJobsTab()
        self.search_column = self.report.el['table schedule']
        
    def before(self):
        self.sr = ReportConfTab()
        self.menu.open(self.sr.menu_nav[0], self.sr.menu_nav[1])
        names = [genRandomChar('alphabet', length=8) for i in range(3)]
        list(map(lambda x: self.sr.createReport(x), names))
        self.menu.open(self.report.menu_nav[0], self.report.menu_nav[1])
    
    def test_ScheduledJobsSearch(self):
        self.reportSearchTemp()
    
    def tearDown(self):
        try:
            self.menu.open(self.sr.menu_nav[0], self.sr.menu_nav[1])
            self.sr.deleteReports()
            Logout().logout()
        except Exception as e:
            self.step.genWarning("Exception: %s" % e)
        finally:
            Sel().quit()

