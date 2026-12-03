import pytest
from api.common.gms_dependency import *

pytestmark = [
    pytest.mark.gms,
    pytest.mark.gms_monitoring,
    pytest.mark.alarms,
    pytest.mark.test_appliance_alarm_ack,
    pytest.mark.skip()
]
class TestAlarmApplianceAck(unittest.TestCase):
    """
    Verify that appliance alarms can be acknowledged and unacknowledged when we click "Ack" and UnAck" buttons
    author:rwei
    """
    def setUp(self):
        self.step = StepGenerator(self.__class__.__doc__)
        assert_true(Login().login())
        restRaiseAppAlarm()
        app = ApMgmGlobals.getAppliance()
        tree = DynaTree()
        tree.select("%s (%s)" % (app['mgmt_addr'], app['name'].upper()))

    def test_alarmApplianceAck(self):
        report = AlarmTab()
        menu = Menu()
        self.step.genStep("Open Alarm tab")
        menu.open(report.menu_nav[0],report.menu_nav[1])
        app_table = report.tb(table=report.be.icon(attr=report.el['icon app_alarm']).xpath)
        app_alarms = app_table.data()
        self.step.genStep("Select the first unacknowledged row")
        row_num = list(map(list, list(zip(*app_alarms))))[6].index(False)
        row_data = app_alarms[row_num]
        app_table.select(row=row_num+1)
        self.step.genStep("Verify alarm can be acknowledged")
        report.be.button(ui_name=report.el['button ack']).click(3)
        app_alarms = app_table.data()
        assert_true([row_data[0],row_data[1],row_data[2],row_data[3],row_data[4],row_data[5], True] in app_alarms)
        self.step.genStep("Verify alarm can be unacknowledged")
        report.be.button(ui_name=report.el['button unack']).click(3)
        app_alarms = app_table.data()
        assert_true(row_data in app_alarms)

    def tearDown(self):
        try:
            restClearAppAlarm()
            Logout().logout()
        except Exception as e:
            self.step.genWarning("Exception: %s" % e)
        finally:
            Sel().quit()
