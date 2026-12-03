import pytest
from api.common.gms_dependency import *

pytestmark = [
    pytest.mark.gms,
    pytest.mark.gms_configuration,
    pytest.mark.gms_configuration_overlay,
    pytest.mark.deployment_profiles,
    pytest.mark.test_deploymentprofiles_dhcp_settings_save_dhcp_relay
]
class TestDeploymentProfilesDhcpSettingsSaveDhcpRelay(unittest.TestCase):
    """
    sel-991:Verify that user can create a deployment profile with 'DHCP Relay' option selected
    author: llei
    """
    def setUp(self):
        self.step = StepGenerator(self.__class__.__doc__)
        assert_true(Login().login())
        self.dp = DeploymentProfiles()
        menu = Menu()
        menu.open(self.dp.menu_nav[0], self.dp.menu_nav[1])
        
    def test_deploymentProfilesDhcpSettingsSaveDhcpRelay(self):
        name1 = genRandomChar('alphabet', 8)
        self.step.genStep("Add a deployment profile %s" % name1)
        self.dp.addProfile(name1)
        
        self.step.genStep("Go to DHCP Settings")
        self.dp.be.icon(attr=self.dp.el["icon dhcp_server_icon"],ignore_hidden=True).click(1)
        
        self.step.genStep("Select Dhcp Relay")
        self.dp.be.radiobutton(ui_name=self.dp.el['radiobutton ds_dhcp_relay'],ignore_hidden=True, section=self.dp.el['text ds_dhcp_settings']).click(1)
        mode_ui='relay'
        
        self.step.genStep("Change setting")
        ip_list = genIpAddr(1)
        destination_dhcp_server = ip_list[0]
        self.dp.be.textarea(ui_name=self.dp.el['textarea ds_destination_dhcp_server'],ignore_hidden=True, section=self.dp.el['text ds_dhcp_settings']).set(destination_dhcp_server)
        
        ran_list =[True,False]
        opt82_ui = random.choice(ran_list)
        self.dp.be.checkbox(ui_name=self.dp.el['checkbox ds_enable_option_82'], section=self.dp.el['text ds_dhcp_settings']).set(opt82_ui)
        
        ran_list = self.dp.be.select(ui_name=self.dp.el['select ds_option_82_policy'], ignore_hidden=True, section=self.dp.el['text ds_dhcp_settings']).options
        opt82Policy_ui = random.choice(ran_list)
        self.dp.be.select(ui_name=self.dp.el['select ds_option_82_policy'], ignore_hidden=True, section=self.dp.el['text ds_dhcp_settings']).set(opt82Policy_ui)
        
        self.step.genStep("Click the 'ok' button")
        self.dp.be.button(ui_name=self.dp.el["button ds_ok"], section=self.dp.el['text ds_dhcp_settings']).click(2)
        self.dp.be.button(ui_name=self.dp.el["button save"], section=self.dp.be.icon(attr=self.dp.el['icon save_dialog']).xpath).click()
        assert_true(self.dp.be.text(ui_name=self.dp.el['text save_suc_message']).is_displayed())
        
        self.step.genStep("Verify the Rest data has been updated")
        rest_data = getGmsRestSession(GmsRestURL.PORTPROFILES_CONFIG)
        self.step.genInfo("rest_data === %s" %rest_data)
        
        result = self.dp.getDHCPSettingsRestDhcpRelay(rest_data,name1)
        self.step.genInfo("result === %s" %result[0])
        
        assert_equal(result[0][0], mode_ui)
        assert_equal(result[0][1], [destination_dhcp_server])
        assert_equal(result[0][2], opt82_ui)
        assert_equal(result[0][3], opt82Policy_ui)
        
    def tearDown(self):
        try:
            self.dp.delProfile()
            Logout().logout()
        except Exception as e:
            self.step.genWarning("Exception: %s" % e)
        finally:
            Sel().quit()
