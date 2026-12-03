import pytest
from api.common.gms_dependency import *

pytestmark = [
    pytest.mark.gms,
    pytest.mark.gms_monitoring,
    pytest.mark.alarms,
    pytest.mark.alarmTC_13,
    pytest.mark.skip()
]
class TestApplianceAlarmClearButton(unittest.TestCase):
    """
    Insert an Alarm with 'IS_CLEARABLE' as false and verify that 'Clear' button is disabled
    author:yizhang
    """
    def setUp(self):
        self.step = StepGenerator(self.__class__.__doc__)
        self.drive_data = LoadDriveData.getDriveData(os.path.dirname(__file__)+"/drivedata.csv")
        assert_true(Login().login())
        self.report = AlarmTab()
        menu = Menu()
        menu.open(self.report.menu_nav[0], self.report.menu_nav[1])
        tabnav = TabNav()
        tabnav.switch(self.report.menu_nav[1])
        tree = DynaTree()
        tree.select(tree.el['link tree_root'])
        # Generate critical appliance alarms via Rest
        restRaiseAppAlarm('262166')
        time.sleep(3)
        self.report.be.button(ui_name=self.report.el['button update']).click(2)
    
    def test_applianceAlarmClearButton(self):
        self.step.genStep("Query for the first critical appliance alarm and select it")
        report = self.report
        app_tb = report.tb(table=report.be.icon(attr=report.el['icon app_alarm']).xpath)
        rows = app_tb.data(columns=report.el['table app_severity'])
        row_num = 1
        for row in rows:
            if row[0] == "Critical":
                break
            else:
                row_num += 1
        app_tb.select(row=row_num)
        self.step.genStep("Verify the 'Clear' button is disabled")
        button_stat = report.be.button(ui_name=report.el['button clear']).is_enabled()
        assert_false(button_stat)
        
    def tearDown(self):
        try:
            restClearAppAlarm('262166')
            Logout().logout()
        except Exception as e:
            self.step.genWarning("Exception: %s" % e)
        finally:
            Sel().quit()
