import pytest
from api.common.gms_dependency import *

pytestmark = [
    pytest.mark.gms,
    pytest.mark.gms_configuration,
    pytest.mark.gms_configuration_networking,
    pytest.mark.tunnelgroupstab,
    pytest.mark.test_tunnelgroupstab_overlays_used
]
class TestTunnelGroupstabOverlaysUsed(unittest.TestCase):
    """
   Verify tunnel group cannot be opened if Business Intent Overlays are used
    author: zzhou
    """
    def setUp(self):
        self.step = StepGenerator(self.__class__.__doc__)
        assert_true(Login().login())
        self.menu = Menu()   
        self.report = BusinessIntentOverlaysTab()
        self.page = TunnelgroupsTab()
        self.gmsrest = GmsRest()
        self.gmsrest.removeApplyOverlay()
        self.gmsrest.delOverlays()
        self.gmsrest.removeApplyTunnelGroups()
        self.gmsrest.delTunnelGroups()
        time.sleep(5)
        self.menu.open(self.report.menu_nav[0],self.report.menu_nav[1])

    def test_TunnelGroupstab_Overlays_Used(self):
        self.step.genStep("Add a new overlay name.")
        self.report.be.link(ui_name=self.report.el['link def_add_name'], section=self.report.el['section over_section']).click()
        overlay_name = genRandomChar(str_type = "alphabet",length=6)
        self.report.be.inputbox(ui_name=self.report.el['inputbox overlay_name'], section=self.report.el['text text_create_overlay']).set(overlay_name)
        self.report.be.button(ui_name=self.report.el['button add_overlay_name'], section=self.report.el['text text_create_overlay']).click(5)

        self.step.genStep("open the tunnel group page and check the status")
        self.menu.open(self.page.menu_nav[0],self.page.menu_nav[1])
        time.sleep(10)
        assert_true(self.page.be.text(ui_name=self.page.el['text fail_use_tunnel']).is_displayed())
        self.page.be.icon(attr=self.page.el['icon close_bt'],ignore_hidden = True).click(5)
        
        self.step.genStep("turn to page overlay and delete the overlay")
        
        self.report.be.link(ui_name=self.report.el['link def_del_name'], section=self.report.el['section over_section']).click(2)
        self.report.be.button(ui_name=self.report.el['button delete_overlay_name'], section=self.report.el['text text_delete_overlay']).click()
        self.report.be.button(ui_name=self.report.el['button def_save'], section=self.report.el['text def_title'], ignore_hidden=True).click(5)
        
        self.step.genStep("turn to page tunnel group and check we can open it")
        self.menu.open(self.page.menu_nav[0],self.page.menu_nav[1])
        time.sleep(5)
        self.addsection = self.page.be.icon(attr=self.page.el['icon tunnel_section'],ignore_hidden = True).xpath
        
        self.step.genStep("Verify add,rename ,save elements are displayed.")
        assert_true(self.page.be.button(ui_name=self.page.el['button save']).is_displayed())
        assert_false(self.page.be.button(ui_name=self.page.el['button save']).is_enabled())
        
        assert_true(self.page.be.link(ui_name=self.page.el['link def_add_name'],section=self.addsection).is_displayed())
        assert_true(self.page.be.link(ui_name=self.page.el['link def_add_name'],section=self.addsection).is_enabled())
        assert_true(self.page.be.link(ui_name=self.page.el['link def_delete'],section=self.addsection).is_displayed())
        assert_true(self.page.be.link(ui_name=self.page.el['link def_delete'],section=self.addsection).is_enabled())
        
    def tearDown(self):
        try:
            self.gmsrest.removeApplyOverlay()
            self.gmsrest.delOverlays()
            time.sleep(3)
            Logout().logout()
        except Exception as e:
            self.step.genWarning("Exception: %s" % e)
        finally:
            Sel().quit()
        
