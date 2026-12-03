import pytest
from api.common.gms_dependency import *

pytestmark = [
    pytest.mark.gms,
    pytest.mark.gms_orch_admin,
    pytest.mark.schedule_backup,
    pytest.mark.testScheduleBackupUserRole,
    pytest.mark.userrole
]
class TestschedulebackupUserRole(unittest.TestCase):
    '''
    Sel-1331:Verify monitor user and mgmt user works well.
    author: bdong
    '''
    
    def setUp(self):
        self.step = StepGenerator(self.__class__.__doc__)
        self.drive_data = LoadDriveData.getDriveData(os.path.dirname(__file__)+"/drivedata.csv")
        self.menu = Menu()
        self.sob = ScheduleBackup()
        self.init_el = self.sob.be.el['initialization']
        self.common_el = self.sob.be.el['common_element']
        
    def __verify(self, user):
        assert_true(Login().login(user,user))
        time.sleep(3)
        self.menu.open(self.sob.menu_nav[0], self.sob.menu_nav[1])
        if user == self.init_el['text mgmt_user']:
            hn = self.drive_data["hostname"][0]
            un = self.drive_data["username"][0]
            pd = self.drive_data["password"][0]
            dire = self.drive_data["dire"][0]
            whl_dlg = self.sob.be.icon(attr=self.sob.el['icon whole']).xpath
            
            self.step.genStep('Create schedule job.')
            self.sob.be.inputbox(ui_name=self.sob.el['inputbox def_hostname'], section=whl_dlg).set(hn)
            self.sob.be.inputbox(ui_name=self.sob.el['inputbox def_use'], section=whl_dlg).set(un)
            self.sob.be.inputbox(ui_name=self.sob.el['inputbox def_pass'], section=whl_dlg).set(pd)
            self.sob.be.inputbox(ui_name=self.sob.el['inputbox def_directory'], section=whl_dlg).set(dire)
            self.sob.be.icon(attr=self.sob.el['icon add'], section=whl_dlg).click(1)
            self.sob.be.button(ui_name=self.sob.el['button ok']).click(1)
            job_des = genRandomChar('alphabet', 12)
            self.sob.be.inputbox(ui_name=self.sob.el['inputbox def_descript'], section=whl_dlg).set(job_des)
            self.sob.be.button(ui_name=self.sob.el['button def_save'], section=whl_dlg).click()
            
            self.step.genStep('Verify this job can be add successfully.')
            assert_true(self.sob.be.text(ui_name=self.sob.el['text success_msg']).is_displayed())
            
            self.step.genStep('Verify this job has been added into table of schedule jobs.')
            self.sjt=ScheduledJobsTab()
            self.menu.open(self.sjt.menu_nav[0], self.sjt.menu_nav[1])
            table_data = self.sjt.tb.data()
            job_names = [td[2] for td in table_data]
            assert_true(job_des in job_names)
            
        else:
            self.step.genStep("Verify that the '%s' user can not open the setting page." % self.sob.be.el['gms_user_management']['text role_net_mon'])
            assert_true(self.sob.be.text(ui_name=self.common_el['text no_permission_dialog']).is_displayed())
            self.sob.be.button(ui_name=self.common_el['button no_permission_dialog_close']).click(1)
            Logout().logout()
        
    def test_scheduleBackupUserRole(self):
        self.step.genStep("Login GMS via monitor user.")
        self.__verify(self.init_el['text mon_user'])
        
        self.step.genStep("Login GMS via management user.")
        self.__verify(self.init_el['text mgmt_user'])
            
    def tearDown(self):
        try:
            Logout().logout()
        except Exception as e:
            self.step.genWarning("Exception: %s" % e)
        finally:
            Sel().quit()
