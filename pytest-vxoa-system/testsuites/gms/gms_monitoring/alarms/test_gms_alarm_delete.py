import pytest
from api.common.gms_dependency import *

pytestmark = [
    pytest.mark.gms,
    pytest.mark.gms_monitoring,
    pytest.mark.alarms,
    pytest.mark.test_gms_alarm_delete,
    pytest.mark.skip()
]
class TestGmsAlarmDelete(unittest.TestCase):
    """
    Verify that Alarm is not displayed in the GMS when we delete records from database.
    author: bdong
    """
    def setUp(self):
        self.step = StepGenerator(self.__class__.__doc__)
        self.drive_data = LoadDriveData.getDriveData(os.path.dirname(__file__)+"/drivedata.csv")
        self.colN2C = self.drive_data["name_gms_columns"] # Columes Need to Check to verify the details displayed.
        self.dbcolN2C = self.drive_data["name_gms_db_columns"][0] # Database columns Need to Check.
        self.other = self.drive_data["query_gmsalarm_other_clause"][0]
        assert_true(Login().login())
                
    def test_gmsAlarmDelete(self):
        self.step.genStep("Insert a record before deleting.")
        assert_true(addGmsAlarm())
        atr = AlarmTab()
        menu = Menu()
        menu.open(atr.menu_nav[0], atr.menu_nav[1])
        tabnav = TabNav()
        tabnav.switch(atr.menu_nav[1])
        atr.be.button(ui_name=atr.el['button gms']).click(1)
        atr.be.button(ui_name=atr.el['button update']).click(1)
        table_to_verify = selColumns(atr.tb.data(), self.colN2C)
        self.step.genInfo("Table to verity is %s" % table_to_verify)
        expect_result = selGmsAlarm(self.dbcolN2C, "CLOSED='0'", self.other)
        for i in range(len(expect_result)):
            expect_result[i][0] = expect_result[i][0].replace('\n', '')
        self.step.genInfo("Result expected is %s" % expect_result)
        assert_true(assertRecordsEqual([r[0].replace(' ', '') for r in expect_result], [r[0].replace(' ', '') for r in table_to_verify]))
        
        self.step.genStep("Delete a record from DB by CLI.")
        assert_true(delGmsAlarm())
        
        self.step.genStep("Click 'Update' button")
        atr.be.button(ui_name=atr.el['button update']).click(1)
        
        self.step.genStep("Get all the records that web page displayed.")
        table_to_verify = selColumns(atr.tb.data(), self.colN2C)
        self.step.genInfo("The records web page displayed are %s" % table_to_verify)
        self.step.genStep("Get all records stored in DB.")
        expect_result = selGmsAlarm(self.dbcolN2C, "CLOSED='0'", self.other)
        for i in range(len(expect_result)):
            expect_result[i][0] = expect_result[i][0].replace('\n', '')
        self.step.genInfo("The records stored in DB are %s" % expect_result)
        self.step.genStep("Verify the two sets of records are equal.")
        assert_true(assertRecordsEqual([r[0].replace(' ', '') for r in expect_result], [r[0].replace(' ', '') for r in table_to_verify]))

    def tearDown(self):
        try:
            Logout().logout()
        except Exception as e:
            self.step.genWarning("Exception: %s" % e)
        finally:
            Sel().quit()
