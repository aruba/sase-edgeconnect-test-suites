import pytest
from api.common.gms_dependency import *
import time,datetime
import calendar
pytestmark = [
    pytest.mark.gms,
    pytest.mark.gms_orch_admin,
    pytest.mark.gettingstartedwizard,
    pytest.mark.test_getting_started_wizard_backup
]
class TestGettingStartedWizardApplyBackup(unittest.TestCase):
    """
    Verify the backup take effect after applying settings via 'Getting Started Wizard'
    author: llei
    """
    def setUp(self):
        self.step = StepGenerator(self.__class__.__doc__)
        self.drive_data = LoadDriveData.getDriveData(os.path.dirname(__file__)+"/drivedata.csv")
        self.login = Login()
        assert_true(self.login.login())
        self.menu = Menu()
        
    def test_gettingStartedWizardBackup(self):
        self.step.genStep('Delete the GMS Backup data in Monitoring-->Scheduled & Historical Jobs')
        self.menu.open(self.menu.el['link monitoring'],self.menu.el['link tabs_scheduled_jobs'])
        self.sjt = ScheduledJobsTab()
        self.sjt.delJobs("Orchestrator Backup")
        self.sjt.be.inputbox(ui_name=self.sjt.el['inputbox search']).set(" ")
        
        self.step.genStep("Open the web page'Getting Started Wizard'.")
        self.menu.open(self.menu.el['link gms_administration'],self.menu.el['link ga_getting_started_wizard'])
        self.gsw = GettingStartedWizard()
        for i in range(3):
            self.gsw.be.link(ui_name=self.gsw.be.el['gms_getting_started_wizard']['link next'],section=self.gsw.be.icon(attr=self.gsw.be.el['gms_getting_started_wizard']['icon wizcontainer']).xpath).click(2)
        
        self.step.genStep('Input the email for the first time, if it is not the first time coming in directly to click Next')
        if self.gsw.be.inputbox(ui_name=self.gsw.be.el['gms_getting_started_wizard_step4']['inputbox email_alarms_to'], section=self.gsw.be.el['gms_getting_started_wizard_step4']['text email_set']).is_displayed():
            self.gsw.be.inputbox(ui_name=self.gsw.be.el['gms_getting_started_wizard_step4']['inputbox email_alarms_to'], section=self.gsw.be.el['gms_getting_started_wizard_step4']['text email_set']).set(self.drive_data["email"][0])
        
        self.gsw.be.link(ui_name=self.gsw.be.el['gms_getting_started_wizard']['link next'],section=self.gsw.be.icon(attr=self.gsw.be.el['gms_getting_started_wizard']['icon wizcontainer']).xpath).click(2)
        
        self.step.genStep('Input every entries')
        hn = self.drive_data["hostname"][0]
        self.dire = self.drive_data["dire"][0]
        un = self.drive_data["username"][0]
        ps = self.drive_data["password"][0]
        list_pr = self.gsw.be.select(ui_name=self.gsw.be.el['gms_getting_started_wizard_step5']['select gms_protocol'], section=self.gsw.be.el['gms_getting_started_wizard_step5']['text dest']).options
        self.step.genInfo('list_pr===%s'% list_pr)
        pt = random.choice(list_pr)
        self.gsw.be.select(ui_name=self.gsw.be.el['gms_getting_started_wizard_step5']['select gms_protocol'], section=self.gsw.be.el['gms_getting_started_wizard_step5']['text dest']).set(pt)
        self.gsw.be.inputbox(ui_name=self.gsw.be.el['gms_getting_started_wizard_step5']['inputbox gms_hostname'], section=self.gsw.be.el['gms_getting_started_wizard_step5']['text dest']).set(hn)
        self.gsw.be.inputbox(ui_name=self.gsw.be.el['gms_getting_started_wizard_step5']['inputbox gms_username'], section=self.gsw.be.el['gms_getting_started_wizard_step5']['text dest']).set(un)
        self.gsw.be.inputbox(ui_name=self.gsw.be.el['gms_getting_started_wizard_step5']['inputbox gms_password'], section=self.gsw.be.el['gms_getting_started_wizard_step5']['text dest']).set(ps)
        self.gsw.be.inputbox(ui_name=self.gsw.be.el['gms_getting_started_wizard_step5']['inputbox gms_directory'], section=self.gsw.be.el['gms_getting_started_wizard_step5']['text dest']).set(self.dire)
        
        self.gsw.be.icon(attr=self.gsw.be.el['gms_getting_started_wizard_step5']['icon add_sche'], section=self.gsw.be.el['gms_getting_started_wizard_step5']['text gms_sched']).click()
        self.gsw.be.button(ui_name=self.gsw.be.el['gms_getting_started_wizard_step5']['button ok']).click()
        time_format_2 = self.gsw.be.textarea(ui_name=self.gsw.be.el['gms_getting_started_wizard_step5']['textarea gms_startdate'], section=self.gsw.be.el['gms_getting_started_wizard_step5']['text gms_sched']).value
        
        
        self.gsw.be.link(ui_name=self.gsw.be.el['gms_getting_started_wizard']['link apply']).click(3)
        self.gsw.be.button(ui_name=self.gsw.be.el['gms_getting_started_wizard_step5']['button close'], section=self.gsw.be.el['gms_getting_started_wizard_step5']['text title_close']).click(1)
        
        time.sleep(30)

        self.step.genStep('Verify the new data has been added in Monitoring-->Scheduled & Historical Jobs')
        self.menu.open(self.menu.el['link monitoring'],self.menu.el['link tabs_scheduled_jobs'])
        self.sjt.be.inputbox(ui_name=self.sjt.el['inputbox search']).set(" ")
        self.sjt.be.button(ui_name=self.sjt.el['button def_refresh']).click(5)
        self.sjt.waitProgressBarInvisiable()
        self.sjt.be.inputbox(ui_name=self.sjt.el['inputbox search']).set('Orchestrator Backup')
        data_after = self.sjt.tb.data(columns = [self.sjt.el['table job'],self.sjt.el['table schedule']])
        self.step.genInfo('data_after===%s'% data_after)
        data_add = ['Orchestrator Backup', time_format_2]
        self.step.genInfo('data_add===%s' % data_add)
        assert_true(data_add in data_after)
        
    def tearDown(self):
        try:
            self.menu.open(self.menu.el['link monitoring'],self.menu.el['link tabs_scheduled_jobs'])
            self.sjt.delJobs("Orchestrator Backup")
            Logout().logout()
        except Exception as e:
            self.step.genWarning("Exception: %s" % e)
        finally:
            Sel().quit()
