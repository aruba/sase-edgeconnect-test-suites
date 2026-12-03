import pytest
from api.common.gms_dependency import *

pytestmark = [
    pytest.mark.gms,
    pytest.mark.gms_configuration,
    pytest.mark.gms_configuration_overlay,
    pytest.mark.deployment_profiles,
    pytest.mark.test_deploymentprofiles_dhcp_settings_save_no_dhcp,
    pytest.mark.sanity_test
]
class TestDeploymentProfilesDhcpSettingsSaveNoDhcp(unittest.TestCase):
    """
    sel-989:Verify that user can create a deployment profile with 'No DHCP' option selected
    author: llei
    """
    def setUp(self):
        self.step = StepGenerator(self.__class__.__doc__)
        assert_true(Login().login())
        self.dp = DeploymentProfiles()
        menu = Menu()
        menu.open(self.dp.menu_nav[0], self.dp.menu_nav[1])
        
    def test_deploymentProfilesDhcpSettingsSaveNoDhcp(self):
        name1 = genRandomChar('alphabet', 8)
        self.step.genStep("Add a deployment profile %s" % name1)
        self.dp.addProfile(name1)
        
        self.step.genStep("Go to DHCP Settings")
        self.dp.be.icon(attr=self.dp.el["icon dhcp_server_icon"],ignore_hidden=True).click(1)
        
        self.step.genStep("Select No Dhcp")
        self.dp.be.radiobutton(ui_name=self.dp.el['radiobutton ds_dhcp_server'],ignore_hidden=True, section=self.dp.el['text ds_dhcp_settings']).click(1)
        self.dp.be.radiobutton(ui_name=self.dp.el['radiobutton ds_no_dhcp'],ignore_hidden=True, section=self.dp.el['text ds_dhcp_settings']).click(1)
        
        self.step.genStep("Click the 'ok' button")
        self.dp.be.button(ui_name=self.dp.el["button ds_ok"], section=self.dp.el['text ds_dhcp_settings']).click(2)
        self.dp.be.button(ui_name=self.dp.el["button save"], section=self.dp.be.icon(attr=self.dp.el['icon save_dialog']).xpath).click()
        assert_true(self.dp.be.text(ui_name=self.dp.el['text save_suc_message']).is_displayed())
        
        self.step.genStep("Verify the Rest data has been updated")
        rest_data = getGmsRestSession(GmsRestURL.PORTPROFILES_CONFIG)
        self.step.genInfo("rest_data === %s" %rest_data)
        
        result = self.dp.getDHCPSettingsRestNoDhcp(rest_data,name1)
        self.step.genInfo("result === %s" %result[0])
        
        assert_equal(result[0], 'none')
        
    def tearDown(self):
        try:
            self.dp.delProfile()
            Logout().logout()
        except Exception as e:
            self.step.genWarning("Exception: %s" % e)
        finally:
            Sel().quit()
