import pytest
from api.common.gms_dependency import *

pytestmark = [
    pytest.mark.gms,
    pytest.mark.gms_monitoring,
    pytest.mark.healthmaptab,
    pytest.mark.test_healthmaptab_buttons_status
]
class TestHealthmapTabButtonsStatus(unittest.TestCase):
    """
    sel-1385:Verify status of buttons "Alarms", "Packet Loss", "Latency", "Jitter" is correct
    author: yizhang
    """
    def setUp(self):
        self.step = StepGenerator(self.__class__.__doc__)
        self.drive_data = LoadDriveData.getDriveData(os.path.dirname(__file__)+"/drivedata.csv")
        assert_true(Login().login())
        self.report = HealthmapTab()
        Menu().open(self.report.menu_nav[0],self.report.menu_nav[1])
        self.buttons = [self.report.el['button def_alarm'], self.report.el['button def_packet_loss'], self.report.el['button def_latency'], self.report.el['button def_jitter']]
    
    def test_HealthmapTabButtonsStatus(self):
        orig_status = self.__getStatus()
        self.step.genStep("Click buttons %s one by one." % self.buttons)
        for btn in self.buttons:
            self.report.be.button(ui_name=btn).click()
            self.report.waitWaitingDialogInvisiable()
        
        self.step.genStep("Verify buttons status is changed.")
        exp_status = [not x for x in orig_status]
        act_status = self.__getStatus()
        self.step.genInfo("Exp status: %s, act status: %s." % (exp_status, act_status))
        assert_equal(exp_status, act_status)
        
        self.step.genStep("Restore buttons status.")
        for btn in self.buttons:
            self.report.be.button(ui_name=btn).click()
            self.report.waitWaitingDialogInvisiable()
        
        self.step.genStep("Verify buttons status is restored.")
        exp_status = orig_status
        act_status = self.__getStatus()
        self.step.genInfo("Exp status: %s, act status: %s." % (exp_status, act_status))
        assert_equal(exp_status, act_status)
    
    def __getStatus(self):
        results = []
        self.step.genStep("Get buttons status.")
        for btn in self.buttons:
            status = 'ui-state-active' in self.report.be.button(ui_name=btn).attr_class
            self.step.genInfo("Button '%s' is %s." % (btn, 'active' if status else 'not active'))
            results.append(status)
        return results
    
    def tearDown(self):
        try:
            Logout().logout()
        except Exception as e:
            self.step.genWarning("Exception: %s" % e)
        finally:
            Sel().quit()
