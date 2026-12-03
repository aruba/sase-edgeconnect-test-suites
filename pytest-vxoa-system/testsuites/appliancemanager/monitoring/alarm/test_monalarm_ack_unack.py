import pytest
from api.common.apmgm_dependency import *

pytestmark = [
    pytest.mark.appliancemanager,
    pytest.mark.monitoring,
    pytest.mark.monalarm,
    pytest.mark.test_monalarm_ack_unack
]
class TestMonAlarmAckUnack(unittest.TestCase):
    """
    sel-655: Verify the 'Ack'/'Unack' button in 'Alarm' page
    author: rwei
    """
    def setUp(self):
        self.step = StepGenerator(self.__class__.__doc__)
        assert_true(Login().login())
        
    def test_MonAlarmAckUnack(self):
        self.page = MonAlarm()
        self.step.genStep("Generate an alarms")
        restRaiseAppAlarm()
        self.page.be.button(ui_name=self.page.el['button def_refresh']).click(1)
        self.step.genStep("Click 'Select All' button")
        self.page.be.button(ui_name=self.page.el['button def_select_all']).click(1)
        self.step.genStep("Verify Ack and Unack buttons before clicking.")
        ack_btn = self.page.be.button(ui_name=self.page.el['button def_ack'])
        unack_btn = self.page.be.button(ui_name=self.page.el['button def_unack'])
        assert_true(ack_btn.is_enabled())
        assert_false(unack_btn.is_enabled())
        self.step.genStep("Click 'Ack' button and verify")
        ack_btn.click(1)
        assert_true(unack_btn.is_enabled())
        assert_false(ack_btn.is_enabled())
        ack_table = self.page.tb.data()
        for entry in ack_table:
            assert_true(entry[6])
        rest_table1 = self.page.parseRest(applianceGet(RestURL.ALARM))
        assert_true(assertRecordsEqual(ack_table, rest_table1))
        self.step.genStep("Click 'Unack' button and verify")
        unack_btn.click(1)
        assert_true(ack_btn.is_enabled())
        assert_false(unack_btn.is_enabled())
        unack_table = self.page.tb.data()
        for entry in unack_table:
            assert_false(entry[6])
        rest_table2 = self.page.parseRest(applianceGet(RestURL.ALARM))
        assert_true(assertRecordsEqual(unack_table, rest_table2))
        
    def tearDown(self):
        try:
            restClearAppAlarm()
            Logout().logout()
        except Exception as e:
            self.step.genWarning("Exception: %s" % e)
        finally:
            Sel().quit()
