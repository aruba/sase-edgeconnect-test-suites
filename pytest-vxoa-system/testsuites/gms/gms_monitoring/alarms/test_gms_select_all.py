import pytest
from api.common.gms_dependency import *

pytestmark = [
    pytest.mark.gms,
    pytest.mark.gms_monitoring,
    pytest.mark.alarms,
    pytest.mark.test_gms_select_all,
    pytest.mark.skip()
]
class TestAlarmGmsSelectALL(unittest.TestCase):
    """
    Verify that GMS Alarms can be selected and Deselected when we click on "Select All" and "Deselect All" buttons
    author:rwei
    """
    def setUp(self):
        self.step = StepGenerator(self.__class__.__doc__)
        assert_true(Login().login())
        assert_true(addGmsAlarm())

    def test_alarmGmsSelectALL(self):
        report = AlarmTab()
        menu = Menu()
        menu.open(report.menu_nav[0],report.menu_nav[1])
        tabnav = TabNav()
        tabnav.switch(report.menu_nav[1])
        report.be.button(ui_name=report.el['button gms']).click(1)
        self.step.genStep("Verify all rows are disselected before clicking 'Select All'")
        gms_table = report.tb(table=report.be.icon(attr=report.el['icon gms_alarm']).xpath)
        gms_alarms = gms_table.data()
        for n in range(len(gms_alarms)):
            assert_false(gms_table.select(row=n+1, column=1, click=None)['selected'])
        self.step.genStep("Click on 'Select All'")
        report.be.button(ui_name=report.el['button select_all']).click(1)
        self.step.genStep("Verify all rows are selected after clicking 'Select All'")
        for n in range(len(gms_alarms)):
            assert_true(gms_table.select(row=n+1, column=1, click=None)['selected'])
        self.step.genStep("Click on 'Deselect All'")
        report.be.button(ui_name=report.el['button deselect_all']).click(1)
        self.step.genStep("Verify all rows are disselected after clicking 'Deselect All'")
        for n in range(len(gms_alarms)):
            assert_false(gms_table.select(row=n+1, column=1, click=None)['selected'])

    def tearDown(self):
        try:
            delGmsAlarm()
            Logout().logout()
        except Exception as e:
            self.step.genWarning("Exception: %s" % e)
        finally:
            Sel().quit()
