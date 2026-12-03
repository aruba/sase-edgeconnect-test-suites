import pytest
from api.common.gms_dependency import *

pytestmark = [
    pytest.mark.gms,
    pytest.mark.gms_configuration,
    pytest.mark.gms_configuration_overlay,
    pytest.mark.deployment_profiles,
    pytest.mark.test_deploymentprofiles_dual_bridge_saveas_ec
]
class TestDeploymentProfilesDualBridgeSaveAsEC(unittest.TestCase):
    """
    sel-1050:Verify Save As functionality for a dual bridge deployment profile (NAT, Hardening, EC)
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
        
    def test_DeploymentProfilesDualBridgeSaveAsEC(self):
        rest = GmsRest()
        lan_labels = list(rest.getLANLabels().keys())
        wan_labels = list(rest.getWANLabels().keys())
        name1 = genRandomChar('alphabet', 8)
        self.step.genStep("Add a profile %s" % name1)
        tab_container = self.dp.be.icon(attr=self.dp.el['icon tab_content_container']).xpath
        self.button_section = self.dp.be.icon(attr=self.dp.el['icon save_dialog']).xpath
        self.dp.addProfile(name1)
        self.step.genStep("Configure a dual bridge profile with shaping and vlans")
        self.dp.be.button(ui_name=self.dp.el['button bridge'], section=tab_container).click(1)
        bridge1_config = [[['lan0',random.choice(lan_labels),'',random.choice(wan_labels),'Harden',True,'wan0']],
                          [['lan1',random.choice(lan_labels),'',random.choice(wan_labels),'Harden',True,'wan1']]]
        if_shaper = [[random.randint(1,1000),random.randint(1,1000)],[random.randint(1,1000),random.randint(1,1000)]]
        self.dp.configBridgeProfile(bridge1_config)
        self.dp.configIfShaper(if_shaper)
        boost = random.randint(1,1000)
        total_ob = str(random.randint(3000,4000))
        total_ib = str(random.randint(3000,4000))
        mode_container = self.dp.be.icon(attr=self.dp.el['icon bridge_layout']).xpath
        self.dp.be.checkbox(ui_name=self.dp.el['checkbox bwlic_en_ib'], section=mode_container).set(True)
        self.dp.be.inputbox(ui_name=self.dp.el['inputbox bwlic_ob'], section=mode_container).set(total_ob)
        self.dp.be.inputbox(ui_name=self.dp.el['inputbox bwlic_ib'], section=mode_container, num=2).set(total_ib)
        self.dp.be.checkbox(ui_name=self.dp.el['checkbox bwlic_plus'], section=mode_container).set(True)
        self.dp.be.inputbox(ui_name=self.dp.el['inputbox bwlic_boost'], section=mode_container).set(boost)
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
        assert_equal(bridge1_config, rest.getDeploymentProfiles(name2))
        assert_equal(bridge1_config, self.dp.getBridgeProfile())
        assert_equal(if_shaper, self.dp.getIfShaper())
        profile_rest = [x for x in getGmsRestSession(GmsRestURL.PORTPROFILES_CONFIG) if x['name'] == name2][0]
        assert_equal(True, profile_rest['config']['sysConfig']['maxInBWEnabled'])
        assert_equal(total_ob, profile_rest['config']['sysConfig']['maxBW'])
        assert_equal(total_ib, profile_rest['config']['sysConfig']['maxInBW'])
        assert_equal(True, profile_rest['config']['sysConfig']['license']['ecPlus'])
        assert_equal(boost, profile_rest['config']['sysConfig']['license']['ecBoostBW'])
        
    def tearDown(self):
        try:
            self.dp.delProfile()
            Logout().logout()
        except Exception as e:
            self.step.genWarning("Exception: %s" % e)
        finally:
            Sel().quit()
