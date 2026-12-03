import pytest
from api.common.gms_dependency import *

pytestmark = [
    pytest.mark.gms,
    pytest.mark.gms_configuration,
    pytest.mark.gms_configuration_networking,
    pytest.mark.tunnelgroupstab,
    pytest.mark.test_tunnelgroupstab_overlays_not_created
]
class TestTunnelGroupstabOverlaysNotCreated(unittest.TestCase):
    """
   Verify  Business Intent Overlays cannot be created if tunnel groups are used
    author: zzhou
    """
    def setUp(self):
        self.step = StepGenerator(self.__class__.__doc__)
        assert_true(Login().login())
        self.menu = Menu()   
        self.report = BusinessIntentOverlaysTab()
        self.page = TunnelgroupsTab()
        self.menu.open(self.page.menu_nav[0],self.page.menu_nav[1])
        self.el_section = self.page.be.icon(attr=self.page.el['icon whole_page'],ignore_hidden = True).xpath
        self.name = genRandomChar('alphabet', 8)

    def test_TunnelGroupstab_Overlays_Not_Created(self):
        self.step.genStep("input a valid tunnal group name and add it")
        self.page.be.link(ui_name=self.page.el['link def_add_name'],section=self.el_section).click(1)
        self.page.be.inputbox(ui_name=self.page.el['inputbox tunnel_name'],section=self.page.be.icon(attr=self.page.el['icon content_tunnel'],ignore_hidden=True).xpath).set(self.name)
        self.page.be.button(ui_name=self.page.el['button add'],section=self.page.be.icon(attr=self.page.el['icon content_tunnel'],ignore_hidden=True).xpath).click(1)
        assert_true(self.page.be.text(ui_name=self.page.el['text suc_add_data']).is_displayed())
        
        self.step.genStep("open business intent overlays")
        self.menu.open(self.report.menu_nav[0], self.report.menu_nav[1])
        self.step.genStep("Add a new overlay name.")
        self.report.be.link(ui_name=self.report.el['link def_add_name'], section=self.report.el['section over_section']).click()
        overlay_name = genRandomChar(str_type = "alphabet",length=6)
        self.report.be.inputbox(ui_name=self.report.el['inputbox overlay_name'], section=self.report.el['text text_create_overlay']).set(overlay_name)
        self.report.be.button(ui_name=self.report.el['button add_overlay_name'], section=self.report.el['text text_create_overlay']).click(1)
        
        assert_true(self.report.be.text(ui_name=self.report.el['text fail_add_over']).is_displayed())
        
        self.report.be.icon(attr=self.report.el['icon close_bt'],ignore_hidden=True).click(5)
        
    def tearDown(self):
        try:
            gmsrest = GmsRest()
            gmsrest.removeApplyTunnelGroups()
            gmsrest.delTunnelGroups()
            Logout().logout()
        except Exception as e:
            self.step.genWarning("Exception: %s" % e)
        finally:
            Sel().quit()

        
