import pytest
from api.common.apmgm_dependency import *

pytestmark = [
    pytest.mark.appliancemanager,
    pytest.mark.support,
    pytest.mark.logviewer,
    pytest.mark.test_logviewer_alarm_logs
]
class TestLogViewerAlarmLogs(unittest.TestCase):
    """
    Verify the Log Filter for Alarm works well
    author: rwei
    """
    def setUp(self):
        self.step = StepGenerator(self.__class__.__doc__)
        assert_true(Login().login())
        
    def __setAndVerifyLogs(self, end_date):
        self.step.genStep("Set End Date: %s" % end_date)
        self.page.be.inputbox(ui_name=self.page.el['inputbox def_end_date'], axes='following-sibling', ignore_hidden=True).set(end_date)
        records = random.randint(1,10)
        self.step.genStep("Set No of Recordse: %s" % records)
        self.page.be.inputbox(ui_name=self.page.el['inputbox def_records'], axes='following-sibling', ignore_hidden=True).set(records)
        self.step.genStep("Verify and click button %s" % self.page.el['button def_retrieve_logs'])
        assert_true(self.page.be.button(ui_name=self.page.el['button def_retrieve_logs']).is_enabled())
        self.page.be.button(ui_name=self.page.el['button def_retrieve_logs']).click(1)
        self.page.waitWaitingDialogInvisiable(timeout=60)
        assert_false(self.page.be.button(ui_name=self.page.el['button def_retrieve_logs']).is_enabled())
        self.step.genStep("Verify Logs")
        entries = self.page.tb.data()
        assert_equal(records, len(entries))
        for entry in entries:
            assert_true(self.now_date in entry[0])
        
    def test_LogViewerAlarmLogs(self):
        self.page = SupportLogViewer()
        self.step.genStep("Select log type: %s" % self.page.el['text option_alarm'])
        self.page.be.select(ui_name=self.page.el['select def_type']).set(self.page.el['text option_alarm'])
        self.now_date = time.strftime("%m/%d/%Y", time.localtime())
        self.__setAndVerifyLogs("Now")
        self.__setAndVerifyLogs(self.now_date)
        
    def tearDown(self):
        try:
            Logout().logout()
        except Exception as e:
            self.step.genWarning("Exception: %s" % e)
        finally:
            Sel().quit()
