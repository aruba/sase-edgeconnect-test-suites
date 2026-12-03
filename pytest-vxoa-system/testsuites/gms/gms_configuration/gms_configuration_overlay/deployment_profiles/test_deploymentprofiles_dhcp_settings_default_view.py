import pytest
from api.common.gms_dependency import *

pytestmark = [
    pytest.mark.gms,
    pytest.mark.gms_configuration,
    pytest.mark.gms_configuration_overlay,
    pytest.mark.deployment_profiles,
    pytest.mark.test_deploymentprofiles_dhcp_settings_default_view,
    pytest.mark.sanity_test
]
class TestDeploymentProfilesDhcpSettingsDefaultView(unittest.TestCase):
    """
    sel-988:Verify the default view for DHCP settings for a deployment profile
    author: llei
    """
    def setUp(self):
        self.step = StepGenerator(self.__class__.__doc__)
        assert_true(Login().login())
        self.dp = DeploymentProfiles()
        menu = Menu()
        menu.open(self.dp.menu_nav[0], self.dp.menu_nav[1])
        
    def test_deploymentProfilesDhcpSettingsDefaultView(self):
        name1 = genRandomChar('alphabet', 8)
        self.step.genStep("Add a deployment profile %s" % name1)
        self.dp.addProfile(name1)
        
        self.step.genStep("Go to DHCP Settings")
        self.dp.be.icon(attr=self.dp.el["icon dhcp_server_icon"],ignore_hidden=True).click(1)
        
        dlg_container = self.dp.el['text ds_dhcp_settings']
        for key,val in list(self.dp.be.dict_filter(self.dp.el,['text ds_','radiobutton ds_','inputbox ds_','checkbox ds_','textarea ds_','select ds_','button ds_']).items()):
            self.step.genStep("Verify '%s' is displayed." % val)
            if key =='inputbox ds_default_lease' or key=='inputbox ds_maximum_lease':
                assert_true(self.dp.be.auto_detect(element_type=key, ui_name=val, section=dlg_container,axes="following-sibling",ignore_hidden=True).is_displayed())
            elif key == 'button ds_ok':
               assert_false(self.dp.be.button(element_type=key, ui_name=val, section=dlg_container).is_enabled())
            elif key == 'button ds_cancel':
               assert_true(self.dp.be.button(element_type=key, ui_name=val, section=dlg_container).is_enabled())
            else:
               assert_true(self.dp.be.auto_detect(element_type=key, ui_name=val, section=dlg_container,ignore_hidden=True).is_displayed())
    
        self.dp.be.button(ui_name=self.dp.el["button close"], section=dlg_container).click()
        
    def tearDown(self):
        try:
            self.dp.delProfile()
            Logout().logout()
        except Exception as e:
            self.step.genWarning("Exception: %s" % e)
        finally:
            Sel().quit()
