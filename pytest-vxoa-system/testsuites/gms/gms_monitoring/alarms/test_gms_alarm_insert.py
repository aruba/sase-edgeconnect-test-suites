import pytest
from api.common.gms_dependency import *

pytestmark = [
    pytest.mark.gms,
    pytest.mark.gms_monitoring,
    pytest.mark.alarms,
    pytest.mark.test_gms_alarm_insert,
    pytest.mark.skip()
]
class TestGmsAlarmInsert(unittest.TestCase):
    """
    Verify the Alarm displayed in the GMS when we insert records into the database. 
    author: wchen
    """
    def setUp(self):
        self.step = StepGenerator(self.__class__.__doc__)
        self.drive_data = LoadDriveData.getDriveData(os.path.dirname(__file__)+"/drivedata.csv")
        assert_true(Login().login())
        assert_true(addGmsAlarm())
        self.colN2C = self.drive_data["name_gms_columns"]
        
    def test_GmsalarmInsert(self):
        menu = Menu()
        report = AlarmTab()
        menu.open(report.menu_nav[0], report.menu_nav[1])
        tabnav = TabNav()
        tabnav.switch(report.menu_nav[1])
        report.be.button(ui_name=report.el['button gms']).click(1)
        self.step.genStep("Verify GMS alarm table")
        gms_tb = report.tb(table=report.be.icon(attr=report.el['icon gms_alarm']).xpath)
        table_to_verify = gms_tb.data(columns=report.el['table gms_description'])
        self.step.genInfo("Table to verity is %s" % table_to_verify)
        expect_result = selGmsAlarm(col=self.drive_data["name_gms_db_columns"][0], where="CLOSED='0'", other=self.drive_data["query_gmsalarm_other_clause"][0])
        self.step.genInfo("Result expected is %s" % expect_result)
        alarm_dp = self.drive_data["display"]
        self.step.genInfo("expected is %s" % alarm_dp)
        assert_true(alarm_dp in table_to_verify)
        assert_true(alarm_dp in expect_result)
        
    def tearDown(self):
        try:
            delGmsAlarm()
            Logout().logout()
        except Exception as e:
            self.step.genWarning("Exception: %s" % e)
        finally:
            Sel().quit()
