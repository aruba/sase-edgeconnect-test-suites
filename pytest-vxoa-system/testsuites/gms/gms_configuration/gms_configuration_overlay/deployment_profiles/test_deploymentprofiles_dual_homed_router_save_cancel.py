import pytest
from api.common.gms_dependency import *

pytestmark = [
    pytest.mark.gms,
    pytest.mark.gms_configuration,
    pytest.mark.gms_configuration_overlay,
    pytest.mark.deployment_profiles,
    pytest.mark.test_deploymentprofiles_dual_homed_router_save_cancel
]
class TestDeploymentProfilesDualHomedRouterSaveCancel(unittest.TestCase):
    """
    sel-1054:Verify Save/Cancel functionality for a dual homed router deployment profile (NAT, Hardening)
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
        
    def test_DeploymentProfilesDualHomedRouterSaveCancel(self):
        rest = GmsRest()
        wan_labels = list(rest.getWANLabels().keys())
        name1 = genRandomChar('alphabet', 8)
        self.step.genStep("Add a dual homed router profile %s" % name1)
        tab_container = self.dp.be.icon(attr=self.dp.el['icon tab_content_container']).xpath
        self.button_section = self.dp.be.icon(attr=self.dp.el['icon save_dialog']).xpath
        self.dp.addProfile(name1)
        router1_config = [[],[['wan0','',random.choice(wan_labels),'Harden',True],['lan0','',random.choice(wan_labels),'Harden',True]]]
        if_shaper1 = [[random.randint(1,1000),random.randint(1,1000)],[random.randint(1,1000),random.randint(1,1000)]]
        self.dp.configRouterProfile(router1_config)
        self.dp.configIfShaper(if_shaper1)
        self.step.genStep("Verify buttons status before clicking Save button")
        self.__verifyButtons([True, True, True])
        self.step.genStep("Click Save button")
        self.dp.be.button(ui_name=self.dp.el['button save'], section=self.button_section).click(1)
        self.dp.waitWaitingDialogInvisiable()
        self.step.genStep("Verify buttons status after clicking Save button")
        self.__verifyButtons([False, True, False])
        self.step.genStep("Verify Rest data")
        assert_equal(router1_config, rest.getDeploymentProfiles(name1))
        assert_equal(router1_config, self.dp.getRouterProfile())
        assert_equal(if_shaper1, self.dp.getIfShaper())
        self.step.genStep("Change router profile")
        router2_config = [[],[['wan0','',random.choice(wan_labels),'Allow All',False],['lan0','',random.choice(wan_labels),'Allow All',False]]]
        if_shaper2 = [[random.randint(1,1000),random.randint(1,1000)],[random.randint(1,1000),random.randint(1,1000)]]
        self.dp.configRouterProfile(router2_config)
        self.dp.configIfShaper(if_shaper2)
        self.step.genStep("Verify buttons status before clicking Cancel button")
        self.__verifyButtons([True, True, True])
        self.step.genStep("Click Cancel button")
        self.dp.be.button(ui_name=self.dp.el['button cancel'], section=self.button_section).click(1)
        self.dp.waitWaitingDialogInvisiable()
        self.step.genStep("Verify buttons status after clicking Cancel button")
        self.__verifyButtons([False, True, False])
        self.step.genStep("Verify deployment profile recovered")
        router_cancel = self.dp.getRouterProfile()
        assert_equal(router1_config, router_cancel)
        assert_equal(if_shaper1, self.dp.getIfShaper())
        
    def tearDown(self):
        try:
            self.dp.delProfile()
            Logout().logout()
        except Exception as e:
            self.step.genWarning("Exception: %s" % e)
        finally:
            Sel().quit()
