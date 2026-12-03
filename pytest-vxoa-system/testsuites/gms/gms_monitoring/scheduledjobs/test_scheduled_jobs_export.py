import pytest
from api.common.gms_dependency import *
from api.common.temp_dependency import *
import gmsCliHelper

pytestmark = [
    pytest.mark.gms,
    pytest.mark.gms_monitoring,
    pytest.mark.scheduledjobs,
    pytest.mark.TestScheduledJobsExport
]
class TestScheduledJobsExport(ReportExportTemp,unittest.TestCase):
    """
    Verify correct data will be exported when clicking "Export" button.
    author: yizhang
    """
    def init(self):
        self.report = ScheduledJobsTab()
        self.file_name = 'ScheduledJobsReport-%m-%d-%Y.csv'
        self.file_title = 'Scheduled Jobs Report'
        self.columns = [[''], False]
    
    def before(self):
        self.gms_session = gmsCliHelper.createGmsCliSession()
        self.sr = ReportConfTab()
        self.menu.open(self.sr.menu_nav[0], self.sr.menu_nav[1])
        names = [genRandomChar('alphabet', length=8) for i in range(3)]
        list(map(lambda x: self.sr.createReport(x), names))
        self.menu.open(self.report.menu_nav[0], self.report.menu_nav[1])
    
    def parseTable(self):
        self.exp_header = [x for x in self.report.tb.header if x not in self.columns[0]]
        self.exp_data = self.report.tb.data(columns=self.exp_header)
        
        header = self.content[3]
        self.act_header = [x for x in header if x in self.exp_header]
        header_index = [header.index(x) for x in self.act_header]
        self.act_data = [[' '.join(y[x].split()) for x in header_index] for y in self.content[4:]]
        for data in self.act_data:
            if data[4]: data[4] = self.gms_session.execute('date -d @'+data[4]+' +"%d-%b-%y %H:%M %Z"')
            if data[5]: data[5] = self.gms_session.execute('date -d @'+data[5]+' +"%d-%b-%y %H:%M %Z"')

    def test_ScheduledJobsExport(self):
        self.reportExportTemp()

    def tearDown(self):
        try:
            gmsCliHelper.closeGmsCliSession(self.gms_session)
            self.sel_session.execute(self.rm_downloads)
            self.sel_session.close()
            self.menu.open(self.sr.menu_nav[0], self.sr.menu_nav[1])
            self.sr.deleteReports()
            Logout().logout()
        except Exception as e:
            self.step.genWarning("Exception: %s" % e)
        finally:
            Sel().quit()

