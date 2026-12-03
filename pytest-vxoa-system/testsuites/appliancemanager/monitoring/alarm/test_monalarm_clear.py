import pytest
from api.common.apmgm_dependency import *

pytestmark = [
    pytest.mark.appliancemanager,
    pytest.mark.monitoring,
    pytest.mark.monalarm,
    pytest.mark.test_monalarm_clear
]
class TestMonAlarmClear(unittest.TestCase):
    """
    sel-656: Verify the 'Clear' button in 'Alarm' page
    author: rwei
    """
    def setUp(self):
        self.step = StepGenerator(self.__class__.__doc__)
        assert_true(Login().login())
        
    def test_MonAlarmClear(self):
        self.page = MonAlarm()
        orig_table = self.page.tb.data()
        self.step.genStep("Generate a clearable alarm")
        restRaiseAppAlarm()
        self.page.be.button(ui_name=self.page.el['button def_refresh']).click(1)
        table1 = self.page.tb.data()
        entry1 = [x for x in table1 if x not in orig_table][0]
        self.step.genStep("Generate an unclearable alarm")
        restRaiseAppAlarm(alarm='262166')
        self.page.be.button(ui_name=self.page.el['button def_refresh']).click(1)
        table2 = self.page.tb.data()
        entry2 = [x for x in table2 if x not in table1][0]
        clear_btn = self.page.be.button(ui_name=self.page.el['button def_clear'])
        self.step.genStep("Select a clearable alarm")
        self.page.tb.select(row=entry1[1], column=self.page.el['table time'])
        assert_true(clear_btn.is_enabled())
        self.step.genStep("Select an unclearable alarm")
        self.page.tb.select(row=entry2[1], column=self.page.el['table time'])
        assert_false(clear_btn.is_enabled())
        self.step.genStep("Select the 2 alarms")
        self.page.tb.select(row=[entry1[1], entry2[1]], column=self.page.el['table time'])
        assert_true(clear_btn.is_enabled())
        self.step.genStep("Click Clear button and verify")
        clear_btn.click(1)
        assert_false(clear_btn.is_enabled())
        webui_table = self.page.tb.data()
        rest_table = self.page.parseRest(applianceGet(RestURL.ALARM))
        assert_true(assertRecordsEqual(webui_table, rest_table))
        assert_true(entry2 in webui_table)
        assert_false(entry1 in webui_table)
        
    def tearDown(self):
        try:
            restClearAppAlarm(alarm='262166')
            restClearAppAlarm()
            Logout().logout()
        except Exception as e:
            self.step.genWarning("Exception: %s" % e)
        finally:
            Sel().quit()
