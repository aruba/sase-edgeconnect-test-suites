import pytest
from api.common.gms_dependency import *
from datetime import datetime, timedelta
import gmsCliHelper

pytestmark = [
    pytest.mark.gms,
    pytest.mark.gms_monitoring,
    pytest.mark.schedule_run_reports,
    pytest.mark.test_schedule_run_report_scheduled_jobs_not_run_after_deleting
]
class TestReportScheduledJobsNotRunAfterDeleting(unittest.TestCase):
    """
    Verify scheduled job can not be executed after deleting.
    author: yizhang
    """
    def setUp(self):
        self.step = StepGenerator(self.__class__.__doc__)
        assert_true(Login().login())
        self.drive_data = LoadDriveData.getDriveData(os.path.dirname(__file__)+"/drivedata.csv")
        self.sjt = ScheduledJobsTab()
        self.rct = ReportConfTab()
        self.smtp = SMTP()
        self.tabnav = TabNav()
        self.menu = Menu()
        self.menu.open(self.sjt.menu_nav[0], self.sjt.menu_nav[1])
        self.menu.open(self.rct.menu_nav[0], self.rct.menu_nav[1])
        self.rct.waitWaitingDialogInvisiable()
        self.time_fmt_raw = '%H:%M'
        self.cmd_rm = "rm -f *-%s-*"
        self.cmd_cd = "cd /home/gms/gms/webreports"
        self.cmd_ls = "ls *-%s-*"
        self.gms_session = gmsCliHelper.createGmsCliSession()
        
    def test_ReportScheduledJobsNotRunAfterDeleting(self):
        self.step.genStep('Create a report.')
        self.name = name = genRandomChar('alphabet', 8)
        self.rct.createReport(name)
        
        self.step.genStep('Configure SMTP in report with invalid settings.')
        self.menu.open(self.smtp.menu_nav[0], self.smtp.menu_nav[1])
        self.smtp.configSMTP(self.drive_data['smtp_valid'])
        
        self.step.genStep('Set "Starting" field with a value 4 minutes later than current GMS time and save.')
        self.rct.be.text(ui_name=self.rct.el['text def_edit']).click(2)
        self.rct.be.radiobutton(ui_name=self.rct.el['radiobutton widget_daily_every_day']).set(True)
        start_on = self.rct.be.inputbox(ui_name=self.rct.el['inputbox widget_starting_on']).value
        start_on_split = start_on.split()
        strptime = datetime.strptime(start_on_split[1], self.time_fmt_raw) + timedelta(minutes=4)
        hour = str(strptime.hour) if strptime.hour > 9 else "0"+str(strptime.hour)
        minute = str(strptime.minute) if strptime.minute > 9 else "0"+str(strptime.minute)
        self.rct.be.select(ui_name=self.rct.el['select widget_hour']).set(hour)
        self.rct.be.select(ui_name=self.rct.el['select widget_minute'], num=2).set(minute)
        self.rct.be.button(ui_name=self.rct.el['button ok'], section='Schedule').click(2)
        self.rct.be.button(ui_name=self.rct.el['button def_save']).click(1)
        self.rct.waitWaitingDialogInvisiable()
        
        self.step.genStep('Switch to Scheduled Jobs tab.')
        self.tabnav.switch(self.sjt.menu_nav[1])
        self.sjt.waitWaitingDialogInvisiable()
        
        self.step.genStep('Delete the scheduled job.')
        self.sjt.tb.delete(name)
        self.sjt.be.button(ui_name=self.sjt.el['button delete']).click()
        assert_true(self.sjt.be.text(ui_name=self.sjt.el['text msg_delete_success']).is_displayed())
        
        self.step.genStep('Wait for more than 4 minutes.')
        time.sleep(300)
        
        self.step.genStep('Verify reports are not generated in the scheduled time.')
        exp_reports = self.gms_session.execute(self.cmd_ls % name)
        self.step.genInfo('Expected reports: %s.' % exp_reports)
        assert_true("No such file or directory" in exp_reports)
        
    def tearDown(self):
        try:
            self.tabnav.switch(self.rct.menu_nav[1])
            self.rct.deleteReports()
            Logout().logout()
        except Exception as e:
            self.step.genWarning("Exception: %s" % e)
        finally:
            Sel().quit()
            self.gms_session.execute(self.cmd_cd)
            self.gms_session.execute(self.cmd_rm % self.name)
            self.gms_session.close()
