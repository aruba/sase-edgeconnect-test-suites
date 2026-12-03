import pytest
from api.common.gms_dependency import *

pytestmark = [
    pytest.mark.gms,
    pytest.mark.gms_monitoring,
    pytest.mark.alarms,
    pytest.mark.test_alarms_history_ack
]
class TestAlarmsHistoryAck(unittest.TestCase):
    """
    sel-1109:Verify that "Select All", "Ack", "UnAck" buttons work well for History table
    author:llei
    """
    def setUp(self):
        self.step = StepGenerator(self.__class__.__doc__)
        assert_true(Login().login())
        restRaiseAppAlarm()
        app = ApMgmGlobals.getAppliance()
        tree = DynaTree()
        tree.select(tree.el['link tree_root'])

    def test_alarmsHistoryAck(self):
        self.report = AlarmTab()
        menu = Menu()

        self.step.genStep("Generate some alarms from appliance and gms")
        restRaiseAppAlarm('262166')
        menu.open(self.report.menu_nav[0],self.report.menu_nav[1])
        self.report.be.button(ui_name=self.report.el['button def_active']).click(2)
        self.report.be.button(ui_name=self.report.el['button def_select_all']).click(3)
        self.report.be.button(ui_name=self.report.el['button def_clear']).click(3)
        time.sleep(30)
        self.report.be.button(ui_name=self.report.el['button def_history']).click(2)

        self.step.genStep("Verify the UI data equals to rest data")
        gms_ui = self.report.tb.data()
        appliance_id_list = [x['id'] for x in getGmsRestSession(GmsRestURL.APPLIANCE)]
        post_data = {
                      "ids":appliance_id_list
        }
        app_rest = self.report.parseGMSalarmsHistoryRest(postGmsRestSession(GmsRestURL.APPLIANCE_ALARM,post_data),'app')
        gms_rest = self.report.parseGMSalarmsHistoryRest(getGmsRestSession(GmsRestURL.ALARM_GMS),'Orchestrator')

        gms_app_rest = sorted(gms_rest)+sorted(app_rest)
        self.step.genStep("gms_rest === %s" %sorted(gms_app_rest))
        self.step.genStep("gms_ui === %s" %sorted(gms_ui))
        assert_true(assertRecordsEqual(sorted(gms_app_rest), sorted(gms_ui)))

    def tearDown(self):
        try:
            restClearAppAlarm('262166')
            restClearAppAlarm()
            Logout().logout()
        except Exception as e:
            self.step.genWarning("Exception: %s" % e)
        finally:
            Sel().quit()
