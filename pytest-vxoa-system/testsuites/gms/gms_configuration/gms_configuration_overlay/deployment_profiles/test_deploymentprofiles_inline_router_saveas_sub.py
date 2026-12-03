import pytest
from api.common.gms_dependency import *

pytestmark = [
    pytest.mark.gms,
    pytest.mark.gms_configuration,
    pytest.mark.gms_configuration_overlay,
    pytest.mark.deployment_profiles,
    pytest.mark.test_deploymentprofiles_inline_router_saveas_sub
]
class TestDeploymentProfilesInlineRouterSaveAsSub(unittest.TestCase):
    """
    sel-1051:Verify Save As functionality for a inline router deployment profile (Inbound shaping, subinterfaces)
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
        
    def test_DeploymentProfilesInlineRouterSaveAsSub(self):
        rest = GmsRest()
        lan_labels = list(rest.getLANLabels().keys())
        wan_labels = list(rest.getWANLabels().keys())
        name1 = genRandomChar('alphabet', 8)
        self.step.genStep("Add a profile %s" % name1)
        tab_container = self.dp.be.icon(attr=self.dp.el['icon tab_content_container']).xpath
        self.button_section = self.dp.be.icon(attr=self.dp.el['icon save_dialog']).xpath
        self.dp.addProfile(name1)
        self.step.genStep("Configure an inline router profile with shaping and subinterfaces")
        router1_config = [[['lan0','',random.choice(lan_labels)],
                           ['lan0','',random.choice(lan_labels)],
                           ['lan1','',random.choice(lan_labels)],
                           ['lan1',str(random.randint(1001,2000)),random.choice(lan_labels)]],
                          [['wan0','',random.choice(wan_labels),'Allow All',False],
                           ['wan0','',random.choice(wan_labels),'Allow All',False],
                           ['wan1','',random.choice(wan_labels),'Allow All',False],
                           ['wan1',str(random.randint(2001,3000)),random.choice(wan_labels),'Allow All',False]]]
        if_shaper1 = [[random.randint(1,1000),random.randint(1,1000)],[random.randint(1,1000),random.randint(1,1000)],[random.randint(1,1000),random.randint(1,1000)],[random.randint(1,1000),random.randint(1,1000)]]
        self.dp.configRouterProfile(router1_config)
        self.dp.configIfShaper(if_shaper1)
        self.step.genStep("Verify buttons status before clicking SaveAs button")
        self.__verifyButtons([True, True, True])
        name2 = genRandomChar('alphabet', 8)
        self.step.genStep("Click SaveAs button to save new name %s" % name2)
        self.dp.be.button(ui_name=self.dp.el['button save_as'], section=self.button_section).click(1)
        self.dp.be.inputbox(ui_name=self.dp.el['inputbox pro_name'], section=self.dp.el['section svs_profile']).set(name2)
        self.dp.be.button(ui_name=self.dp.el['button save'], section=self.dp.el['section svs_profile']).click(1)
        self.dp.waitWaitingDialogInvisiable()
        self.step.genStep("Verify buttons status after clicking SaveAs button")
        self.__verifyButtons([False, True, False])
        self.step.genStep("Verify Rest data")
        assert_equal(router1_config, rest.getDeploymentProfiles(name2))
        assert_equal(router1_config, self.dp.getRouterProfile())
        assert_equal(if_shaper1, self.dp.getIfShaper())
        
    def tearDown(self):
        try:
            self.dp.delProfile()
            Logout().logout()
        except Exception as e:
            self.step.genWarning("Exception: %s" % e)
        finally:
            Sel().quit()
