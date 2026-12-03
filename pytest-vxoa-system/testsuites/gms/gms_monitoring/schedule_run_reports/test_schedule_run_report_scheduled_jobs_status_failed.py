import pytest
from api.common.gms_dependency import *
from datetime import datetime, timedelta
import gmsCliHelper

pytestmark = [
    pytest.mark.gms,
    pytest.mark.gms_monitoring,
    pytest.mark.schedule_run_reports,
    pytest.mark.test_schedule_run_report_scheduled_jobs_status_failed
]
class TestReportScheduledJobsStatusFailed(unittest.TestCase):
    """
    Verify related info will be updated when scheduled job is failed to run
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
    
    def __verifyJob(self, interval=2, loops=30, display=True):
        self.step.genStep('Click on Refresh button and verify expected job "%s" is displayed: %s.' % (self.exp_job, display))
        for i in range(loops):
            self.sjt.be.button(ui_name=self.sjt.el['button def_refresh']).click()
            self.sjt.waitProgressBarInvisiable()
            ui = self.sjt.tb.data(self.cols, True)
            if (self.exp_job in ui) == display:
                return True
            time.sleep(interval)
        return False
        
    def test_ReportScheduledJobsStatusFailed(self):
        self.step.genStep('Create a report.')
        name = genRandomChar('alphabet', 8)
        self.rct.createReport(name)
        for val in list(self.rct.be.dict_filter(self.rct.el, ['checkbox def_atc', 'checkbox def_tc', 'checkbox def_acc']).values()):
            self.rct.be.checkbox(ui_name=val, section=self.rct.be.icon(attr=self.rct.el['icon el_section']).xpath).set(False)
        self.rct.be.checkbox(ui_name=self.rct.el['checkbox def_atc_app_bw'], section=self.rct.be.icon(attr=self.rct.el['icon el_section']).xpath).set(True)
        self.rct.be.button(ui_name=self.rct.el['button def_save']).click(1)
        self.rct.waitWaitingDialogInvisiable()
        
        self.step.genStep('Configure SMTP in report with invalid settings.')
        self.menu.open(self.smtp.menu_nav[0], self.smtp.menu_nav[1])
        self.smtp.configSMTP(self.drive_data['smtp_invalid'])
        
        self.step.genStep('Set "Starting" field with a value 4 minutes later than current time and save.')
        self.rct.be.text(ui_name=self.rct.el['text def_edit']).click(1)
        self.rct.be.radiobutton(ui_name=self.rct.el['radiobutton widget_daily_every_day']).set(True)
        
        start_on = self.rct.be.inputbox(ui_name=self.rct.el['inputbox widget_starting_on']).value
        start_on_split = start_on.split()
        strptime = datetime.strptime(start_on_split[1], self.time_fmt_raw) + timedelta(minutes=4)
        hour = str(strptime.hour) if strptime.hour > 9 else "0"+str(strptime.hour)
        minute = str(strptime.minute) if strptime.minute > 9 else "0"+str(strptime.minute)
        
        self.rct.be.select(ui_name=self.rct.el['select widget_hour']).set(hour)
        self.rct.be.select(ui_name=self.rct.el['select widget_minute'], num=2).set(minute)
        self.rct.be.button(ui_name=self.rct.el['button ok'], section='Schedule').click(1)
        self.rct.be.button(ui_name=self.rct.el['button def_save']).click(1)
        self.rct.waitWaitingDialogInvisiable()
        
        self.step.genStep('Clear all webreports before the scheduled job is running.')
        self.gms_session.execute(self.cmd_cd)
        self.gms_session.execute(self.cmd_rm % name)
        
        self.step.genStep('Switch to Scheduled Jobs tab.')
        self.tabnav.switch(self.sjt.menu_nav[1])
        self.sjt.waitWaitingDialogInvisiable()
        
        self.cols = [self.sjt.el['table description'], self.sjt.el['table status']]
        self.step.genStep('Verify %s columns are updated.' % self.cols)
        self.exp_job = [name, '']
        assert_true(self.__verifyJob())
        
        self.step.genStep('When reaching the starting date, verify columns %s are updated.' % self.cols)
        self.exp_job = [name, 'Started - Running report...']
        assert_true(self.__verifyJob(2,60))
        
        self.step.genStep('Verify failed reason is correct: %s.' % (self.sjt.el['text failed_to_run_job'] % name))
        assert_true(self.__verifyJob(interval=10, loops=60, display=False))
        ui = self.sjt.tb.data([self.sjt.el['table description'], self.sjt.el['table status']], True)
        failed_reason = [x for x in ui if name in x][0][1]
        assert_true(self.sjt.el['text failed_to_run_job'] % name in failed_reason)
        
        self.step.genStep('Verify reports are generated after the scheduled job is run.')
        exp_reports = self.gms_session.execute(self.cmd_ls % name)
        self.step.genInfo('Expected reports: %s.' % exp_reports)
        assert_true(exp_reports)
        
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
            self.gms_session.execute(self.cmd_rm)
            self.gms_session.close()
