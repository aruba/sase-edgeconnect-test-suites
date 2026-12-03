import pytest
from api.common.gms_dependency import *

pytestmark = [
    pytest.mark.gms,
    pytest.mark.gms_configuration,
    pytest.mark.gms_configuration_overlay,
    pytest.mark.deployment_profiles,
    pytest.mark.test_deploymentprofiles_interface_labels_values
]
class TestDeploymentProfilesInterfaceLabelsValues(unittest.TestCase):
    """
    sel-1055:Verify that Deployment Profiles page displays interface labels correctly
    author: rwei
    """
    def setUp(self):
        self.step = StepGenerator(self.__class__.__doc__)
        assert_true(Login().login())
        self.dp = DeploymentProfiles()
        menu = Menu()
        menu.open(self.dp.menu_nav[0], self.dp.menu_nav[1])
        
    def test_DeploymentProfilesInterfaceLabelsValues(self):
        rest = GmsRest()
        lan_labels = list(rest.getLANLabels().keys())
        lan_labels.append('None')
        wan_labels = list(rest.getWANLabels().keys())
        wan_labels.append('None')
        name1 = genRandomChar('alphabet', 8)
        self.step.genStep("Add a profile %s" % name1)
        tab_container = self.dp.be.icon(attr=self.dp.el['icon tab_content_container']).xpath
        self.button_section = self.dp.be.icon(attr=self.dp.el['icon save_dialog']).xpath
        self.dp.addProfile(name1)
        self.step.genStep("Verify Interface Labels from LAN side")
        lanlb = self.dp.be.select(comment='LAN Interface Labels', num=2, section=self.dp.be.icon(attr=self.dp.el['icon lan_dialog']).xpath).options
        assert_equal(sorted(lan_labels), sorted(lanlb))
        self.step.genStep("Verify Interface Labels from WAN side")
        wanlb = self.dp.be.select(comment='WAN Interface Labels', num=1, section=self.dp.be.icon(attr=self.dp.el['icon wan_dialog']).xpath).options
        assert_equal(sorted(wan_labels), sorted(wanlb))
        
    def tearDown(self):
        try:
            self.dp.delProfile()
            Logout().logout()
        except Exception as e:
            self.step.genWarning("Exception: %s" % e)
        finally:
            Sel().quit()
