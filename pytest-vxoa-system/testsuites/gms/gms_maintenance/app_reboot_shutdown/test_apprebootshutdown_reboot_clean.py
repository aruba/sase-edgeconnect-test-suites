import pytest
from api.common.gms_dependency import *
import time

pytestmark = [
    pytest.mark.gms,
    pytest.mark.gms_maintenance,
    pytest.mark.apprebootshutdown,
    pytest.mark.TestAppRebootShutdownRebootClean
]
class TestAppRebootShutdownRebootClean(unittest.TestCase):
    """
    Verify the reboot operation with "Reboot Clean" checked
    author: yizhang
    """
    def setUp(self):
        self.step = StepGenerator(self.__class__.__doc__)
        assert_true(Login().login())
        self.tree = DynaTree()
        self.rs = RebootShutdown()
        self.menu = Menu()
        self.sp = ApMgmGlobals.getOtherAppliance()
        self.spsession = ApplianceSession(self.sp)
        
    def test_ApprebootShutdownRebootClean(self):
        main = self.rs.be.el['gms_reboot_shutdown_dialog']
        sel_app = "%s (%s)" % (self.sp['mgmt_addr'], self.sp['name'].upper())
        self.step.genStep("Select appliance %s" % sel_app)
        self.tree.select(sel_app)
        self.step.genStep("Open Reboot/Shutdown dialog")
        self.menu.open(self.rs.menu_nav[0], self.rs.menu_nav[1])
        self.step.genStep("Select checkbox Reboot Clean, radiobutton Reboot and click Reboot Now")
        self.rs.be.checkbox(ui_name=main['checkbox def_reboot_clean']).set(True)
        self.rs.be.radiobutton(num=1, section=main['text def_operation']).click()
        self.rs.be.button(ui_name=main['button def_reboot_now']).click()
        self.rs.be.button(ui_name=main['button def_reboot_now'],section=main['section confirm_dialog']).click(2)
        self.step.genStep("Verify appliance is rebooted and wait for app coming up")
        assert_true(session.waitForAppliancesToReboot([self.spsession]))
        time.sleep(90)
        
    def tearDown(self):
        try:
            if not self.spsession.reachable():
                session.waitForAppliancesToReboot([self.spsession])
                time.sleep(60)
            self.spsession.close()
            Logout().logout()
        except Exception as e:
            self.step.genWarning("Exception: %s" % e)
        finally:
            Sel().quit()
