import pytest
from api.common.gms_dependency import *

pytestmark = [
    pytest.mark.gms,
    pytest.mark.gms_configuration,
    pytest.mark.gms_configuration_overlay,
    pytest.mark.dhcp_server,
    pytest.mark.test_dhcp_server_con_user_role,
    pytest.mark.userrole
]
class TestDhcpServerConUserRole(unittest.TestCase):
    """
    Verify user role works properly --  Dhcp Server Configuration Report
    author: llei
    """
    def setUp(self):
        self.step = StepGenerator(self.__class__.__doc__)
        self.drive_data = LoadDriveData.getDriveData(os.path.dirname(sys.modules[self.__class__.__module__].__file__)+"/drivedata.csv")
        self.gms_menu = Menu()
        self.report = ConfDhcpServer(True)
        self.init_el = self.report.be.el['initialization']
        
    def __verify(self, user):
        assert_true(Login().login(user,user))
        time.sleep(3)
        self.gms_menu.open(self.report.menu_nav[0], self.report.menu_nav[1])
        
        if user == self.init_el['text mgmt_user']:
            self.step.genStep("Verify that the '%s' user can open the '%s' setting page." % (self.report.be.el['gms_user_management']['text role_net_mgmt'],self.gms_menu.el['link tabs_dhcp_server']))
            assert_equal(self.report.be.icon(attr=self.report.el['icon title'],comment='Title', ignore_hidden=True).text,self.report.el['text title'])
            self.report.be.radiobutton(ui_name=self.report.el['radiobutton dhcp_server'],ignore_hidden=True, section=self.report.el['text dhcp_desc']).click(1)
            self.report.be.radiobutton(ui_name=self.report.el['radiobutton no_dhcp'],ignore_hidden=True, section=self.report.el['text dhcp_desc']).click(1)
            self.report.be.button(ui_name=self.report.el['button def_save']).click()
            assert_true(self.report.be.text(ui_name=self.report.el['text save_suc_message']).is_displayed())
        else:
            self.step.genStep("Verify that the '%s' user can not open the setting page." % self.report.be.el['gms_user_management']['text role_net_mon'])
            assert_equal(self.report.be.icon(attr=self.report.el['icon title'],comment='Title', ignore_hidden=True).text,self.report.el['text title'])
            self.report.be.radiobutton(ui_name=self.report.el['radiobutton dhcp_server'],ignore_hidden=True, section=self.report.el['text dhcp_desc']).click(1)
            self.report.be.radiobutton(ui_name=self.report.el['radiobutton no_dhcp'],ignore_hidden=True, section=self.report.el['text dhcp_desc']).click(1)
            self.report.be.button(ui_name=self.report.el['button def_save']).click()
            assert_true(self.report.be.text(ui_name=self.report.el['text monuser_message']).is_displayed())
            Logout().logout()
            
    def test_dhcpServerConUserRole(self):
        self.step.genStep("Login GMS via '%s' user." % self.report.be.el['gms_user_management']['text role_net_mon'])
        self.__verify(self.init_el['text mon_user'])
        
        self.step.genStep("Login GMS via '%s' user." % self.report.be.el['gms_user_management']['text role_net_mgmt'])
        self.__verify(self.init_el['text mgmt_user'])
        
    def tearDown(self):
        try:
            Logout().logout()
        except Exception as e:
            self.step.genWarning("Exception: %s" % e)
        finally:
            Sel().quit()
