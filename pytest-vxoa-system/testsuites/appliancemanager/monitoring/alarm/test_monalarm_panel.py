import pytest
from api.common.apmgm_dependency import *

pytestmark = [
    pytest.mark.appliancemanager,
    pytest.mark.monitoring,
    pytest.mark.monalarm,
    pytest.mark.test_monalarm_panel
]
class TestMonAlarmPanel(unittest.TestCase):
    """
    sel-661: Verify the number of alarm in alarm panel is the same in the table
    author: rwei
    """
    def setUp(self):
        self.step = StepGenerator(self.__class__.__doc__)
        assert_true(Login().login())
        
    def test_MonAlarmPanel(self):
        self.page = MonAlarm()
        
        for alarm_id in [None, '262157', '262158', '262166']:
            if alarm_id:
                self.step.genStep("Generate an alarm")
                restRaiseAppAlarm(alarm_id)
                Sel().refresh()
                time.sleep(1)
            self.step.genStep("Get the alarms in the table")
            orig_table = self.page.tb.data()
            cr_tb = str(len([x for x in orig_table if self.page.el['text severity_critical'] in x]))
            ma_tb = str(len([x for x in orig_table if self.page.el['text severity_major'] in x]))
            mi_tb = str(len([x for x in orig_table if self.page.el['text severity_minor'] in x]))
            wn_tb = str(len([x for x in orig_table if self.page.el['text severity_warn'] in x]))
            self.step.genStep("Get the alarms in the panel")
            panel_info = self.page.be.icon(attr=self.page.el['icon alarm_panel'], ignore_hidden=True).text.split()
            cr_pn = panel_info[1]
            ma_pn = panel_info[3]
            mi_pn = panel_info[5]
            wn_pn = panel_info[7]
            assert_equal(cr_tb, cr_pn)
            assert_equal(ma_tb, ma_pn)
            assert_equal(mi_tb, mi_pn)
            assert_equal(wn_tb, wn_pn)
        
    def tearDown(self):
        try:
            restClearAppAlarm('262157')
            restClearAppAlarm('262158')
            restClearAppAlarm('262166')
            Logout().logout()
        except Exception as e:
            self.step.genWarning("Exception: %s" % e)
        finally:
            Sel().quit()
