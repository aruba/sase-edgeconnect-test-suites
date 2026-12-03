import pytest
from api.common.gms_dependency import *

pytestmark = [
    pytest.mark.gms,
    pytest.mark.gms_configuration,
    pytest.mark.gms_configuration_networking,
    pytest.mark.tunnelgroupstab,
    pytest.mark.test_tunnelgroupstab_verify_cancel
]
class TestTunnelGroupstabVerifyCancel(unittest.TestCase):
    """
    Verify cancel button work fine in Tunnel Groups page 
    author: zzhou
    """
    def setUp(self):
        self.step = StepGenerator(self.__class__.__doc__)
        assert_true(Login().login())
        self.menu = Menu()   
        self.report = TunnelgroupsTab()
        self.menu.open(self.report.menu_nav[0],self.report.menu_nav[1])
        self.el_section = self.report.be.icon(attr=self.report.el['icon whole_page'],ignore_hidden = True).xpath
        self.name = genRandomChar('alphabet', 8)

    def test_TunnelGroupstab_VerifyCancel(self):
        self.step.genStep("add a new tunnel group")
        self.report.be.link(ui_name=self.report.el['link def_add_name'],section=self.el_section).click(1)
        self.report.be.inputbox(ui_name=self.report.el['inputbox tunnel_name'],section=self.report.be.icon(attr=self.report.el['icon content_tunnel'],ignore_hidden=True).xpath).set(self.name)
        self.report.be.button(ui_name=self.report.el['button add'],section=self.report.be.icon(attr=self.report.el['icon content_tunnel'],ignore_hidden=True).xpath).click(1)
        assert_true(self.report.be.text(ui_name=self.report.el['text suc_add_data']).is_displayed())

        assert_equal(self.report.be.radiobutton(ui_name=self.report.el['radiobutton def_con_interface']).value,True)
        
        self.step.genStep("set Only Connect These Labels as true")
        self.report.be.radiobutton(ui_name=self.report.el['radiobutton def_only_label']).set(True)
        self.report.be.button(ui_name=self.report.el['button cancel']).click(1)
        
        self.step.genStep("verify that cancel can function it, make sure it is still be true status")
        assert_equal(self.report.be.radiobutton(ui_name=self.report.el['radiobutton def_con_interface']).value,True)
        
        self.step.genStep("set Cross Connect Interfaces as true")
        self.report.be.checkbox(ui_name=self.report.el['checkbox def_con_interface'],section=self.el_section).set(True)
        self.report.be.button(ui_name=self.report.el['button cancel']).click(1)
        
        self.step.genStep("after cancel, verify the status still can come back to be false status")
        assert_equal(self.report.be.checkbox(ui_name=self.report.el['checkbox def_con_interface'],section=self.el_section).value,False)
        
    def tearDown(self):
        try:   
            self.report.be.link(ui_name=self.report.el['link def_delete'],section=self.el_section).click(1)
            self.report.be.button(ui_name=self.report.el['button delete'],section=self.report.be.icon(attr=self.report.el['icon content_tunnel'],ignore_hidden=True).xpath).click(1)
            Logout().logout()
        except Exception as e:
            self.step.genWarning("Exception: %s" % e)
        finally:
            Sel().quit()

