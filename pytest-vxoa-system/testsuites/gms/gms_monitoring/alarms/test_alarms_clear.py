import pytest
from api.common.gms_dependency import *

pytestmark = [
    pytest.mark.gms,
    pytest.mark.gms_monitoring,
    pytest.mark.alarms,
    pytest.mark.test_alarms_clear
]
class TestAlarmsClear(unittest.TestCase):
    """
    sel-1118:Verify that "Clear" buttons work well for Active table
    author:llei
    """
    def setUp(self):
        self.step = StepGenerator(self.__class__.__doc__)
        self.drive_data = LoadDriveData.getDriveData(os.path.dirname(__file__)+"/drivedata.csv")
        assert_true(Login().login())
        self.report = AlarmTab()
        menu = Menu()
        menu.open(self.report.menu_nav[0], self.report.menu_nav[1])
        tree = DynaTree()
        tree.select(tree.el['link tree_root'])

    def test_alarmClearButton(self):
        self.step.genStep("Open Alarm tab")
        self.report.be.button(ui_name=self.report.el['button def_active']).click(2)

        self.step.genStep("Generate some alarms from appliance and gms")
         # Generate critical appliance alarms via Rest
        restRaiseAppAlarm('262166')
        restRaiseAppAlarm('262157')
        restRaiseAppAlarm('262158')
        time.sleep(3)
        # Insert a gms alarm with "IS_CLEARABLE" as false(0)
        assert_true(addGmsAlarm({'SEVERITY':'1','CLEARABLE':'1'}))
        assert_true(addGmsAlarm({'SEVERITY':'2','CLEARABLE':'1'}))
        assert_true(addGmsAlarm({'SEVERITY':'3','CLEARABLE':'1'}))
        assert_true(addGmsAlarm({'SEVERITY':'4','CLEARABLE':'1'}))

        self.step.genStep("Click the button refresh")
        self.report.be.button(ui_name=self.report.el['button def_refresh']).click()
        data_ui_before = self.report.tb.data()

        self.step.genStep("Get the clearable rest data from gms and appliances")
        gms_rest_clear = self.report.parseGMSalarmsActiveRest(getGmsRestSession(GmsRestURL.ALARM_GMS),'Clear')

        this_app = ApMgmGlobals.getAppliance()
        other_app = ApMgmGlobals.getOtherAppliance()
        this_app_name = this_app['name'].upper()
        other_app_name = other_app['name'].upper()

        app2_rest_clear = self.report.parseApplianceAlarmsActiveRest(applianceGet(RestURL.ALARM, 'no'),this_app_name,'clearable','active')
        app1_rest_clear = self.report.parseApplianceAlarmsActiveRest(applianceGet(RestURL.ALARM, 'yes'),other_app_name,'clearable','active')
        app_gms_rest_clear = gms_rest_clear + app2_rest_clear + app1_rest_clear
        self.step.genInfo("app_gms_rest_clear === %s" %app_gms_rest_clear)

        self.step.genStep("Click the button Clear")
        self.report.be.button(ui_name=self.report.el['button def_select_all']).click(3)
        self.report.be.button(ui_name=self.report.el['button def_clear']).click(3)

        self.step.genStep("Verify clear data has been cleared")
        time.sleep(5)
        data_ui_after = self.report.tb.data()
        self.step.genInfo("data_ui_before === %s" %data_ui_before)
        self.step.genInfo("data_ui_after === %s" %data_ui_after)
        self.step.genInfo("app_gms_rest_clear === %s" %app_gms_rest_clear)
        assert_true(assertDeleted(data_ui_before, data_ui_after,app_gms_rest_clear))

        
    def tearDown(self):
        try:
            restClearAppAlarm('262166')
            restClearAppAlarm('262157')
            restClearAppAlarm('262158')
            delGmsAlarm()
            Logout().logout()
        except Exception as e:
            self.step.genWarning("Exception: %s" % e)
        finally:
            Sel().quit()
