import lab_credentials
import pytest
from api.common.gms_dependency import *

pytestmark = [
    pytest.mark.gms,
    pytest.mark.gms_maintenance,
    pytest.mark.configurationhistory,
    pytest.mark.test_configuration_history_autobackup_bysystem,
    pytest.mark.skip()
]
class TestConfigurationHistoryAutobackupBysystem(unittest.TestCase):
    """
    Verify one new data will be added into the table 'Configuration History' after system cron backup.
    author: llei
    """
    def setUp(self):
        self.step = StepGenerator(self.__class__.__doc__)
        self.drive_data = LoadDriveData.getDriveData(os.path.dirname(sys.modules[self.__class__.__module__].__file__)+"/drivedata.csv")
        self.login = Login()
        assert_true(self.login.login())
        self.tree = DynaTree()
        self.gms_menu = Menu()
        self.report = ConfigurationHistoryTab()
        self.current_tab = None
        
    def test_configurationHistoryAutobackupBysystem(self):
        self.step.genStep("Select two appliance")
        self.tree.select(self.report.tl['link tree_root'])
        
        self.step.genStep('Delete the testing data in table Configuration History.')
        self.gms_menu.open(self.report.menu_nav[0], self.report.menu_nav[1])
        self.current_tab = self.report.menu_nav[1]
        self.report.delCfg()
        data_all = self.report.tb.data()
        before_data_len = len(data_all)
        assert_equal(before_data_len,0)
        self.step.genInfo('before_data_len==%s.' %before_data_len)
        self.report.be.button(ui_name=self.report.el['button close'], section=self.report.el['text title']).click()
        self.current_tab = None
        
        self.step.genStep('Auto Backup appliance by system.Orchestrator Administration--> Getting Started Wizard,Change the Data/Time to Manual, set the time to 11:58')
        self.gms_menu.open(self.gms_menu.el['link gms_administration'],self.gms_menu.el['link ga_getting_started_wizard'])
        self.gsw = GettingStartedWizard()
        self.current_tab = self.gms_menu.el['link ga_getting_started_wizard']
        
        for i in range(2):
            self.gsw.be.link(ui_name=self.gsw.be.el['gms_getting_started_wizard']['link next'],section=self.gsw.be.icon(attr=self.gsw.be.el['gms_getting_started_wizard']['icon wizcontainer']).xpath).click(2)
        
        self.step.genStep('Change the Data/Time to Manual, set the time to 11:58:00 in Step3')
        ntp_svr = self.gsw.be.inputbox(ui_name=self.gsw.be.el['gms_getting_started_wizard_step3']['inputbox server1']).value
        self.gsw.be.radiobutton(ui_name=self.gsw.be.el['gms_getting_started_wizard_step3']['radiobutton manual']).click()
        self.gsw.be.inputbox(ui_name=self.gsw.be.el['gms_getting_started_wizard_step3']['inputbox time'], section=self.gsw.be.el['gms_getting_started_wizard_step3']['text data_time_title']).set('11:56:00')
        
        self.gsw.be.link(ui_name=self.gsw.be.el['gms_getting_started_wizard']['link next'],section=self.gsw.be.icon(attr=self.gsw.be.el['gms_getting_started_wizard']['icon wizcontainer']).xpath).click(2)
        
        self.step.genStep('Input the email for the first time, if it is not the first time coming in directly to click Next')
        if self.gsw.be.inputbox(ui_name=self.gsw.be.el['gms_getting_started_wizard_step4']['inputbox email_reports_to'], section=self.gsw.be.el['gms_getting_started_wizard_step4']['text email_set']).is_displayed():
            self.gsw.be.inputbox(ui_name=self.gsw.be.el['gms_getting_started_wizard_step4']['inputbox send_test_email_to'], section=self.gsw.be.el['gms_getting_started_wizard_step4']['text email_set']).set(self.drive_data["email"][0])
            self.gsw.be.inputbox(ui_name=self.gsw.be.el['gms_getting_started_wizard_step4']['inputbox email_reports_to'], section=self.gsw.be.el['gms_getting_started_wizard_step4']['text email_set']).set(self.drive_data["email"][0])
        if self.gsw.be.inputbox(ui_name=self.gsw.be.el['gms_getting_started_wizard_step4']['inputbox email_alarms_to'], section=self.gsw.be.el['gms_getting_started_wizard_step4']['text email_set']).is_displayed():
            self.gsw.be.inputbox(ui_name=self.gsw.be.el['gms_getting_started_wizard_step4']['inputbox email_alarms_to'], section=self.gsw.be.el['gms_getting_started_wizard_step4']['text email_set']).set(self.drive_data["email"][0])
        
        self.gsw.be.link(ui_name=self.gsw.be.el['gms_getting_started_wizard']['link next'],section=self.gsw.be.icon(attr=self.gsw.be.el['gms_getting_started_wizard']['icon wizcontainer']).xpath).click(2)
        
        self.gsw.be.link(ui_name=self.gsw.be.el['gms_getting_started_wizard']['link apply']).click(3)
        self.gsw.be.button(ui_name=self.gsw.be.el['gms_getting_started_wizard_step5']['button close_x'], section=self.gsw.be.el['gms_getting_started_wizard_step5']['text title_close']).click(1)
        time.sleep(300)

        self.current_tab = None
        self.step.genStep('Verfity the new data has been added into "Configuration History" table.')
        self.gms_menu.open(self.report.menu_nav[0], self.report.menu_nav[1])
        self.current_tab = self.report.menu_nav[1]
        after_data = self.report.tb.data()
        after_data_len = len(after_data)
        assert_equal(after_data_len,before_data_len+2)
        
        self.step.genStep('Delete the testing data.')
        self.report.delCfg()
        self.report.be.button(ui_name=self.report.el['button close'], section=self.report.el['text title']).click() 
        self.current_tab = None
        self.step.genStep('Reduction the testing data in Orchestrator Administration--> Getting Started Wizard')
        self.gms_menu.open(self.gms_menu.el['link gms_administration'],self.gms_menu.el['link ga_getting_started_wizard'])
        self.current_tab = self.gms_menu.el['link ga_getting_started_wizard']
        
        for i in range(2):
            self.gsw.be.link(ui_name=self.gsw.be.el['gms_getting_started_wizard']['link next'],section=self.gsw.be.icon(attr=self.gsw.be.el['gms_getting_started_wizard']['icon wizcontainer']).xpath).click(2)
        
        self.gsw.be.radiobutton(ui_name=self.gsw.be.el['gms_getting_started_wizard_step3']['radiobutton ntp']).click()
        if ntp_svr == '':
            ntp_svr = (lab_credentials.get('ip_2920'))
        self.gsw.be.inputbox(ui_name=self.gsw.be.el['gms_getting_started_wizard_step3']['inputbox server1']).set(ntp_svr)
        
        for i in range(3):
            self.gsw.be.link(ui_name=self.gsw.be.el['gms_getting_started_wizard']['link next'],section=self.gsw.be.icon(attr=self.gsw.be.el['gms_getting_started_wizard']['icon wizcontainer']).xpath).click(2)
        
        self.gsw.be.link(ui_name=self.gsw.be.el['gms_getting_started_wizard']['link apply']).click(3)
        self.current_tab == None
        
    def tearDown(self):
        try:
            if self.current_tab == None:
                Logout().logout()
            elif self.current_tab == self.report.menu_nav[1]:
                self.report.be.button(ui_name=self.report.el['button close'], section=self.report.el['text title']).click()
                Logout().logout()
            elif self.current_tab == self.gms_menu.el['link ga_getting_started_wizard']:
                self.gsw.be.button(ui_name=self.gsw.be.el['gms_getting_started_wizard_step']['button close'], section=self.gsw.be.el['gms_getting_started_wizard_step']['title getting_started_wizard']).click(1)
                Logout().logout()
        except Exception as e:
            self.step.genWarning("Exception: %s" % e)
        finally:
            Sel().quit()
        
