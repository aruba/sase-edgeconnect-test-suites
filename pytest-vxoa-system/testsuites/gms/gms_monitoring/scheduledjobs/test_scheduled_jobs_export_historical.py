import pytest
from api.common.gms_dependency import *
from api.common.temp_dependency import *
import pytz

pytestmark = [
    pytest.mark.gms,
    pytest.mark.gms_monitoring,
    pytest.mark.scheduledjobs,
    pytest.mark.TestScheduledJobsExportHistorical
]
class TestScheduledJobsExportHistorical(ReportExportTemp,unittest.TestCase):
    """
    Sel-530:Verify table data of 'Historical Jobs' will be exported when clicking "Export".
    author: bdong
    """
    def init(self):
        self.report = ScheduledJobsTab(False)
        self.file_name = 'HistoricalJobsReport-%m-%d-%Y.csv'
        self.file_title = 'Historical Jobs Report'
        self.columns = [[''], False]
    
    def before(self):
        menu = Menu()
        menu.open(self.report.be.el['gms_main_menu']['link gms_administration'], self.report.be.el['gms_main_menu']['link ga_schedule_tz'])
        tz_str = self.report.be.select(ui_name='', ignore_hidden=True, section=self.report.be.el['gms_schedule_tz']['text def_title']).value
        self.report.be.button(ui_name=self.report.be.el['gms_schedule_tz']['button def_close'], ignore_hidden=True).click(1)
        self.tz = pytz.timezone(tz_str)
        self.step.genStep('Select view mode %s.' % self.report.el['button def_historical_jobs'])
        self.report.be.button(ui_name=self.report.el['button def_historical_jobs'], ignore_hidden=True).click(1)
    
    def verifyTable(self):
        self.step.genInfo('Exp header: %s, Act header: %s.' % (self.exp_header, self.act_header))
        assert_equal(self.exp_header, self.act_header)
        for data in self.exp_data:
            data[3] = data[3][:-4]
        for data in self.act_data:
            data[3] = datetime.fromtimestamp(int(data[3]), self.tz).strftime('%d-%b-%y %H:%M')
        self.step.genInfo('Exp data: %s, Act data: %s.' % (self.exp_data, self.act_data))
        assert_true(assertRecordsEqual(self.exp_data, self.act_data))
    
    def test_ScheduledJobsExportHistorical(self):
        self.reportExportTemp()
