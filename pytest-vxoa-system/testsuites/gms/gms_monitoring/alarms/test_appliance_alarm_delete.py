import pytest
from api.common.gms_dependency import *

pytestmark = [
    pytest.mark.gms,
    pytest.mark.gms_monitoring,
    pytest.mark.alarms,
    pytest.mark.alarmTC_04,
    pytest.mark.skip()
]
class TestAppAlarmDelete(unittest.TestCase):
    """
    Verify that Alarm is not displayed in the GMS when we delete records from database.
    author: bdong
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
        app_ipname = tree.getAppIPName()
        tree.select(self.drive_data["tree_root"][0])
        self.report.tb.table = self.report.be.icon(attr=self.report.el['icon app_table']).xpath
        self.colN2C = self.drive_data["name_columes"] # Columes Need to Check to verify the details displayed.
        self.dbcolN2C = self.drive_data["name_app_db_columns"][0] # Database columns Need to Check.
        
        #Insert a record.
        restRaiseAppAlarm()
        time.sleep(3)
        self.report.be.icon(attr=self.report.be.el['common_element']['icon refresh_btn']).click(1)
        table_to_verify = selColumns(self.report.tb.data(), self.colN2C)
        logging.info("Table to verity is %s" % table_to_verify)
        expect_result = selAppActAlarm(self.dbcolN2C)
        logging.info("Result expected is %s" % expect_result)
        assert_true(assertRecordsEqual(expect_result, table_to_verify))
    
    def test_appAlarmDelete(self):
        self.step.genStep("Delete a record from DB by CLI.")
        restClearAppAlarm()
        
        self.step.genStep("Refresh the web page.")
        time.sleep(3)
        self.report.be.icon(attr=self.report.be.el['common_element']['icon refresh_btn']).click(1)
        
        self.step.genStep("Get all the records that web page displayed.")
        table_to_verify = selColumns(self.report.tb.data(), self.colN2C)
        self.step.genInfo("The records web page displayed are %s" % table_to_verify)
        self.step.genStep("Get all records stored in DB.")
        expect_result = selAppActAlarm(self.dbcolN2C)
        self.step.genInfo("The records stored in DB are %s" % expect_result)
        self.step.genStep("Verify the two sets of records are equal.")
        assert_true(assertRecordsEqual(expect_result, table_to_verify))

    def tearDown(self):
        try:
            Logout().logout()
        except Exception as e:
            self.step.genWarning("Exception: %s" % e)
        finally:
            Sel().quit()

