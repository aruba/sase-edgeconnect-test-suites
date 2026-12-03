import pytest
from api.common.gms_dependency import *

pytestmark = [
    pytest.mark.gms,
    pytest.mark.gms_monitoring,
    pytest.mark.alarms,
    pytest.mark.test_alarms_button_status
]
class TestAlarmsClear(unittest.TestCase):
    """
    sel-1117:Verify the status of 'select all' 'Ack' 'Unack' 'Clear'
    author:llei
    """
    def setUp(self):
        self.step = StepGenerator(self.__class__.__doc__)
        self.drive_data = LoadDriveData.getDriveData(os.path.dirname(__file__)+"/drivedata.csv")
        assert_true(Login().login())
        self.report = AlarmTab()
        menu = Menu()
        menu.open(self.report.menu_nav[0], self.report.menu_nav[1])
        self.tree = DynaTree()
        self.tree.select(self.tree.el['link tree_root'])

    def test_alarmButtonStatus(self):
        self.step.genStep("Open Alarm tab")
        self.report.be.button(ui_name=self.report.el['button def_active']).click(2)

        btn_ack = self.report.be.button(ui_name=self.report.el['button def_ack'])
        btn_unack = self.report.be.button(ui_name=self.report.el['button def_unack'])
        btn_clear = self.report.be.button(ui_name=self.report.el['button def_clear'])

        self.step.genStep("Verify these buttons status")
        assert_true( self.report.be.button(ui_name=self.report.el['button def_select_all']).is_enabled())
        assert_false(btn_ack.is_enabled())
        assert_false(btn_unack.is_enabled())
        assert_false(btn_clear.is_enabled())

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
        self.report.be.button(ui_name=self.report.el['button def_refresh']).click(3)

        self.step.genStep("Click the button select all, verify these buttons status")
        self.report.be.button(ui_name=self.report.el['button def_select_all']).click(3)
        assert_true(self.report.be.button(ui_name=self.report.el['button deselect_all']).is_enabled())
        assert_true(btn_ack.is_enabled())
        assert_false(btn_unack.is_enabled())
        assert_true(btn_clear.is_enabled())

        self.step.genStep("Click the button ack, verify these buttons status")
        btn_ack.click(2)
        assert_true( self.report.be.button(ui_name=self.report.el['button deselect_all']).is_enabled())
        assert_false(btn_ack.is_enabled())
        assert_true(btn_unack.is_enabled())
        assert_true(btn_clear.is_enabled())

        self.step.genStep("Click the button unack, verify these buttons status")
        btn_unack.click(2)
        assert_true( self.report.be.button(ui_name=self.report.el['button deselect_all']).is_enabled())
        assert_true(btn_ack.is_enabled())
        assert_false(btn_unack.is_enabled())
        assert_true(btn_clear.is_enabled())

        self.step.genStep("Click the button Deselect All, verify these buttons status")
        self.report.be.button(ui_name=self.report.el['button deselect_all']).click(2)
        assert_true( self.report.be.button(ui_name=self.report.el['button def_select_all']).is_enabled())
        assert_false(btn_ack.is_enabled())
        assert_false(btn_unack.is_enabled())
        assert_false(btn_clear.is_enabled())

        self.step.genStep("Verify the clearable is true, select this data, clear button is enabled")
        self.tree.select(self.tree.el['link tree_root'])
        gms_clear_rest = self.report.parseGMSalarmsActiveRest(getGmsRestSession(GmsRestURL.ALARM_GMS),"clearable")

        this_app = ApMgmGlobals.getAppliance()
        other_app = ApMgmGlobals.getOtherAppliance()
        this_app_name = this_app['name'].upper()
        other_app_name = other_app['name'].upper()

        app2_clear_rest = self.report.parseApplianceAlarmsActiveRest(applianceGet(RestURL.ALARM, 'no'),this_app_name,"clearable",'active')
        app1_clear_rest = self.report.parseApplianceAlarmsActiveRest(applianceGet(RestURL.ALARM, 'yes'),other_app_name,"clearable",'active')
        app_gms_clear_rest = gms_clear_rest + app2_clear_rest + app1_clear_rest

        gms_tb = self.report.tb(table=self.report.be.icon(attr=self.report.el['icon gms_alarm']).xpath)
        app_gms_ui = self.report.tb.data()
        len_app_gms_ui= len(self.report.tb.data())
        self.step.genInfo("len_app_gms_ui===%s" %len_app_gms_ui)
        self.step.genInfo("app_gms_ui===%s" %app_gms_ui)
        for row_num in range(1,len_app_gms_ui):
            gms_tb.select(row=row_num,column=1)
            self.step.genInfo("app_gms_ui[row_num]===%s" %app_gms_ui[row_num])
            self.step.genInfo("app_gms_clear_rest===%s" %app_gms_clear_rest)
            if app_gms_ui[row_num-1] in app_gms_clear_rest:
                self.step.genStep("If the clearable is true in rest data, verify the 'Clear' button is enabled")
                assert_true(btn_clear.is_enabled())
            else:
                self.step.genStep("If the clearable is false in rest data, verify the 'Clear' button is disabled")
                assert_false(btn_clear.is_enabled())

        self.step.genStep("Click the button clear, verify these buttons status")
        self.report.be.button(ui_name=self.report.el['button def_select_all']).click(3)
        btn_clear.click(3)
        assert_true( self.report.be.button(ui_name=self.report.el['button deselect_all']).is_enabled())
        assert_true(btn_ack.is_enabled())
        assert_false(btn_unack.is_enabled())
        assert_false(btn_clear.is_enabled())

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
