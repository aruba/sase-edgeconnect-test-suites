import pytest
from api.common.gms_dependency import *

pytestmark = [
    pytest.mark.gms,
    pytest.mark.gms_configuration,
    pytest.mark.gms_configuration_networking,
    pytest.mark.routestab,
    pytest.mark.test_routestab_inter_vlan_routing
]
class TestRoutesTabInterVlanRouting(unittest.TestCase):
    """
    sel-1343:Verify the function of checking, unchecking "Inter-VLAN Routing" works well.
    author: yizhang
    """
    def setUp(self):
        self.step = StepGenerator(self.__class__.__doc__)
        assert_true(Login().login())
        self.report = RoutesTab()
        self.tree = DynaTree()
        self.menu = Menu()
        self.menu.open(self.report.menu_nav[0],self.report.menu_nav[1])
        self.sp = ApMgmGlobals.getAppliance()
        self.spsession = ApplianceSession(self.sp)
        self.tree.select("%s (%s)" % (self.sp['mgmt_addr'], self.sp['name'].upper()))
        self.report.waitWaitingDialogInvisiable()
    
    def test_RoutesTabInterVlanRouting(self):
        self.step.genStep("Get original rest value of '%s'." % self.report.el['checkbox def_inter_lan_routing'])
        self.org_val = applianceGet(self.report.rest)['lanRoutingMode']
        
        self.step.genStep("Verify '%s' is checked by default." % self.report.el['checkbox def_inter_lan_routing'])
        self.inter_vlan = self.report.be.checkbox(ui_name=self.report.el['checkbox def_inter_lan_routing'])
        assert_true(self.inter_vlan.value)
        
        self.__checkAndVerify(False, 0)
        self.__checkAndVerify(True, self.org_val)
        
    def __checkAndVerify(self, check, exp_rest):
        self.step.genStep("Check '%s': %s." % (self.report.el['checkbox def_inter_lan_routing'], check))
        self.inter_vlan.set(check)
        self.step.genStep("Click on button Apply.")
        self.report.be.button(ui_name=self.report.el['button def_apply']).click()
        self.report.waitWaitingDialogInvisiable()
        
        self.step.genStep("Verify dialog '%s' is displayed." % self.report.el['text dlg_reboot'])
        self.step.genInfo("Text '%s' is displayed." % self.report.el['text dlg_reboot_prompt'])
        assert_true(self.report.be.text(ui_name=self.report.el['text dlg_reboot_prompt'], section=self.report.el['text dlg_reboot']).is_displayed())
        self.step.genInfo("Button '%s' is displayed." % self.report.el['button apply_reboot'])
        assert_true(self.report.be.button(ui_name=self.report.el['button apply_reboot'], section=self.report.el['text dlg_reboot']).is_displayed())
        self.step.genInfo("Button '%s' is displayed." % self.report.el['button def_cancel'])
        assert_true(self.report.be.button(ui_name=self.report.el['button def_cancel'], section=self.report.el['text dlg_reboot']).is_displayed())
        
        self.step.genStep("Click on button Cancel in dialog and the main button Cancel.")
        self.report.be.button(ui_name=self.report.el['button def_cancel'], section=self.report.el['text dlg_reboot']).click()
        self.report.be.button(ui_name=self.report.el['button def_cancel']).click()
        
        self.step.genStep("Verify '%s' value is restored." % self.report.el['checkbox def_inter_lan_routing'])
        assert_equal(self.inter_vlan.value, not check)
        
        self.step.genStep("Check '%s': %s." % (self.report.el['checkbox def_inter_lan_routing'], check))
        self.inter_vlan.set(check)
        self.step.genStep("Click on button Apply.")
        self.report.be.button(ui_name=self.report.el['button def_apply']).click()
        self.report.waitWaitingDialogInvisiable()
        
        self.step.genStep("Click on button '%s' in dialog." % self.report.el['button apply_reboot'])
        self.report.be.button(ui_name=self.report.el['button apply_reboot'], section=self.report.el['text dlg_reboot']).click()
        self.step.genStep("Verify success msg '%s' is displayed." % self.report.el['text dlg_reboot_success'])
        msg_bar = self.report.be.icon(attr=self.report.be.el['common_element']['icon global_msg'])
        self.report.be.wait(10).until(self.report.be.ec.text_to_be_present_in_element(msg_bar.xpath, self.report.el['text dlg_reboot_success']))
        self.step.genStep("Wait until the appliance gets up.")
        assert_true(session.waitForAppliancesToReboot([self.spsession]))
        time.sleep(120)
        self.spsession.close()
        self.spsession = ApplianceSession(self.sp)
        
        self.step.genStep("Click on button Refresh.")
        self.report.be.button(ui_name=self.report.el['button def_refresh']).click()
        self.report.waitWaitingDialogInvisiable()
        self.step.genStep("Verify checkbox '%s' is checked: %s." % (self.report.el['checkbox def_inter_lan_routing'], check))
        assert_equal(self.inter_vlan.value, check)
        self.step.genStep("Verify rest data is also correct.")
        act_rest = applianceGet(self.report.rest)['lanRoutingMode']
        assert_equal(act_rest, exp_rest)
        
    def tearDown(self):
        try:
            self.step.genStep("Restore all settings.")
            session.waitForAppliancesToReboot([self.spsession],10)
            self.spsession.close()
            self.spsession = ApplianceSession(self.sp)
            config = self.spsession.execute("show running-config")
            if "system routing redundancy none" in config:
                self.spsession.execute("system routing redundancy default")
                self.spsession.execute("write memory")
                self.spsession.execute("reboot")
                session.waitForAppliancesToReboot([self.spsession])
                self.spsession.close()
                time.sleep(120)
            Logout().logout()
        except Exception as e:
            self.step.genWarning("Exception: %s" % e)
        finally:
            self.spsession.close()
            Sel().quit()
