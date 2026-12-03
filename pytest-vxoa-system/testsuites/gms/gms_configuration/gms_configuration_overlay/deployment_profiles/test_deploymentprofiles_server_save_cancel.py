import pytest
from api.common.gms_dependency import *

pytestmark = [
    pytest.mark.gms,
    pytest.mark.gms_configuration,
    pytest.mark.gms_configuration_overlay,
    pytest.mark.deployment_profiles,
    pytest.mark.test_deploymentprofiles_server_save_cancel
]
class TestDeploymentProfilesServerSaveCancel(unittest.TestCase):
    """
    sel-919:Verify Save/Cancel functionality for a server deployment profile (NAT)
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
        
    def test_DeploymentProfilesServerSaveCancel(self):
        rest = GmsRest()
        wan_labels = list(rest.getWANLabels().keys())
        name1 = genRandomChar('alphabet', 8)
        self.step.genStep("Add a server profile %s" % name1)
        tab_container = self.dp.be.icon(attr=self.dp.el['icon tab_content_container']).xpath
        self.button_section = self.dp.be.icon(attr=self.dp.el['icon save_dialog']).xpath
        self.dp.addProfile(name1)
        self.dp.be.button(ui_name=self.dp.el['button server'], section=tab_container).click(1)
        server1_config = [random.choice(wan_labels),True]
        if_shaper1 = [[random.randint(1,1000),random.randint(1,1000)]]
        self.dp.configServerProfile(server1_config)
        self.dp.configIfShaper(if_shaper1)
        self.step.genStep("Verify buttons status before clicking Save button")
        self.__verifyButtons([True, True, True])
        self.step.genStep("Click Save button")
        self.dp.be.button(ui_name=self.dp.el['button save'], section=self.button_section).click(1)
        self.dp.waitWaitingDialogInvisiable()
        self.step.genStep("Verify buttons status after clicking Save button")
        self.__verifyButtons([False, True, False])
        self.step.genStep("Verify Rest data")
        assert_equal(server1_config, rest.getDeploymentProfiles(name1))
        assert_equal(server1_config, self.dp.getServerProfile())
        assert_equal(if_shaper1, self.dp.getIfShaper())
        self.step.genStep("Change server profile")
        server2_config = [random.choice(wan_labels),False]
        if_shaper2 = [[random.randint(1,1000),random.randint(1,1000)]]
        self.dp.configServerProfile(server2_config)
        self.dp.configIfShaper(if_shaper2)
        self.step.genStep("Verify buttons status before clicking Cancel button")
        self.__verifyButtons([True, True, True])
        self.step.genStep("Click Cancel button")
        self.dp.be.button(ui_name=self.dp.el['button cancel'], section=self.button_section).click(1)
        self.dp.waitWaitingDialogInvisiable()
        self.step.genStep("Verify buttons status after clicking Cancel button")
        self.__verifyButtons([False, True, False])
        self.step.genStep("Verify deployment profile recovered")
        server_cancel = self.dp.getServerProfile()
        assert_equal(server1_config, server_cancel)
        assert_equal(if_shaper1, self.dp.getIfShaper())
        
    def tearDown(self):
        try:
            self.dp.delProfile()
            Logout().logout()
        except Exception as e:
            self.step.genWarning("Exception: %s" % e)
        finally:
            Sel().quit()
