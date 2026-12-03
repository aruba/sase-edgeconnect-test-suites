from api.common.gms_dependency import *
from datetime import *
import time

class ScheduleBackupCreateJobTemp(object):
    """
    Steps of this template:
        1. Set all correct parameters for creating job.
        2. Click button "Add".
        3. Verify schedule dialog is popped out.
        4. Set option to daily or weekly.
        5. Set the time.
        6. Click Ok and verify schedule dialog is closed.
        7. Verify the schedule text is right.
        8. Click button save then open tab schedule&historical job and verify this job is add to table of schedule jobs and all colums are right.
        9. Restore everything.
    author: bdong
    """
    #Overload the 'init' method to initialize variable
    def init(self):
        #Define the page api instance
        self.page = None
        sub_sec = None
        
    def restore(self):
        pass
        
    def before(self):
        #Hook the 'before' method for add additional operations before testing.
        pass
        
    def after(self):
        #Hook the 'after' method for adding additional operations after testing.
        pass
        
    def setDlgScheduleBackup(self):
        self.step.genStep("Set all correct parameters for creating job.")
        self.menu.open(self.page.menu_nav[0],self.page.menu_nav[1])
        hn = self.drive_data["hostname"][0]
        un = self.drive_data["username"][0]
        pd = self.drive_data["password"][0]
        dire = self.drive_data["dire"][0]
        whl_dlg = self.page.be.icon(attr=self.page.el['icon whole'])
        self.page.be.select(ui_name=self.page.el['select def_protocol'], section=whl_dlg.xpath).set('FTP')
        self.page.be.inputbox(ui_name=self.page.el['inputbox def_hostname'], section=whl_dlg.xpath).set(hn)
        self.page.be.inputbox(ui_name=self.page.el['inputbox def_use'], section=whl_dlg.xpath).set(un)
        self.page.be.inputbox(ui_name=self.page.el['inputbox def_pass'], section=whl_dlg.xpath).set(pd)
        self.page.be.inputbox(ui_name=self.page.el['inputbox def_directory'], section=whl_dlg.xpath).set(dire)
        self.job_desc = genRandomChar('Alphabet', 12)
        self.page.be.inputbox(ui_name=self.page.el['inputbox def_descript'], section=whl_dlg.xpath).set(self.job_desc)
        
    def createJobAndVeify(self, schd_head, sub_sec=None, timedt=3600):
        self.page.be.button(ui_name=self.page.el['button ok'], section=sub_sec.xpath).click(1)
        self.page.be.icon(attr=self.page.el['icon add']).click(3)
        calendar_time = self.page.be.inputbox(ui_name=self.page.el['inputbox starting_on'], section=sub_sec).value
        time_str = calendar_time[0:-4]
        self.tz = calendar_time[-4:]
        self.time_fmt = '%d-%b-%y %H:%M'
        self.dt_now = datetime.strptime(time_str, self.time_fmt)
        self.now = datetime.now()
        dt_later = self.dt_now + timedelta(seconds=timedt)
        dt_later_str = (dt_later).strftime(self.time_fmt)
        at_hour = dt_later_str[10:12]
        at_min = dt_later_str[13:15]
        #next_run_time = dt_later_str + self.tz
        
        self.step.genStep('Set the time.')
        sel_hour = self.page.be.select(ui_name=self.page.el['text at'], section=sub_sec.xpath, num=1)
        sel_min = self.page.be.select(ui_name=self.page.el['text at'], section=sub_sec.xpath, num=2)
        sel_hour.set(at_hour)
        sel_min.set(at_min)
        if at_hour[0] == '0':
            at_hour = at_hour[1]
        schd_tail = ' at ' + str(at_hour) + ':' + str(at_min) + ' starting '
        schd_str = schd_head + schd_tail
        
        self.step.genStep('Click Ok and verify schedule dialog is closed.')
        self.page.be.button(ui_name=self.page.el['button ok'], section=sub_sec.xpath).click(0.5)
        assert_false(sub_sec.is_displayed())
        
        self.step.genStep('Verify the schedule text is right.')
        real_schd = self.page.be.textarea(ui_name=self.page.el['text def_schedule']).value
        assert_true(schd_str in real_schd)
        
        self.step.genStep('Click button save then open tab schedule&historical job and verify this job is add to table of schedule jobs and all colums are right.')
        self.page.be.button(ui_name=self.page.el['button def_save']).click()
        TabNav().switch(self.page.be.el['gms_main_menu']['link tabs_scheduled_jobs'])
        time.sleep(10)
        self.sjt.be.icon(attr=self.sjt.be.el['common_element']['icon refresh_btn']).click(10)
        assert_equal(self.sjt.tb.data(columns=['', self.sjt.el['table last_run'], self.sjt.el['table next_run']],included=False)[0], ['Orchestrator Backup', 'All appliances', self.job_desc, real_schd,''])
            
    def setUp(self):
        self.step = StepGenerator(self.__class__.__doc__)
        self.drive_data = LoadDriveData.getDriveData(os.path.dirname(sys.modules[self.__class__.__module__].__file__)+"/drivedata.csv")
        assert_true(Login().login())
        self.init()
        self.menu = Menu()
        self.sjt=ScheduledJobsTab()
        self.menu.open(self.sjt.menu_nav[0],self.sjt.menu_nav[1])
        time.sleep(5)
        self.sjt.be.button(ui_name=self.sjt.el['button def_scheduled_jobs']).click(2)
        time.sleep(10)
        self.sjt.delJobs()
    
    def scheduleBackupCreateJobTemp(self):
        self.before()
        
        self.main_process()
        
        self.after()
        
    def tearDown(self):
        try:
            Logout().logout()
        except Exception as e:
            self.step.genWarning("Exception: %s" % e)
        finally:
            Sel().quit()
