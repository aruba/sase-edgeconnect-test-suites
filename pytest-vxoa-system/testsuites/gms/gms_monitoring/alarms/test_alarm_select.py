import pytest
from api.common.gms_dependency import *
import session
import time

pytestmark = [
    pytest.mark.gms,
    pytest.mark.gms_monitoring,
    pytest.mark.alarms,
    pytest.mark.test_alarm_select,
    pytest.mark.skip()
]
class TestAlarmSelect(unittest.TestCase):
    """
    Verify the Alarm details displayed in the GMS when we select an Appliance
    author:xjiang
    """
    def setUp(self):
        self.step = StepGenerator(self.__class__.__doc__)
        self.drive_data = LoadDriveData.getDriveData(os.path.dirname(__file__)+"/drivedata.csv")
        assert_true(Login().login())
        self.menu = Menu()
        self.report = AlarmTab()
        self.menu.open(self.report.menu_nav[0], self.report.menu_nav[1])
        self.tree = DynaTree()
        self.sps = GmsTestGlobals.getTestbed().SPs()
        self.appliance_1 = self.sps[0]["mgmt_addr"] + " (" + self.sps[0]["name"].upper() + ")"
        self.appliance_2 = self.sps[1]["mgmt_addr"] + " (" + self.sps[1]["name"].upper() + ")"

    def test_alarmSelectAppliances(self):
        el = self.report.el
        self.step.genStep("Generate alarm via Cli to make sure there are alarms")
        addAppAlarm(self.sps[0]["mgmt_addr"])

        self.step.genStep("Select one appliance and get alarms report")
        self.tree.select(self.appliance_1)
        app_tb = self.report.tb(table=self.report.be.icon(attr=self.report.el['icon app_alarm']).xpath)
        time.sleep(5)
        report_app1 = app_tb.data()
        report_app1_slice = app_tb.data(columns = [el['table app_host_name'], el['table app_description']])
        
        self.step.genStep("Query alarms records from database")
        col = self.drive_data["name_app_db_columns"][0]
        where_app1 = "appliancealarm.CLOSED='0' AND ne.NEID='" + self.sps[0]["mgmt_addr"] + "'"
        dbalarms_app1 = selAppAlarm(col=col, where=where_app1)
        
        self.step.genStep("Verify alarms of selected appliance shown are equal to results from DB")
        assert_true(assertRecordsEqual(report_app1_slice,dbalarms_app1)) 

        self.step.genStep("Select second appliance and get alarms records of both appliances")
        self.tree.select(self.appliance_2)
        time.sleep(5)
        report_app1app2_slice = app_tb.data(columns = [el['table app_host_name'], el['table app_description']])

        self.step.genStep("Query alarms records from database")
        where_app2 = "appliancealarm.CLOSED='0' AND ne.NEID='" + self.sps[1]["mgmt_addr"] + "'"
        dbalarms_app2 = selAppAlarm(col=col, where=where_app2)
        dbalarms_app1.extend(dbalarms_app2)

        self.step.genStep("Verify alarms of both appliances shown are equal to results from DB")
        assert_true(assertRecordsEqual(report_app1app2_slice, dbalarms_app1)) 

        self.step.genStep("Disselect second appliance")
        self.tree.disselect(self.appliance_2)
        time.sleep(5)
        report_rest = app_tb.data()

        self.step.genStep("Verify that only alarms of first appliance shown")
        assert_true(assertRecordsEqual(report_rest, report_app1))

    def tearDown(self):
        try:
            delAppAlarm()
            Logout().logout()
        except Exception as e:
            self.step.genWarning("Exception: %s" % e)
        finally:
            Sel().quit()
