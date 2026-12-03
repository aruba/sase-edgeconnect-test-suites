import pytest
from api.common.gms_dependency import *

pytestmark = [
    pytest.mark.gms,
    pytest.mark.gms_configuration,
    pytest.mark.gms_configuration_networking,
    pytest.mark.tunnelgroupstab,
    pytest.mark.test_tunnelgroupstab_verify_setting
]
class TestTunnelGroupstabVerifySetting(unittest.TestCase):
    """
    Verify setting button work fine in Tunnel Groups page 
    author: zzhou
    """
    def setUp(self):
        self.step = StepGenerator(self.__class__.__doc__)
        assert_true(Login().login())
        self.menu = Menu()   
        self.report = TunnelgroupsTab()
        self.page = TunnelgroupsTab(False)
        self.menu.open(self.report.menu_nav[0],self.report.menu_nav[1])
        self.el_section = self.report.be.icon(attr=self.report.el['icon whole_page'],ignore_hidden = True).xpath
        self.name = genRandomChar('alphabet', 8)
        self.app = ApMgmGlobals.getAppliance()

    def test_TunnelGroupstab_Verify_setting(self):
        self.step.genStep("input a valid tunnal group name and add it")
        self.report.be.link(ui_name=self.report.el['link def_add_name'],section=self.el_section).click(1)
        self.report.be.inputbox(ui_name=self.report.el['inputbox tunnel_name'],section=self.report.be.icon(attr=self.report.el['icon content_tunnel'],ignore_hidden=True).xpath).set(self.name)
        self.report.be.button(ui_name=self.report.el['button add'],section=self.report.be.icon(attr=self.report.el['icon content_tunnel'],ignore_hidden=True).xpath).click(1)
        assert_true(self.report.be.text(ui_name=self.report.el['text suc_add_data']).is_displayed())

        self.step.genStep("click setting button ")
        self.report.be.button(ui_name=self.report.el['button setting']).click(1)
        self.set_section = self.report.be.icon(attr=self.report.el['icon content_tunnel'],ignore_hidden = True).xpath

        self.step.genStep("set the enbale as False then reopen , check the setting status")
        self.report.be.checkbox(ui_name=self.report.el['checkbox enable'],section=self.set_section).set(False)
        self.report.be.button(ui_name=self.report.el['button def_save'],section=self.set_section).click(1)
        assert_true(self.report.be.text(ui_name=self.report.el['text set_save']).is_displayed())
        time.sleep(20)
        self.report.be.button(ui_name=self.report.el['button setting']).click(2)
        
        one_result = self.report.be.icon(attr=self.report.el['icon set_dialog'],ignore_hidden=True).text
        self.report.be.button(ui_name=self.report.el['button cancel'],section=self.report.be.icon(attr=self.report.el['icon close_dialog'],ignore_hidden=True).xpath).click(1)

        assert_true(self.report.el['text pause_tunnel'] in one_result)
        
        self.step.genStep("after check the result, reopen it and we set the enable as True")
        self.report.be.button(ui_name=self.report.el['button setting']).click(2)
        self.report.be.checkbox(ui_name=self.report.el['checkbox enable'],section=self.set_section).set(True)
        self.report.be.button(ui_name=self.report.el['button def_save'],section=self.set_section).click(2)
        time.sleep(20)
        
        self.report.be.button(ui_name=self.report.el['button setting']).click(2)
        self.step.genStep("check the result")
        two_result = self.report.be.icon(attr=self.report.el['icon set_dialog'],ignore_hidden=True).text
        self.report.be.button(ui_name=self.report.el['button cancel'],section=self.report.be.icon(attr=self.report.el['icon close_dialog'],ignore_hidden=True).xpath).click(1)

        assert_true(self.report.el['text run_tunnel'] in two_result)

        self.step.genStep("turn to page to manage appliance and tunnel group page")
        self.report.be.link(ui_name=self.report.el['link def_manage_app'],section=self.el_section).click(1)
        
        self.step.genStep("click setting and set the enbale as False")
        self.page.be.button(ui_name=self.page.el['button setting']).click(2)
        self.page.be.checkbox(ui_name=self.page.el['checkbox enable'],section=self.page.be.icon(attr=self.page.el['icon apply_dialog'],ignore_hidden=True).xpath).set(False)
        self.page.be.button(ui_name=self.page.el['button def_save'],section=self.page.be.icon(attr=self.page.el['icon apply_dialog'],ignore_hidden=True).xpath).click(1)
        
        self.step.genStep("then reopen,check the setting status")
        time.sleep(20)
        self.page.be.button(ui_name=self.page.el['button setting']).click(2)
        last_result = self.page.be.icon(attr=self.page.el['icon set_dialog'],ignore_hidden=True).text
        self.page.be.button(ui_name=self.page.el['button cancel'],section=self.page.be.icon(attr=self.page.el['icon close_dialog'],ignore_hidden=True).xpath).click(1)

        assert_true(self.page.el['text pause_tunnel'] in last_result)

        self.step.genStep("select one appliance and choose one ,then apply")
        self.tree = DynaTree()  
        self.tree.select("%s (%s)" % (self.app['mgmt_addr'], self.app['name'].upper()))
        
        self.page.be.checkbox(ui_name=self.name,section=self.page.be.icon(attr=self.page.el['icon add_remove_tunnel'],ignore_hidden=True).xpath).set(True)
        self.page.be.button(ui_name=self.page.el['button apply'],section=self.page.be.icon(attr=self.page.el['icon add_remove_tunnel']).xpath).click(1)
        self.page.be.button(ui_name=self.page.el['button apply'],section=self.page.be.icon(attr=self.page.el['icon apply_dialog'],ignore_hidden=True).xpath).click(1)
        assert_true(self.page.be.text(ui_name=self.page.el['text app_ch']).is_displayed())
        
        self.step.genStep("then reopen,check the setting status, paused should be changed to running")
        self.page.be.button(ui_name=self.page.el['button setting']).click(2)
        run_result = self.page.be.icon(attr=self.page.el['icon set_dialog'],ignore_hidden=True).text
        self.page.be.button(ui_name=self.page.el['button cancel'],section=self.page.be.icon(attr=self.page.el['icon close_dialog'],ignore_hidden=True).xpath).click(1)

        assert_true(self.page.el['text run_tunnel'] in run_result)

        self.step.genStep("click edit tunnel group and delete the tunnle group")
        self.page.be.link(ui_name=self.page.el['link def_edit_tunnel'],section=self.page.be.icon(attr=self.page.el['icon whole_manage'],ignore_hidden=True).xpath).click(2)

    def tearDown(self):
        try:
            self.report.be.link(ui_name=self.report.el['link def_delete'],section=self.report.be.icon(attr=self.report.el['icon tunnel_section'],ignore_hidden=True).xpath).click(1)
            self.report.be.button(ui_name=self.report.el['button delete'],section=self.report.be.icon(attr=self.report.el['icon content_tunnel'],ignore_hidden=True).xpath).click(1)
            Logout().logout()
        except Exception as e:
            self.step.genWarning("Exception: %s" % e)
        finally:
            Sel().quit()
