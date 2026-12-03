import pytest
from api.common.gms_dependency import *
from api.common.temp_dependency import *
from datetime import datetime, timedelta

pytestmark = [
    pytest.mark.gms,
    pytest.mark.gms_orch_admin,
    pytest.mark.schedule_backup,
    pytest.mark.testScheduleBackupDailyJob
]
class TestschedulebackupDailyJob(ScheduleBackupCreateJobTemp, unittest.TestCase):
    '''
    Sel-1321:Verify a daily schedle backup job can be added successfully and can be executed on schedule.
    author: bdong
    '''
    def init(self):
        self.page = ScheduleBackup()
        time.sleep(5)
    
    def main_process(self):
        self.setDlgScheduleBackup()
        self.step.genStep('Click button "Add".')
        self.page.be.icon(attr=self.page.el['icon add']).click(1)
        
        self.step.genStep('Verify schedule dialog is popped out.')
        sub_dlg = self.page.be.icon(attr=self.page.el['icon whole'], num=2)
        assert_true(sub_dlg.is_enabled())
        
        self.step.genStep('Set the job as every week day.')
        self.page.be.radiobutton(ui_name=self.page.el['radiobutton every_week_day']).click()
        schd_head = 'Every week day'
        
        self.createJobAndVeify(schd_head, sub_sec=sub_dlg)
        
        self.step.genStep('Reopen schedule dialog and change the job to every day.')
        self.menu.open(self.page.menu_nav[0],self.page.menu_nav[1])
        time.sleep(2)
        self.page.be.icon(attr=self.page.el['icon add']).click(2)
        sub_dlg = self.page.be.icon(attr=self.page.el['icon whole'], num=2)
        self.page.be.radiobutton(ui_name=self.page.el['radiobutton every_day']).click()
        schd_head = 'Every day'
        
        self.step.genStep('Set time to make the job is executed 2 minutes later.')
        timedt = datetime.now() - self.now
        first_time = self.dt_now + timedt + timedelta(seconds=120)
        dt_later_str = (first_time).strftime(self.time_fmt)
        at_hour, at_min = dt_later_str[10:12], dt_later_str[13:15]
        self.step.genStep('Set the time.')
        sel_hour = self.page.be.select(ui_name=self.page.el['text at'], section=sub_dlg.xpath, num=1)
        sel_min = self.page.be.select(ui_name=self.page.el['text at'], section=sub_dlg.xpath, num=2)
        sel_hour.set(at_hour)
        sel_min.set(at_min)
        self.page.be.button(ui_name=self.page.el['button ok'], section=sub_dlg.xpath).click(0.5)
        real_schd = self.page.be.textarea(ui_name=self.page.el['text def_schedule']).value
        self.page.be.button(ui_name=self.page.el['button def_save']).click()
        TabNav().switch(self.page.be.el['gms_main_menu']['link tabs_scheduled_jobs'])
        
        self.step.genStep('Sleep 180 seconds.')
        time.sleep(180)
        
        self.step.genStep('Refresh page of schedule jobs and verify values of "Last Run", "Next Run" and "Status" are changed and right.')
        self.sjt.be.icon(attr=self.sjt.be.el['common_element']['icon refresh_btn']).click(2)
        last_time = dt_later_str + self.tz
        partial_msg = 'Success - ' + last_time +  ' - Backing up Appliances Config to Orchestrator Database'
        did_job_sch = self.sjt.tb.data(columns='',included=False)[0]
        status_sch = did_job_sch.pop()
        assert_true(partial_msg in status_sch)
        next_time = (first_time + timedelta(days=1)).strftime(self.time_fmt)+self.tz
        assert_equal(did_job_sch, ['Orchestrator Backup', 'All appliances', self.job_desc, real_schd, last_time, next_time])
        
        self.step.genStep('Switch to page of "Historical Jobs" and verify this job is added to this table and all values about it are right.')
        self.sjt.be.button(ui_name=self.sjt.el['button def_historical_jobs']).click(2)
        did_job = [x for x in self.sjt.tb.data(columns=self.sjt.be.el['gms_historical_jobs']['table hdr_hj_dura'], included=False) if x[2] == self.job_desc][0]
        status = did_job.pop()
        assert_true(partial_msg in status)
        assert_equal(did_job, ['Orchestrator Backup', 'All appliances', self.job_desc, last_time])
        
        self.step.genStep('Veify backup files are generated in scp server.')
        login_info = {'mgmt_addr': self.drive_data["hostname"][0], 'login':self.drive_data["username"][0] , 'password':self.drive_data["password"][0]}
        time.sleep(60)
        sess = session.Traffic_Generator(login_info)
        sess.execute('cd %s' % self.drive_data["dire"][0])
        filename = re.findall(r' (\S+\.zip) ', status)[0]
        dire_filename = self.drive_data["dire"][0]+filename
        ls_result = sess.execute('ls %s' % dire_filename)
        assert_false("No such file or directory" in ls_result)
        
        self.step.genStep('Set user name to incorrect and reset job description.')
        self.menu.open(self.page.menu_nav[0],self.page.menu_nav[1])
        self.page.be.inputbox(ui_name=self.page.el['inputbox def_use']).set('wrong-user')
        job_desc = genRandomChar('Alphabet', 12)
        self.page.be.inputbox(ui_name=self.page.el['inputbox def_descript'], section=self.page.el['text def_schedule']).set(job_desc)
        self.page.be.icon(attr=self.page.el['icon add']).click(2)
        sub_dlg = self.page.be.icon(attr=self.page.el['icon whole'], num=2)
        
        self.step.genStep('Set time to make the job is executed 2 minutes later.')
        timedt = datetime.now() - self.now
        sec_time = self.dt_now + timedt + timedelta(seconds=120)
        dt_later_str = (sec_time).strftime(self.time_fmt)
        at_hour, at_min = dt_later_str[10:12], dt_later_str[13:15]
        self.step.genStep('Set the time.')
        sel_hour = self.page.be.select(ui_name=self.page.el['text at'], section=sub_dlg.xpath, num=1)
        sel_min = self.page.be.select(ui_name=self.page.el['text at'], section=sub_dlg.xpath, num=2)
        sel_hour.set(at_hour)
        sel_min.set(at_min)
        self.page.be.button(ui_name=self.page.el['button ok'], section=sub_dlg.xpath).click(0.5)
        real_schd = self.page.be.textarea(ui_name=self.page.el['text def_schedule']).value
        self.page.be.button(ui_name=self.page.el['button def_save']).click()
        TabNav().switch(self.page.be.el['gms_main_menu']['link tabs_scheduled_jobs'])
        time.sleep(10)
        self.sjt.be.button(ui_name=self.sjt.el['button def_scheduled_jobs']).click(2)
        
        self.step.genStep('Sleep 180 seconds.')
        time.sleep(180)
        
        self.step.genStep('Refresh page of schedule jobs and verify values of "Last Run", "Next Run" and "Status" are changed and right.')
        self.sjt.be.icon(attr=self.sjt.be.el['common_element']['icon refresh_btn']).click()
        last_time = dt_later_str + self.tz
        partial_msg = 'Failed - ' + last_time +  ' - Backing up Appliances Config to Orchestrator Database'
        partial_msg1 = 'Orchestrator backup job failed: Backup created, but upload failed.'
        did_job_sch = self.sjt.tb.data(columns='',included=False)[0]
        status_sch = did_job_sch.pop()
        assert_true(partial_msg in status_sch)
        assert_true(partial_msg1 in status_sch)
        next_time = (sec_time + timedelta(days=1)).strftime(self.time_fmt)+self.tz
        assert_equal(did_job_sch, ['Orchestrator Backup', 'All appliances', job_desc, real_schd, last_time, next_time])
        
        self.step.genStep('Switch to page of "Historical Jobs" and verify this job is added to this table and all values about it are right.')
        self.sjt.be.button(ui_name=self.sjt.el['button def_historical_jobs']).click(2)
        did_job = [x for x in self.sjt.tb.data(columns=self.sjt.be.el['gms_historical_jobs']['table hdr_hj_dura'], included=False) if x[2] == job_desc][0]
        status = did_job.pop()
        assert_true(partial_msg in status)
        assert_true(partial_msg1 in status)
        assert_equal(did_job, ['Orchestrator Backup', 'All appliances', job_desc, last_time])
        
        self.step.genStep('Reset the user name to correct and reset job description.')
        self.menu.open(self.page.menu_nav[0],self.page.menu_nav[1])
        self.page.be.inputbox(ui_name=self.page.el['inputbox def_use']).set(self.drive_data["username"][0])
        job_desc = genRandomChar('Alphabet', 12)
        self.page.be.inputbox(ui_name=self.page.el['inputbox def_descript'], section=self.page.el['text def_schedule']).set(job_desc)
        self.page.be.text(ui_name=self.page.el['text edit']).click(1)
        sub_dlg = self.page.be.icon(attr=self.page.el['icon whole'], num=2)
        
        self.step.genStep('Set time to make the job is executed 2 minutes later.')
        timedt = datetime.now() - self.now
        third_time = self.dt_now + timedt + timedelta(seconds=120)
        dt_later_str = (third_time).strftime(self.time_fmt)
        at_hour, at_min = dt_later_str[10:12], dt_later_str[13:15]
        self.step.genStep('Set the time.')
        sel_hour = self.page.be.select(ui_name=self.page.el['text at'], section=sub_dlg.xpath, num=1)
        sel_min = self.page.be.select(ui_name=self.page.el['text at'], section=sub_dlg.xpath, num=2)
        sel_hour.set(at_hour)
        sel_min.set(at_min)
        self.page.be.button(ui_name=self.page.el['button ok'], section=sub_dlg.xpath).click(0.5)
        real_schd = self.page.be.textarea(ui_name=self.page.el['text def_schedule']).value
        self.page.be.button(ui_name=self.page.el['button def_save']).click()
        TabNav().switch(self.page.be.el['gms_main_menu']['link tabs_scheduled_jobs'])
        time.sleep(5)
        self.sjt.be.button(ui_name=self.sjt.el['button def_scheduled_jobs']).click(2)
        
        self.step.genStep('Make a appliance is unreachable.')
        time.sleep(45)
        app_sess = ApplianceSession(ApMgmGlobals.getAppliance())
        app_sess.execute('reboot')
        app_sess.close()
        
        time.sleep(35)
        app_sess = ApplianceSession(ApMgmGlobals.getOtherAppliance())
        app_sess.execute('reboot')
        app_sess.close()
        
        self.step.genStep('Sleep 150 seconds.')
        time.sleep(120)
        
        self.step.genStep('Refresh page of schedule jobs and verify values of "Last Run", "Next Run" and "Status" are changed and right.')
        self.sjt.be.icon(attr=self.sjt.be.el['common_element']['icon refresh_btn']).click()
        last_time = dt_later_str + self.tz
        partial_msg = 'Success - ' + last_time +  ' - Backing up Appliances Config to Orchestrator Database'
        partial_msg1 = 'Appliances Backup Completed, but it failed for some appliances.'
        did_job_sch = self.sjt.tb.data(columns='',included=False)[0]
        status_sch = did_job_sch.pop()
        assert_true(partial_msg in status_sch)
        assert_true(partial_msg1 in status_sch)
        next_time = (third_time + timedelta(days=1)).strftime(self.time_fmt)+self.tz
        assert_equal(did_job_sch, ['Orchestrator Backup', 'All appliances', job_desc, real_schd, last_time, next_time])
        
        self.step.genStep('Switch to page of "Historical Jobs" and verify this job is added to this table and all values about it are right.')
        self.sjt.be.button(ui_name=self.sjt.el['button def_historical_jobs']).click(2)
        did_job = [x for x in self.sjt.tb.data(columns=self.sjt.be.el['gms_historical_jobs']['table hdr_hj_dura'], included=False) if x[2] == job_desc][0]
        status = did_job.pop()
        assert_true(partial_msg in status)
        assert_true(partial_msg1 in status)
        assert_equal(did_job, ['Orchestrator Backup', 'All appliances', job_desc, last_time])
        
        self.step.genStep('Reset job description.')
        self.menu.open(self.page.menu_nav[0],self.page.menu_nav[1])
        job_desc = genRandomChar('Alphabet', 12)
        self.page.be.inputbox(ui_name=self.page.el['inputbox def_descript'], section=self.page.el['text def_schedule']).set(job_desc)
        self.page.be.text(ui_name=self.page.el['text edit']).click(5)
        sub_dlg = self.page.be.icon(attr=self.page.el['icon whole'], num=2)
        
        self.step.genStep('Set time to make the job is executed 2 minutes later.')
        timedt = datetime.now() - self.now
        fouth_time = self.dt_now + timedt + timedelta(seconds=120)
        dt_later_str = (fouth_time).strftime(self.time_fmt)
        at_hour, at_min = dt_later_str[10:12], dt_later_str[13:15]
        self.step.genStep('Set the time.')
        sel_hour = self.page.be.select(ui_name=self.page.el['text at'], section=sub_dlg.xpath, num=1)
        sel_min = self.page.be.select(ui_name=self.page.el['text at'], section=sub_dlg.xpath, num=2)
        sel_hour.set(at_hour)
        sel_min.set(at_min)
        self.page.be.button(ui_name=self.page.el['button ok'], section=sub_dlg.xpath).click(0.5)
        real_schd = self.page.be.textarea(ui_name=self.page.el['text def_schedule']).value
        self.page.be.button(ui_name=self.page.el['button def_save']).click()
        TabNav().switch(self.page.be.el['gms_main_menu']['link tabs_scheduled_jobs'])
        time.sleep(5)
        self.sjt.be.button(ui_name=self.sjt.el['button def_scheduled_jobs']).click(2)
        
        self.step.genStep('Only one job is in schedule table and all the values about this job are corrrect.')
        self.sjt.be.icon(attr=self.sjt.be.el['common_element']['icon refresh_btn']).click(2)
        did_job_sch = self.sjt.tb.data(columns='',included=False)
        assert_equal(1, len(did_job_sch))
        did_job_sch = did_job_sch[0]
        status_sch = did_job_sch.pop()
        assert_true(partial_msg in status_sch)
        assert_true(partial_msg1 in status_sch)
        next_time = dt_later_str + self.tz
        assert_equal(did_job_sch, ['Orchestrator Backup', 'All appliances', job_desc, real_schd, last_time, next_time])
        
        self.step.genStep('Delete this job.')
        self.sjt.delJobs()
        
        self.step.genStep('Sleep 200 seconds.')
        time.sleep(200)
        
        self.step.genStep('Switch to page of "Historical Jobs" and verify this job is not executed again.')
        self.sjt.be.button(ui_name=self.sjt.el['button def_historical_jobs']).click(2)
        did_job = [x for x in self.sjt.tb.data(columns=self.sjt.be.el['gms_historical_jobs']['table hdr_hj_dura'], included=False) if x[2] == job_desc]
        assert_equal([], did_job)
        
    def test_scheduleBackupDailyJob(self):
        self.scheduleBackupCreateJobTemp()

