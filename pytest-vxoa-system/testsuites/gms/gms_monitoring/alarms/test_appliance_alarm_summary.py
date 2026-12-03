import pytest
from api.common.gms_dependency import *

pytestmark = [
    pytest.mark.gms,
    pytest.mark.gms_monitoring,
    pytest.mark.alarms,
    pytest.mark.test_appliance_alarm_summary,
    pytest.mark.skip()
]
class TestAlarmApplianceSummary(unittest.TestCase):
    """
    Insert Alarms in DB annd verify the alarm count in Appliances summary and Total Alarm count on top right cornor
    author:rwei
    """
    def setUp(self):
        self.step = StepGenerator(self.__class__.__doc__)
        self.drive_data = LoadDriveData.getDriveData(os.path.dirname(__file__)+"/drivedata.csv")
        assert_true(Login().login())
        tree = DynaTree()
        app_ipname = tree.getAppIPName()
        self.app1_ip = app_ipname[0][0]
        
    def test_alarmApplianceSummary(self):
        alarm_panel = AlarmPanel()
        report = AlarmTab()
        menu = Menu()
        menu.open(report.menu_nav[0],report.menu_nav[1])
        tabnav = TabNav()
        tabnav.switch(report.menu_nav[1])
        self.step.genStep("Verify the original alarm summary")
        app_alarm_orig = report.applianceAlarmSummary()
        gms_alarm_orig = report.gmsAlarmSummary()
        panel_alarm_orig = alarm_panel.statistic()
        alarm_severity = {"Critical":"4", "Major":"3", "Minor":"2", "Warning":"1"}
        for alarm_svr in list(alarm_severity.keys()):
            sum_alarm_orig = app_alarm_orig[alarm_svr] + gms_alarm_orig[alarm_svr]
            self.step.genInfo("%s Alarm (Panel: %s. Appliance: %s. GMS: %s.)" % (alarm_svr, panel_alarm_orig[alarm_svr], app_alarm_orig[alarm_svr], gms_alarm_orig[alarm_svr]))
            assert_equal(sum_alarm_orig, panel_alarm_orig[alarm_svr])

        app_alarm_expect = app_alarm_orig
        gms_alarm_expect = gms_alarm_orig
        panel_alarm_expect = panel_alarm_orig
        
        for severity in list(alarm_severity.keys()):
            self.step.genStep("Insert %s alarm of appliance into database" % severity)
            assert_true(addAppAlarm(self.app1_ip, {'SEVERITY':alarm_severity[severity]}))
            Sel().refresh()
            time.sleep(10)
            where = "appliancealarm.CLOSED='0' AND appliancealarm.SEVERITY='" + alarm_severity[severity] + "'"
            col = self.drive_data["query_db_count"][0]
            query_result = selAppAlarm(col=col, where=where)
            alarm_num = query_result[0][0]
            app_alarm_expect[severity] += 1
            panel_alarm_expect[severity] += 1
            self.step.genStep("Get alarm summary from web ui")
            app_alarm_verify = report.applianceAlarmSummary()
            gms_alarm_verify = report.gmsAlarmSummary()
            panel_alarm_verify = alarm_panel.statistic()
            self.step.genStep("Verify alarm summary")
            self.step.genInfo("%s alarm number(Database: %s. WebUI: %s.)" % (severity, alarm_num, app_alarm_verify[severity]))
            assert_equal(alarm_num, app_alarm_verify[severity])
            self.step.genInfo("Appliance alarm summary(Expect: %s. WebUI: %s.)" % (app_alarm_expect, app_alarm_verify))
            assert_equal(app_alarm_expect, app_alarm_verify)
            self.step.genInfo("GMS alarm summary(Expect: %s. WebUI: %s.)" % (gms_alarm_expect, gms_alarm_verify))
            assert_equal(gms_alarm_expect, gms_alarm_verify)
            self.step.genInfo("Alarm summary in Panel(Expect: %s. WebUI: %s.)" % (panel_alarm_expect, panel_alarm_verify))
            assert_equal(panel_alarm_expect, panel_alarm_verify)

    def tearDown(self):
        try:
            delAppAlarm()
            Logout().logout()
        except Exception as e:
            self.step.genWarning("Exception: %s" % e)
        finally:
            Sel().quit()
