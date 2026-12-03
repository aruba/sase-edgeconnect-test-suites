import pytest
from api.common.gms_dependency import *

pytestmark = [
    pytest.mark.gms,
    pytest.mark.gms_orch_admin,
    pytest.mark.gms_admin_auth,
    pytest.mark.test_authentication_user_role,
    pytest.mark.userrole
]
class TestAuthenticationUserRole(unittest.TestCase):
    """
    Verify user role works properly -- Authentication
    author: wchen
    """
    def setUp(self):
        self.step = StepGenerator(self.__class__.__doc__)
        self.drive_data = LoadDriveData.getDriveData(os.path.dirname(__file__)+"/drivedata.csv")
        self.menu = Menu()
        self.auth = Authentication()
        self.init_el = self.auth.be.el['initialization']
        self.common_el = self.auth.be.el['common_element']
        self.login = Login()
    
    def __verify(self, user):
        assert_true(self.login.login(user,user))
        time.sleep(3)
        self.menu.open(self.menu.el['link gms_administration'],self.menu.el['link ga_authentication'])
        if user == self.init_el['text mgmt_user']:
            self.auth.be.radiobutton(ui_name=self.auth.el['radiobutton radius']).set()
            self.auth.be.radiobutton(ui_name=self.auth.el['radiobutton local_only']).set()
            self.auth.be.button(ui_name=self.auth.el['button save']).click(1)
            self.auth.be.wait(20).until(self.auth.be.ec.invisibility_of_element_located(self.auth.be.icon(attr=self.common_el['icon wait_dialog'],comment='Waiting Dialog').xpath))
            time.sleep(1)
            self.step.genStep("Verify that the '%s' user can configure authentication." % self.auth.be.el['gms_user_management']['text role_net_mgmt'])
            assert_true(self.auth.be.text(ui_name=self.auth.el['text successful_msg']).is_displayed())
        else:
            self.step.genStep("Verify that the '%s' user can not open the setting page." % self.auth.be.el['gms_user_management']['text role_net_mon'])
            assert_true(self.auth.be.text(ui_name=self.common_el['text no_permission_dialog']).is_displayed())
            self.auth.be.button(ui_name=self.common_el['button no_permission_dialog_close']).click(1)
            Logout().logout()
            
    def test_authenticationUserRole(self):
        self.step.genStep("Login GMS via '%s' user." % self.auth.be.el['gms_user_management']['text role_net_mon'])
        self.__verify(self.init_el['text mon_user'])
        
        self.step.genStep("Login GMS via '%s' user." % self.auth.be.el['gms_user_management']['text role_net_mgmt'])
        self.__verify(self.init_el['text mgmt_user'])
        
    def tearDown(self):
        try:
            Logout().logout()
        except Exception as e:
            self.step.genWarning("Exception: %s" % e)
        finally:
            Sel().quit()
