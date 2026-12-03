import pytest
from api.common.gms_dependency import *

pytestmark = [
    pytest.mark.gms,
    pytest.mark.gms_monitoring,
    pytest.mark.alarms,
    pytest.mark.test_gms_alarm_ack,
    pytest.mark.skip()
]
class TestAlarmGmsAck(unittest.TestCase):
    """
    Verify that GMS alarms can be acknowledged and unacknowledged when we click "Ack" and UnAck" buttons
    author:rwei
    """
    def setUp(self):
        self.step = StepGenerator(self.__class__.__doc__)
        assert_true(Login().login())
        assert_true(addGmsAlarm())

    def test_alarmGmsAck(self):
        report = AlarmTab()
        menu = Menu()
        menu.open(report.menu_nav[0],report.menu_nav[1])
        tabnav = TabNav()
        tabnav.switch(report.menu_nav[1])
        report.be.button(ui_name=report.el['button gms']).click(1)
        gms_table = report.tb(table=report.be.icon(attr=report.el['icon gms_alarm']).xpath)
        gms_alarms = gms_table.data()
        self.step.genStep("Select the first unacknowledged row")
        row_num = list(map(list, list(zip(*gms_alarms))))[3].index(False)
        row_data = gms_alarms[row_num]
        gms_table.select(row=row_num+1)
        self.step.genStep("Verify alarm can be acknowledged")
        report.be.button(ui_name=report.el['button ack']).click(1)
        gms_alarms = gms_table.data()
        assert_true([row_data[0],row_data[1],row_data[2], True] in gms_alarms)
        self.step.genStep("Verify alarm can be unacknowledged")
        report.be.button(ui_name=report.el['button unack']).click(1)
        gms_alarms = gms_table.data()
        assert_true(row_data in gms_alarms)

    def tearDown(self):
        try:
            delGmsAlarm()
            Logout().logout()
        except Exception as e:
            self.step.genWarning("Exception: %s" % e)
        finally:
            Sel().quit()
