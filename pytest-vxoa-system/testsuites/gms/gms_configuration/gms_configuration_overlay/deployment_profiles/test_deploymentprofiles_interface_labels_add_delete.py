import pytest
from api.common.gms_dependency import *

pytestmark = [
    pytest.mark.gms,
    pytest.mark.gms_configuration,
    pytest.mark.gms_configuration_overlay,
    pytest.mark.deployment_profiles,
    pytest.mark.test_deploymentprofiles_interface_labels_add_delete
]
class TestDeploymentProfilesInterfaceLabelsAddDelete(unittest.TestCase):
    """
    sel-1056:Verify user can add/rename/delete labels from deployment profiles
    author: rwei
    """
    def setUp(self):
        self.step = StepGenerator(self.__class__.__doc__)
        assert_true(Login().login())
        self.dp = DeploymentProfiles()
        self.lb = InterfaceLabels()
        menu = Menu()
        menu.open(self.dp.menu_nav[0], self.dp.menu_nav[1])
        
    def test_DeploymentProfilesInterfaceLabelsAddDelete(self):
        rest = GmsRest()
        name1 = genRandomChar('alphabet', 8)
        self.step.genStep("Add a profile %s" % name1)
        tab_container = self.dp.be.icon(attr=self.dp.el['icon tab_content_container']).xpath
        self.button_section = self.dp.be.icon(attr=self.dp.el['icon save_dialog']).xpath
        self.dp.addProfile(name1)
        self.step.genStep("Add new lan label and wan label")
        self.dp.be.icon(attr=self.dp.el['icon interface_labels'], ignore_hidden=True).click(3)
        wan_name1 = genRandomChar('alphabet', 8)
        lan_name1 = genRandomChar('alphabet', 8)
        self.lb.be.select(ui_name=self.lb.el['select type'],section=self.lb.be.icon(attr=self.lb.el['icon inter_dialog']).xpath).set('wan')
        self.lb.be.inputbox(ui_name=self.lb.el['inputbox label'],section=self.lb.be.icon(attr=self.lb.el['icon inter_dialog']).xpath).set(wan_name1)
        self.lb.be.button(ui_name=self.lb.el['button def_add'],section=self.lb.be.icon(attr=self.lb.el['icon inter_dialog']).xpath).click(1)
        self.lb.be.select(ui_name=self.lb.el['select type'],section=self.lb.be.icon(attr=self.lb.el['icon inter_dialog']).xpath).set('lan')
        self.lb.be.inputbox(ui_name=self.lb.el['inputbox label'],section=self.lb.be.icon(attr=self.lb.el['icon inter_dialog']).xpath).set(lan_name1)
        self.lb.be.button(ui_name=self.lb.el['button def_add'],section=self.lb.be.icon(attr=self.lb.el['icon inter_dialog']).xpath).click(1)
        self.lb.be.button(ui_name=self.lb.el['button def_save'],section=self.lb.be.icon(attr=self.lb.el['icon last_close']).xpath).click(1)
        assert_true(wan_name1 in list(rest.getWANLabels().keys()))
        assert_true(lan_name1 in list(rest.getLANLabels().keys()))
        self.step.genStep("Rename the lan label and wan label")
        self.dp.be.icon(attr=self.dp.el['icon interface_labels'], ignore_hidden=True).click(3)
        wan_name2 = genRandomChar('alphabet', 8)
        lan_name2 = genRandomChar('alphabet', 8)
        self.lb.lb_tb.set(row=wan_name1, value={self.lb.el['table label']:wan_name2})
        self.lb.lb_tb.set(row=lan_name1, value={self.lb.el['table label']:lan_name2})
        self.lb.be.button(ui_name=self.lb.el['button def_save'],section=self.lb.be.icon(attr=self.lb.el['icon last_close']).xpath).click(1)
        wan_rest = list(rest.getWANLabels().keys())
        lan_rest = list(rest.getLANLabels().keys())
        assert_false(wan_name1 in wan_rest)
        assert_false(lan_name1 in lan_rest)
        assert_true(wan_name2 in wan_rest)
        assert_true(lan_name2 in lan_rest)
        self.step.genStep("Delete the lan label and wan label")
        self.dp.be.icon(attr=self.dp.el['icon interface_labels'], ignore_hidden=True).click(3)
        self.lb.lb_tb.delete(row=wan_name2)
        self.lb.lb_tb.delete(row=lan_name2)
        self.lb.be.button(ui_name=self.lb.el['button def_save'],section=self.lb.be.icon(attr=self.lb.el['icon last_close']).xpath).click(1)
        self.lb.be.button(ui_name=self.lb.el['button sub_save'],section=self.lb.el['text sub_title']).click(1)
        wan_rest = list(rest.getWANLabels().keys())
        lan_rest = list(rest.getLANLabels().keys())
        assert_false(wan_name2 in wan_rest)
        assert_false(lan_name2 in lan_rest)
        
    def tearDown(self):
        try:
            self.dp.delProfile()
            Logout().logout()
        except Exception as e:
            self.step.genWarning("Exception: %s" % e)
        finally:
            Sel().quit()
