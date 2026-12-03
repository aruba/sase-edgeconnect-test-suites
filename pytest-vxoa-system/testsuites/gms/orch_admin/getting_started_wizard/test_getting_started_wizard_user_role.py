import pytest
from api.common.gms_dependency import *

pytestmark = [
    pytest.mark.gms,
    pytest.mark.gms_orch_admin,
    pytest.mark.gettingstartedwizard,
    pytest.mark.test_getting_started_wizard_user_role,
    pytest.mark.userrole
]
class TestGettingStartedWizardUserRole(unittest.TestCase):
    """
    Verify user role works properly -- Getting Started Wizard
    author: wchen
    """
    def setUp(self):
        self.step = StepGenerator(self.__class__.__doc__)
        self.menu = Menu()
        self.gsw = GettingStartedWizard()
        self.el = self.gsw.be.el['gms_getting_started_wizard_step1']
        self.wiel = self.gsw.be.el['gms_getting_started_wizard']
        self.init_el = self.gsw.be.el['initialization']
        self.common_el = self.gsw.be.el['common_element']

    def __verify(self, user):
        assert_true(Login().login(user,user))
        time.sleep(3)
        self.menu.open(self.menu.el['link gms_administration'],self.menu.el['link ga_getting_started_wizard'])

        if user == self.init_el['text mgmt_user']:
            self.step.genStep("Verify that the '%s' user can open the '%s' setting page." % (self.gsw.be.el['gms_user_management']['text role_net_mgmt'],self.menu.el['link ga_getting_started_wizard']))
            for key, val in list(self.el.items()):
                if key == 'link next' or key == 'link apply' or key == 'link previous':
                    self.step.genInfo("verify the element '%s' is displayed." % val)
                    assert_true(self.gsw.be.icon(attr=self.gsw.be.el['common_element']['icon main_dlg'],element_type=key, ui_name=val).is_displayed())
                else:
                    self.step.genInfo("Verify the other element '%s' is displayed." % val)
                    self.contant = self.gsw.be.icon(attr=self.wiel['icon wizcontentcontainer'], ignore_hidden=True).xpath
                    assert_true(self.gsw.be.auto_detect(element_type=key, ui_name=val,section=self.contant, ignore_hidden=True).is_displayed())  
            self.gsw.be.icon(attr=self.gsw.be.el['common_element']['icon delete_icon'],section=self.gsw.be.el['gms_getting_started_wizard']['title getting_started_wizard'],ignore_hidden=True).click()
        else:
            self.step.genStep("Verify that the '%s' user can not open the setting page." % self.gsw.be.el['gms_user_management']['text role_net_mon'])
            assert_true(self.gsw.be.text(ui_name=self.common_el['text no_permission_dialog']).is_displayed())
            self.gsw.be.button(ui_name=self.common_el['button no_permission_dialog_close']).click(1)
            Logout().logout()
            
    def test_gettingStartedWizardUserRole(self):
        self.step.genStep("Login GMS via '%s' user." % self.gsw.be.el['gms_user_management']['text role_net_mon'])
        self.__verify(self.init_el['text mon_user'])
        
        self.step.genStep("Login GMS via '%s' user." % self.gsw.be.el['gms_user_management']['text role_net_mgmt'])
        self.__verify(self.init_el['text mgmt_user'])
        
    def tearDown(self):
        try:
            Logout().logout()
        except Exception as e:
            self.step.genWarning("Exception: %s" % e)
        finally:
            Sel().quit()
