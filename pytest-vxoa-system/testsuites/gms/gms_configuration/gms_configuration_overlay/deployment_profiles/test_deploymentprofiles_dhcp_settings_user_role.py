import pytest
from api.common.gms_dependency import *

pytestmark = [
    pytest.mark.gms,
    pytest.mark.gms_configuration,
    pytest.mark.gms_configuration_overlay,
    pytest.mark.deployment_profiles,
    pytest.mark.test_deploymentprofiles_dhcp_settings_role_user,
    pytest.mark.userrole
]
class TestDeploymentProfilesDhcpSettingsUserRole(unittest.TestCase):
    """
    sel-993:Verify that monitor user cannot add/edit DHCP settings for deployment profiles
    author: llei
    """
    def setUp(self):
        self.step = StepGenerator(self.__class__.__doc__)
        assert_true(Login().login())
        self.dp = DeploymentProfiles()
        self.init_el = self.dp.be.el['initialization']
        self.common_el = self.dp.be.el['common_element']
        self.menu = Menu()
        
    def __verify(self, user):
        assert_true(Login().login(user,user))
        self.menu.open(self.dp.menu_nav[0], self.dp.menu_nav[1])
        
        self.step.genStep("Go to DHCP Settings")
        self.dp.be.icon(attr=self.dp.el["icon dhcp_server_icon"],ignore_hidden=True).click(1)
        dlg_container = self.dp.el['text ds_dhcp_settings']
        
        if user == self.init_el['text mgmt_user']:
            self.step.genStep("Verify that the '%s' user can add deployment profiles." % self.init_el['text mgmt_user'])
            self.step.genStep("Select Dhcp Relay")
            self.dp.be.radiobutton(ui_name=self.dp.el['radiobutton ds_dhcp_server'],ignore_hidden=True, section=dlg_container).click(1)
            self.dp.be.radiobutton(ui_name=self.dp.el['radiobutton ds_dhcp_relay'],ignore_hidden=True, section=dlg_container).click(1)
            
            self.step.genStep("Click the 'ok' button")
            self.dp.be.button(ui_name=self.dp.el["button ds_ok"], section=dlg_container).click(1)
            self.dp.be.button(ui_name=self.dp.el["button save"], section=self.dp.be.icon(attr=self.dp.el['icon save_dialog']).xpath).click(1)
            assert_true(self.dp.be.text(ui_name=self.dp.el['text save_suc_message']).is_displayed())
        else:
            self.step.genStep("Verify that the '%s' user can not add deployment profiles." % self.init_el['text mon_user'])
            self.step.genStep("Select Dhcp Relay")
            self.dp.be.radiobutton(ui_name=self.dp.el['radiobutton ds_dhcp_server'],ignore_hidden=True, section=dlg_container).click(1)
            self.dp.be.radiobutton(ui_name=self.dp.el['radiobutton ds_dhcp_relay'],ignore_hidden=True, section=dlg_container).click(1)
        
            self.step.genStep("Click the 'ok' button")
            self.dp.be.button(ui_name=self.dp.el["button ds_ok"], section=dlg_container).click(1)
            self.dp.be.button(ui_name=self.dp.el["button save"], section=self.dp.be.icon(attr=self.dp.el['icon save_dialog']).xpath).click(1)
            assert_true(self.dp.be.text(ui_name=self.common_el['text no_permission']).is_displayed())
            Logout().logout()
            
    def test_DeploymentProfilesDHCPSettingsUserRole(self):
        self.menu.open(self.dp.menu_nav[0], self.dp.menu_nav[1])
        
        name1 = genRandomChar('alphabet', 8)
        self.step.genStep("Add a deployment profile %s" % name1)
        self.dp.addProfile(name1)
        time.sleep(3)
        Logout().logout()
        
        self.step.genStep("Login GMS via '%s' user." % self.init_el['text mon_user'])
        self.__verify(self.init_el['text mon_user'])
        
        self.step.genStep("Login GMS via '%s' user." % self.init_el['text mgmt_user'])
        self.__verify(self.init_el['text mgmt_user'])
        
    def tearDown(self):
        try:
            self.dp.delProfile()
            Logout().logout()
        except Exception as e:
            self.step.genWarning("Exception: %s" % e)
        finally:
            Sel().quit()
