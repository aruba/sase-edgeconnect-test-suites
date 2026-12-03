import pytest
from api.common.gms_dependency import *

pytestmark = [
    pytest.mark.gms,
    pytest.mark.gms_configuration,
    pytest.mark.gms_configuration_overlay,
    pytest.mark.deployment_profiles,
    pytest.mark.test_deploymentprofiles_single_bridge_save_cancel
]
class TestDeploymentProfilesSingleBridgeSaveCancel(unittest.TestCase):
    """
    sel-918:Verify Save/Cancel functionality for a single bridge deployment profile (NAT and WAN Hardening)
    author: rwei
    """
    def setUp(self):
        self.step = StepGenerator(self.__class__.__doc__)
        assert_true(Login().login())
        self.dp = DeploymentProfiles()
        menu = Menu()
        menu.open(self.dp.menu_nav[0], self.dp.menu_nav[1])
        
    def __verifyButtons(self, buttons):
        assert_equal(self.dp.be.button(ui_name=self.dp.el['button save'], section=self.button_section).is_enabled(), buttons[0])
        assert_equal(self.dp.be.button(ui_name=self.dp.el['button save_as'], section=self.button_section).is_enabled(), buttons[1])
        assert_equal(self.dp.be.button(ui_name=self.dp.el['button cancel'], section=self.button_section).is_enabled(), buttons[2])
        
    def test_DeploymentProfilesSingleBridgeSaveCancel(self):
        rest = GmsRest()
        lan_labels = list(rest.getLANLabels().keys())
        wan_labels = list(rest.getWANLabels().keys())
        name1 = genRandomChar('alphabet', 8)
        self.step.genStep("Add a single bridge profile %s" % name1)
        tab_container = self.dp.be.icon(attr=self.dp.el['icon tab_content_container']).xpath
        self.button_section = self.dp.be.icon(attr=self.dp.el['icon save_dialog']).xpath
        self.dp.addProfile(name1)
        self.dp.be.button(ui_name=self.dp.el['button bridge'], section=tab_container).click(1)
        bridge1_config = [[['lan0',random.choice(lan_labels),'',random.choice(wan_labels),'Harden',True,'wan0']]]
        if_shaper1 = [[random.randint(1,1000),random.randint(1,1000)]]
        self.dp.configBridgeProfile(bridge1_config)
        self.dp.configIfShaper(if_shaper1)
        self.step.genStep("Verify buttons status before clicking Save button")
        self.__verifyButtons([True, True, True])
        self.step.genStep("Click Save button")
        self.dp.be.button(ui_name=self.dp.el['button save'], section=self.button_section).click(1)
        self.dp.waitWaitingDialogInvisiable()
        self.step.genStep("Verify buttons status after clicking Save button")
        self.__verifyButtons([False, True, False])
        self.step.genStep("Verify Rest data")
        assert_equal(bridge1_config, rest.getDeploymentProfiles(name1))
        assert_equal(bridge1_config, self.dp.getBridgeProfile())
        assert_equal(if_shaper1, self.dp.getIfShaper())
        self.step.genStep("Change bridge profile")
        bridge2_config = [[['lan0',random.choice(lan_labels),'',random.choice(wan_labels),'Allow All',False,'wan0']]]
        if_shaper2 = [[random.randint(1,1000),random.randint(1,1000)]]
        self.dp.configBridgeProfile(bridge2_config)
        self.dp.configIfShaper(if_shaper2)
        self.step.genStep("Verify buttons status before clicking Cancel button")
        self.__verifyButtons([True, True, True])
        self.step.genStep("Click Cancel button")
        self.dp.be.button(ui_name=self.dp.el['button cancel'], section=self.button_section).click(1)
        self.dp.waitWaitingDialogInvisiable()
        self.step.genStep("Verify buttons status after clicking Cancel button")
        self.__verifyButtons([False, True, False])
        self.step.genStep("Verify deployment profile recovered")
        bridge_cancel = self.dp.getBridgeProfile()
        assert_equal(bridge1_config, bridge_cancel)
        
    def tearDown(self):
        try:
            self.dp.delProfile()
            Logout().logout()
        except Exception as e:
            self.step.genWarning("Exception: %s" % e)
        finally:
            Sel().quit()
