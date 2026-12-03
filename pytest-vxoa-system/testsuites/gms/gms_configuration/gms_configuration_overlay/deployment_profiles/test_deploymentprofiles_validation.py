import pytest
from api.common.gms_dependency import *

pytestmark = [
    pytest.mark.gms,
    pytest.mark.gms_configuration,
    pytest.mark.gms_configuration_overlay,
    pytest.mark.deployment_profiles,
    pytest.mark.test_deploymentprofiles_validation
]
class TestDeploymentProfilesValidation(unittest.TestCase):
    """
    sel-932:Validation for invalid inputs
    author: rwei
    """
    def setUp(self):
        self.step = StepGenerator(self.__class__.__doc__)
        assert_true(Login().login())
        self.dp = DeploymentProfiles()
        menu = Menu()
        menu.open(self.dp.menu_nav[0], self.dp.menu_nav[1])
        
    def test_DeploymentProfilesValidation(self):
        
        self.step.genStep("Add 2 profiles with the same name.")
        name1 = genRandomChar('alphabet', 8)
        self.dp.addProfile(name1)
        tab_container = self.dp.be.icon(attr=self.dp.el['icon tab_content_container']).xpath
        self.dp.be.text(ui_name=self.dp.el['text add'], section=tab_container).click(1)
        self.dp.be.inputbox(ui_name=self.dp.el['inputbox pro_name'], section=self.dp.el['section add_profile']).set(name1)
        self.dp.be.button(ui_name=self.dp.el['button save'], section=self.dp.el['section add_profile']).click()
        
        msg_bar = self.dp.be.icon(attr=self.dp.be.el['common_element']['icon global_msg'])
        
        self.dp.be.wait(30).until(self.dp.be.ec.text_to_be_present_in_element(msg_bar.xpath, self.dp.el['text err_msg_2_same_profile'] % name1))
        self.dp.be.button(ui_name=self.dp.el['button cancel'], section=self.dp.el['section add_profile']).click(1)
        
        name2 = genRandomChar('alphabet', 8)
        self.step.genStep("Rename a profile to an existing profile name.")
        self.dp.addProfile(name2)
        self.dp.be.text(ui_name=self.dp.el['text rename'], section=tab_container).click(1)
        self.dp.be.inputbox(ui_name=self.dp.el['inputbox pro_name'], section=self.dp.el['section ren_profile']).set(name1)
        time.sleep(3)
        self.dp.be.button(ui_name=self.dp.el['button save'], section=self.dp.el['section ren_profile']).click(1)
        self.dp.be.wait(30).until(self.dp.be.ec.text_to_be_present_in_element(msg_bar.xpath, self.dp.el['text err_msg_2_same_profile'] % name1))
        self.dp.be.button(ui_name=self.dp.el['button cancel'], section=self.dp.el['section ren_profile']).click(3)
        
        self.step.genStep("Input invalid values into VLAN")
        router1_config = [[],[['wan0',genRandomChar('alphabet', 2),None,None,None]]]
        self.dp.configRouterProfile(router1_config)
        assert_equal(msg_bar.text, self.dp.el['text err_msg_invalid_vlan'])
        router2_config = [[],[['wan0',str(random.randint(1,1000)),None,None,None]]]
        self.dp.configRouterProfile(router2_config)
        
        self.step.genStep("Input invalid values into Interface shaping")
        if_shaper1 = [[genRandomChar('alphabet', 2),genRandomChar('alphabet', 2)]]
        self.dp.configIfShaper(if_shaper1)
        assert_equal(msg_bar.text, self.dp.el['text err_msg_invalid_bw'])
        if_shaper2 = [[random.randint(1,1000),random.randint(1,1000)]]
        self.dp.configIfShaper(if_shaper2)
        
        self.step.genStep("Input invalid values into Total Outbound")
        mode_container = self.dp.be.icon(attr=self.dp.el['icon router_layout']).xpath
        self.dp.be.inputbox(ui_name=self.dp.el['inputbox bwlic_ob'], section=mode_container).set(genRandomChar('alphabet', 2))
        assert_equal(msg_bar.text, self.dp.el['text err_msg_invalid_bw'])
        self.dp.be.inputbox(ui_name=self.dp.el['inputbox bwlic_ob'], section=mode_container).set(str(random.randint(1000,2000)))
        
        self.step.genStep("Input invalid values into Boost")
        self.dp.be.inputbox(ui_name=self.dp.el['inputbox bwlic_boost'], section=mode_container).set(genRandomChar('alphabet', 2))
        assert_equal(msg_bar.text, self.dp.el['text err_msg_invalid_bw'])
        
    def tearDown(self):
        try:
            self.dp.delProfile()
            Logout().logout()
        except Exception as e:
            self.step.genWarning("Exception: %s" % e)
        finally:
            Sel().quit()
