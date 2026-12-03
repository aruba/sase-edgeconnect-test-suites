import pytest
from api.common.gms_dependency import *

pytestmark = [
    pytest.mark.gms,
    pytest.mark.gms_monitoring,
    pytest.mark.alarms,
    pytest.mark.test_gms_button_status
]
class TestGmsHistoryViewButtonStatus(unittest.TestCase):
    """
    Verify that "Select All", "Ack", "UnAck" and "Clear" buttons are disabled for GMS Historical Alarm
    author:wchen
    """
    def setUp(self):
        self.step = StepGenerator(self.__class__.__doc__)
        assert_true(Login().login())
        
    def test_gmsHistoryViewButtonStatus(self):
        alarm = AlarmTab()
        menu = Menu()
        menu.open(alarm.menu_nav[0],alarm.menu_nav[1])
        tabnav = TabNav()
        tabnav.switch(alarm.menu_nav[1])
        self.step.genStep("Switch to the '%s' view of GMS alarm." % alarm.el['button def_history'])
        alarm.be.button(ui_name=alarm.el['button def_history']).click(1)
        self.step.genStep("Check the buttons status.")
        for btn in [alarm.el['button def_select_all'],alarm.el['button def_ack'],alarm.el['button def_unack'],alarm.el['button def_clear']]:
            self.step.genInfo("Check the '%s' button is disabled." % btn)
            assert_false(alarm.be.button(ui_name=btn).is_enabled())
            
    def tearDown(self):
        try:
            Logout().logout()
        except Exception as e:
            self.step.genWarning("Exception: %s" % e)
        finally:
            Sel().quit()
