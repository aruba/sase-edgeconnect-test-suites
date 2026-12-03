import pytest
from api.common.gms_dependency import *

pytestmark = [
    pytest.mark.gms,
    pytest.mark.gms_monitoring,
    pytest.mark.alarms,
    pytest.mark.alarmTC_03,
    pytest.mark.skip()
]
class TestAlarmInsert(unittest.TestCase):
    """
    Verify the Alarm displayed in the GMS when we insert records into the database. 
    author: bdong
    """
    def setUp(self):
        self.step = StepGenerator(self.__class__.__doc__)
        self.drive_data = LoadDriveData.getDriveData(os.path.dirname(__file__)+"/drivedata.csv")
        assert_true(Login().login())
        self.report = AlarmTab()
        menu = Menu()
        menu.open(self.report.menu_nav[0],self.report.menu_nav[1])
        TabNav().switch(self.report.menu_nav[1])
        self.tree = DynaTree()
        self.colN2C = self.drive_data["name_columes"] #columes Need to Check to verify the details displayed.
        self.app_ipname = self.tree.getAppIPName()
        self.app_ip = self.app_ipname[0][0]
        self.appliance_1 = self.app_ipname[0][0] + " (" + self.app_ipname[0][1] + ")"
        
    def test_alarmInsert(self):
        self.step.genStep("Selest the appliance from the node tree.")
        self.tree.select(self.appliance_1)
        
        self.step.genStep("Switch to the alarm tab.")
        TabNav().switch(self.drive_data["table_name"][0])
        self.report.tb.table = self.report.be.icon(attr=self.report.el['icon app_table']).xpath
        
        self.step.genStep("Insert a record into DB by CLI.")
        restRaiseAppAlarm()
        Sel().refresh()
        
        self.step.genStep("Get all the records that web page displayed.")
        table_to_verify = selColumns(self.report.tb.data(), self.colN2C)
        self.step.genInfo("The records web page displayed are %s" % table_to_verify)
        self.step.genStep("Get all records stored in DB.")
        expect_result = selAppAlarm("ne.HOSTNAME,appliancealarm.DESCRIPTION", "ne.NEID='" + self.app_ip + "' and closed=0")
        self.step.genInfo("The records stored in DB are %s" % expect_result)
        self.step.genStep("Verify the two sets of records are equal.")
        assert_true(assertRecordsEqual(expect_result, table_to_verify))
        
    def tearDown(self):
        try:
            restClearAppAlarm()
            Logout().logout()
        except Exception as e:
            self.step.genWarning("Exception: %s" % e)
        finally:
            Sel().quit()
