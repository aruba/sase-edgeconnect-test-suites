import pytest
from api.common.gms_dependency import *
pytestmark = [
    pytest.mark.gms,
    pytest.mark.gms_orch_admin,
    pytest.mark.gettingstartedwizard,
    pytest.mark.test_getting_started_wizard_apply_setting
]
class TestGettingStartedWizardApplySetting(unittest.TestCase):
    """
    Verify the setting take effect after applying settings via 'Getting Started Wizard'
    author: wchen
    """
    def setUp(self):
        self.step = StepGenerator(self.__class__.__doc__)
        self.drive_data = LoadDriveData.getDriveData(os.path.dirname(__file__)+"/drivedata.csv")
        self.login = Login()
        assert_true(self.login.login())
        self.menu = Menu()
        self.menu.open(self.menu.el['link gms_administration'],self.menu.el['link ga_getting_started_wizard'])
        self.gsw = GettingStartedWizard()
        
    def __setHostnameViaGSW(self,hostname):
        self.step.genStep("Change settings.")
        self.step.genInfo("Set hostname as: '%s'." % hostname)
        email_name = self.drive_data["email"][0]

        self.gsw.be.inputbox(ui_name=self.gsw.be.el['gms_getting_started_wizard_step1']["inputbox hostname"],section=self.gsw.be.icon(attr=self.gsw.be.el['gms_getting_started_wizard']['icon wizcontainer']).xpath).set(hostname)
        for i in range(4):
            i += 1
            self.gsw.be.link(ui_name=self.gsw.be.el['gms_getting_started_wizard']['link next'],section=self.gsw.be.icon(attr=self.gsw.be.el['gms_getting_started_wizard']['icon wizcontainer']).xpath).click(2)
            if i == 3 and self.gsw.be.inputbox(ui_name=self.gsw.be.el['gms_getting_started_wizard_step4']['inputbox email_alarms_to'],section=self.gsw.be.icon(attr=self.gsw.be.el['gms_getting_started_wizard']['icon wizcontainer'],ignore_hidden=True).xpath).is_displayed():
                self.gsw.be.inputbox(ui_name=self.gsw.be.el['gms_getting_started_wizard_step4']['inputbox email_alarms_to'],section=self.gsw.be.icon(attr=self.gsw.be.el['gms_getting_started_wizard']['icon wizcontainer']).xpath).set(email_name)
        self.gsw.be.link(ui_name=self.gsw.be.el['gms_getting_started_wizard']['link apply']).click(3)
    
        assert_true(self.gsw.be.text(ui_name=self.gsw.be.el['gms_getting_started_wizard_step5']['text summary'],section=self.gsw.be.icon(attr=self.gsw.be.el['gms_getting_started_wizard_step5']['icon dialog_title'],ignore_hidden = True)).is_displayed())
        assert_true(self.gsw.be.text(ui_name=self.gsw.be.el['gms_getting_started_wizard_step5']['text ch_msg'],section=self.gsw.be.icon(attr=self.gsw.be.el['common_element']['icon dialog_content'])).is_displayed())
        assert_true(self.gsw.be.text(ui_name=hostname,section=self.gsw.be.icon(attr=self.gsw.be.el['common_element']['icon dialog_content'])).is_displayed())
        self.gsw.be.button(ui_name=self.gsw.be.el['gms_getting_started_wizard_step5']['button close'],section=self.gsw.be.icon(attr=self.gsw.be.el['gms_getting_started_wizard_step5']['icon summary_msg']).xpath).click(1)
    
    def test_gettingStartedWizardApplySetting(self):
        self.original_hostname = self.login.getbriefInfo()['Name']
        self.step.genInfo("The original hostname is '%s'." % self.original_hostname)
        new_hostname = genRandomChar("alphabet", 8).lower()
        self.__setHostnameViaGSW(new_hostname)

        time.sleep(100)
        Sel().refresh()
        self.gsw.be.wait(30).until(self.gsw.be.ec.element_to_be_clickable(self.gsw.be.button(ui_name=self.gsw.be.el['gms_login']['button login']).xpath))
        self.step.genStep("Login GMS and verify the hostname is changed.")
        assert_true(self.login.login())
        time.sleep(10)
        actual_hostname = self.login.getbriefInfo()['Name']
        self.step.genInfo("The hostname should be '%s', the actual hostname: '%s'." % (new_hostname,actual_hostname))
        assert_equal(new_hostname, actual_hostname)
        
    def tearDown(self):
        try:
            self.menu.open(self.menu.el['link gms_administration'],self.menu.el['link ga_getting_started_wizard'])
            self.__setHostnameViaGSW(self.original_hostname)
            time.sleep(100)
            Sel().refresh()
            self.gsw.be.wait(30).until(self.gsw.be.ec.element_to_be_clickable(self.gsw.be.button(ui_name=self.gsw.be.el['gms_login']['button login']).xpath))
        except Exception as e:
            self.step.genWarning("Exception: %s" % e)
        finally:
            Sel().quit()
