import pytest
from api.common.gms_dependency import *
import time

pytestmark = [
    pytest.mark.gms,
    pytest.mark.gms_maintenance,
    pytest.mark.apprebootshutdown,
    pytest.mark.TestAppRebootShutdownSelectedAppliances
]
class TestAppRebootShutdownSelectedAppliances(unittest.TestCase):
    """
    Verify the selected appliance(s) can be rebooted correctly
    author: yizhang
    """
    def setUp(self):
        self.step = StepGenerator(self.__class__.__doc__)
        assert_true(Login().login())
        self.tree = DynaTree()
        self.rs = RebootShutdown()
        self.menu = Menu()
        self.sps = GmsTestGlobals.getTestbed().SPs()
        self.spsessions = []
        
    def __waitForAppUp(self, sessions):
        self.step.genStep("Wait for appliances getting up...")
        assert_true(session.waitForAppliancesToReboot(sessions))
        time.sleep(120)
        list(map(lambda x: x.close(), sessions))
    
    def test_ApprebootShutdownSelectedAppliances(self):
        main = self.rs.be.el['gms_reboot_shutdown_dialog']
        selected_apps = []
        exp_data = []
        for sp in self.sps:
            sel_app = "%s (%s)" % (sp['mgmt_addr'], sp['name'].upper())
            self.step.genStep("Select appliance %s" % sel_app)
            self.tree.select(sel_app)
            time.sleep(10)
            selected_apps.append(sp)
            exp_data.append([sel_app])
            self.spsessions = [ApplianceSession(x) for x in selected_apps]
            self.step.genStep("Open Reboot/Shutdown dialog")
            self.menu.open(self.rs.menu_nav[0], self.rs.menu_nav[1])
            self.rs.ntb = self.rs.tb(index=self.rs.el['table mgmt_ip_grp_name'],table = self.rs.be.icon(attr=self.rs.el['icon table_data']).xpath) 

            if len(selected_apps) == 2: 
                assert_equal(sorted(self.rs.ntb.data()), [[self.tree.getParent(sel_app)]])
            else:
                assert_equal(sorted(self.rs.ntb.data()), sorted(exp_data))
            self.step.genStep("Select radiobutton Reboot and click Reboot Now")
            self.rs.be.radiobutton(ui_name=main['radiobutton def_reboot'],section=main['section alert_dialog']).click()
            self.rs.be.button(ui_name=main['button def_reboot_now'],section=main['section alert_dialog']).click()
            self.rs.be.button(ui_name=main['button def_reboot_now'],section=main['section confirm_dialog']).click(2)
            self.__waitForAppUp(self.spsessions)
        
        for sp in self.sps[0:-1]:
            desel_app = "%s (%s)" % (sp['mgmt_addr'], sp['name'].upper())
            self.step.genStep("Deselect appliance %s" % desel_app)
            self.tree.disselect(desel_app)
            selected_apps.remove(sp)
            exp_data.remove([desel_app])
            self.spsessions = [ApplianceSession(x) for x in selected_apps]
            self.step.genStep("Open Reboot/Shutdown dialog")
            self.menu.open(self.rs.menu_nav[0], self.rs.menu_nav[1])
            self.rs.ntb = self.rs.tb(index=self.rs.el['table mgmt_ip_grp_name'],table = self.rs.be.icon(attr=self.rs.el['icon table_data']).xpath) 
            assert_equal(sorted(self.rs.ntb.data()), sorted(exp_data))
            self.step.genStep("Select radiobutton Reboot and click Reboot Now")
            self.rs.be.radiobutton(ui_name=main['radiobutton def_reboot'],section=main['section alert_dialog']).click()
            self.rs.be.button(ui_name=main['button def_reboot_now'],section=main['section alert_dialog']).click()
            self.rs.be.button(ui_name=main['button def_reboot_now'],section=main['section confirm_dialog']).click(2)
            self.__waitForAppUp(self.spsessions)

    def tearDown(self):
        try:
            down_spsession = [x for x in self.spsessions if not x.reachable()]
            if down_spsession: self.__waitForAppUp(down_spsession)
            Logout().logout()
        except Exception as e:
            self.step.genWarning("Exception: %s" % e)
        finally:
            Sel().quit()
