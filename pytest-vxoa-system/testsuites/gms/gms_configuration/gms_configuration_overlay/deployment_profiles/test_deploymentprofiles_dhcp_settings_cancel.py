import pytest
from api.common.gms_dependency import *

pytestmark = [
    pytest.mark.gms,
    pytest.mark.gms_configuration,
    pytest.mark.gms_configuration_overlay,
    pytest.mark.deployment_profiles,
    pytest.mark.test_deploymentprofiles_dhcp_settings_cancel
]
class TestDeploymentProfilesDhcpSettingsCancel(unittest.TestCase):
    """
    Verify 'cancel' can work well in Deployment Profiles - Dhcp Settings
    author: llei
    """
    def setUp(self):
        self.step = StepGenerator(self.__class__.__doc__)
        assert_true(Login().login())
        self.dp = DeploymentProfiles()
        menu = Menu()
        menu.open(self.dp.menu_nav[0], self.dp.menu_nav[1])
        
    def test_deploymentProfilesDhcpSettingsCancel(self):
        name1 = genRandomChar('alphabet', 8)
        self.step.genStep("Add a deployment profile %s" % name1)
        self.dp.addProfile(name1)
        dlg_container = self.dp.el['text ds_dhcp_settings']
        
        self.step.genStep("Go to DHCP Settings")
        self.dp.be.icon(attr=self.dp.el["icon dhcp_server_icon"],ignore_hidden=True).click(1)
        
        self.step.genStep("Select Dhcp Relay")
        self.dp.be.radiobutton(ui_name=self.dp.el['radiobutton ds_dhcp_relay'],ignore_hidden=True, section=dlg_container).click(1)
        
        self.step.genStep("Change setting")
        ip_list = genIpAddr(1)
        destination_dhcp_server = ip_list[0]
        self.dp.be.textarea(ui_name=self.dp.el['textarea ds_destination_dhcp_server'],ignore_hidden=True, section=dlg_container).set(destination_dhcp_server)
        
        ran_list = self.dp.be.select(ui_name=self.dp.el['select ds_option_82_policy'], ignore_hidden=True, section=dlg_container).options
        opt82Policy = random.choice(ran_list)
        self.dp.be.select(ui_name=self.dp.el['select ds_option_82_policy'], ignore_hidden=True, section=dlg_container).set(opt82Policy)
        
        self.step.genStep("Click the 'ok' button")
        self.dp.be.button(ui_name=self.dp.el["button ds_ok"], section=dlg_container).click(2)
        self.dp.be.button(ui_name=self.dp.el["button save"], section=self.dp.be.icon(attr=self.dp.el['icon save_dialog']).xpath).click(1)
        self.dp.waitWaitingDialogInvisiable()
        assert_true(self.dp.be.text(ui_name=self.dp.el['text save_suc_message']).is_displayed())
        
        self.step.genStep("Change setting again")
        self.dp.be.icon(attr=self.dp.el["icon dhcp_server_icon"],ignore_hidden=True).click(1)
        ip_list = genIpAddr(1)
        destination_dhcp_server_2 = ip_list[0]
        self.dp.be.textarea(ui_name=self.dp.el['textarea ds_destination_dhcp_server'],ignore_hidden=True, section=dlg_container).set(destination_dhcp_server_2)
        
        ran_list = self.dp.be.select(ui_name=self.dp.el['select ds_option_82_policy'], ignore_hidden=True, section=dlg_container).options
        opt82Policy_2=random.choice(ran_list)
        self.dp.be.select(ui_name=self.dp.el['select ds_option_82_policy'], ignore_hidden=True, section=dlg_container).set(opt82Policy_2)
        
        self.step.genStep("Click the 'cancel' button")
        self.dp.be.button(ui_name=self.dp.el['button ds_cancel'], section=dlg_container).click()
        self.dp.be.button(ui_name=self.dp.el["button save"], section=self.dp.be.icon(attr=self.dp.el['icon save_dialog']).xpath).click(1)
        self.dp.waitWaitingDialogInvisiable()
        
        self.step.genStep("Verify the Rest data has been updated")
        rest_data = getGmsRestSession(GmsRestURL.PORTPROFILES_CONFIG)
        self.step.genInfo("rest_data === %s" %rest_data)
        result = self.dp.getDHCPSettingsRestDhcpRelay(rest_data,name1)
        self.step.genInfo("result === %s" %result[0])
        destination_dhcp_server_rest = result[0][1]
        opt82Policy_rest = result[0][3]
        assert_equal(destination_dhcp_server_rest, [destination_dhcp_server])
        assert_equal(opt82Policy_rest, opt82Policy)
        
        self.step.genStep("Verify the data doesn't change in UI")
        self.dp.be.icon(attr=self.dp.el["icon dhcp_server_icon"],ignore_hidden=True).click(1)
        destination_dhcp_server_ui = self.dp.be.textarea(ui_name=self.dp.el['textarea ds_destination_dhcp_server'],ignore_hidden=True, section=dlg_container).value
        opt82Policy_ui = self.dp.be.select(ui_name=self.dp.el['select ds_option_82_policy'], ignore_hidden=True, section=dlg_container).value
        
        assert_equal(destination_dhcp_server_rest, [destination_dhcp_server_ui])
        assert_equal(opt82Policy_rest, opt82Policy_ui)
        
        self.dp.be.button(ui_name=self.dp.el["button close"], section=dlg_container).click()
        
    def tearDown(self):
        try:
            self.dp.delProfile()
            Logout().logout()
        except Exception as e:
            self.step.genWarning("Exception: %s" % e)
        finally:
            Sel().quit()
