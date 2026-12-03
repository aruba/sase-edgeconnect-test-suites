import pytest
from api.common.apmgm_dependency import *

pytestmark = [
    pytest.mark.appliancemanager,
    pytest.mark.monitoring,
    pytest.mark.monalarm,
    pytest.mark.test_monalarm_refresh
]
class TestMonAlarmRefresh(unittest.TestCase):
    """
    sel-653: Verify the Refresh button in Alarm page
    author: rwei
    """
    def setUp(self):
        self.step = StepGenerator(self.__class__.__doc__)
        assert_true(Login().login())
        
    def test_MonAlarmRefresh(self):
        self.page = MonAlarm()
        self.step.genStep("Verify the original table is consistent with rest api")
        orig_table = self.page.tb.data()
        rest_table1 = self.page.parseRest(applianceGet(RestURL.ALARM))
        assert_true(assertRecordsEqual(orig_table, rest_table1))
        self.step.genStep("Sleep 2 minutes and verify the refresh message")
        time.sleep(120)
        refresh_msg = self.page.el['text refresh_min_msg'] % 2
        assert_true(self.page.be.text(ui_name=refresh_msg).is_displayed())
        self.step.genStep("Generate an alarm")
        restRaiseAppAlarm()
        webui_table1 = self.page.tb.data()
        assert_true(assertRecordsEqual(orig_table, webui_table1))
        self.step.genStep("Click Refresh button")
        self.page.be.button(ui_name=self.page.el['button def_refresh']).click(1)
        self.step.genStep("Verify the table data")
        webui_table2 = self.page.tb.data()
        rest_table2 = self.page.parseRest(applianceGet(RestURL.ALARM))
        assert_true(assertRecordsEqual(webui_table2, rest_table2))
        assert_true(len(webui_table2) - len(webui_table1) == 1)
        
    def tearDown(self):
        try:
            restClearAppAlarm()
            Logout().logout()
        except Exception as e:
            self.step.genWarning("Exception: %s" % e)
        finally:
            Sel().quit()
