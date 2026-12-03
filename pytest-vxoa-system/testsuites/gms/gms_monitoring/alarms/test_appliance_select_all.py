import pytest
from api.common.gms_dependency import *

pytestmark = [
    pytest.mark.gms,
    pytest.mark.gms_monitoring,
    pytest.mark.alarms,
    pytest.mark.test_appliance_select_all,
    pytest.mark.skip()
]
class TestAlarmApplianceSelectALL(unittest.TestCase):
    """
    Verify that Appliance Alarms can be selected and Disselected when we click on "Select All" and "Deselect All" buttons
    author:rwei
    """
    def setUp(self):
        self.step = StepGenerator(self.__class__.__doc__)
        assert_true(Login().login())
        
    def test_alarmApplianceSelectALL(self):
        tree = DynaTree()
        app1_ip = tree.getAppIPName()[0][0]
        addAppAlarm(app1_ip)
        self.step.genStep("Select all appliances")
        tree.select(tree.el['link tree_root'])
        report = AlarmTab()
        menu = Menu()
        menu.open(report.menu_nav[0],report.menu_nav[1])
        tabnav = TabNav()
        tabnav.switch(report.menu_nav[1])
        app_table = report.tb(table=report.be.icon(attr=report.el['icon app_alarm']).xpath)
        app_alarms = app_table.data()
        self.step.genStep("Verify all rows are disselected before clicking 'Select All'")
        for n in range(len(app_alarms)):
            assert_false(app_table.select(row=n+1, column=1, click=None)['selected'])
        self.step.genStep("Click on 'Select All'")
        report.be.button(ui_name=report.el['button select_all']).click(1)
        self.step.genStep("Verify all rows are selected after clicking 'Select All'")
        for n in range(len(app_alarms)):
            assert_true(app_table.select(row=n+1, column=1, click=None)['selected'])
        self.step.genStep("Click on 'Deselect All'")
        report.be.button(ui_name=report.el['button deselect_all']).click(1)
        self.step.genStep("Verify all rows are disselected after clicking 'Deselect All'")
        for n in range(len(app_alarms)):
            assert_false(app_table.select(row=n+1, column=1, click=None)['selected'])

    def tearDown(self):
        try:
            delAppAlarm()
            Logout().logout()
        except Exception as e:
            self.step.genWarning("Exception: %s" % e)
        finally:
            Sel().quit()
