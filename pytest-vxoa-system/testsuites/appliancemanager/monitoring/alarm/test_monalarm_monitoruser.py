import pytest
from api.common.apmgm_dependency import *

pytestmark = [
    pytest.mark.appliancemanager,
    pytest.mark.monitoring,
    pytest.mark.monalarm,
    pytest.mark.test_monalarm_monitoruser,
    pytest.mark.monitoruser
]
class TestMonAlarmMonitorUser(unittest.TestCase):
    """
    sel-660: Verify monitor user can not ack/clear alarms
    author: rwei
    """
    def setUp(self):
        self.step = StepGenerator(self.__class__.__doc__)
        self.drive_data = LoadDriveData.getDriveData(os.path.dirname(__file__)+"/drivedata.csv")
        assert_true(Login().login(self.drive_data['monitor_user'][0], self.drive_data['monitor_user'][1]))
        
    def __verify(self, button):
        self.step.genStep("Click %s button and verify" % button)
        self.page.be.button(ui_name=button).click(1)
        self.page.waitWaitingDialogInvisiable()
        assert_true(self.page.be.text(ui_name=self.page.be.el['common_element']['text no_permission']).is_displayed())
        webui_table = self.page.tb.data()
        assert_true(assertRecordsEqual(self.new_table, webui_table))
        rest_table = self.page.parseRest(applianceGet(RestURL.ALARM))
        assert_true(assertRecordsEqual(webui_table, rest_table))
        
    def test_MonAlarmMonitorUser(self):
        self.page = MonAlarm()
        orig_table = self.page.tb.data()
        self.step.genStep("Generate a clearable alarm")
        restRaiseAppAlarm()
        self.page.be.button(ui_name=self.page.el['button def_refresh']).click(1)
        self.new_table = self.page.tb.data()
        entry = [x for x in self.new_table if x not in orig_table][0]
        self.step.genStep("Select the alarm")
        self.page.tb.select(row=entry[1])
        self.__verify(self.page.el['button def_ack'])
        self.__verify(self.page.el['button def_clear'])
        
    def tearDown(self):
        try:
            restClearAppAlarm()
            Logout().logout()
        except Exception as e:
            self.step.genWarning("Exception: %s" % e)
        finally:
            Sel().quit()
