import pytest
from api.common.gms_dependency import *

pytestmark = [
    pytest.mark.gms,
    pytest.mark.gms_monitoring,
    pytest.mark.alarms,
    pytest.mark.test_alarms_different_appliance
]
class TestAlarmsDifferentAppliance(unittest.TestCase):
    """
    sel-1119:Verify select different appliances, the UI will show different data
    author:llei
    """
    def setUp(self):
        self.step = StepGenerator(self.__class__.__doc__)
        assert_true(Login().login())
        self.tree = DynaTree()

    def test_alarmsDifferentAppliance(self):
        self.report = AlarmTab()
        menu = Menu()
        self.step.genStep("Open Alarm tab")
        menu.open(self.report.menu_nav[0],self.report.menu_nav[1])
        self.report.be.button(ui_name=self.report.el['button def_active']).click(2)

        self.step.genStep("Generate some alarms from appliance and gms")
         # Generate critical appliance alarms via Rest
        restRaiseAppAlarm('262166')
        restRaiseAppAlarm('262157', other_app='yes')
        restRaiseAppAlarm('262158')

        time.sleep(30)
        # Insert a gms alarm with "IS_CLEARABLE" as false(0)
        assert_true(addGmsAlarm({'SEVERITY':'1','CLEARABLE':'1'}))
        assert_true(addGmsAlarm({'SEVERITY':'2','CLEARABLE':'1'}))
        assert_true(addGmsAlarm({'SEVERITY':'3','CLEARABLE':'1'}))
        assert_true(addGmsAlarm({'SEVERITY':'4','CLEARABLE':'1'}))

        self.step.genStep("Click the button refresh")
        self.report.be.button(ui_name=self.report.el['button def_refresh']).click()

        self.step.genStep(" Verity the UI data just include GMS alarms data,the UI data equals to GMS rest data")
        gms_ui = self.report.tb.data(columns = [self.report.el['table his_host_name']])
        self.step.genInfo("gms_ui====%s"%gms_ui)
        assert_true(['Orchestrator'] in gms_ui)

        this_app = ApMgmGlobals.getAppliance()
        other_app = ApMgmGlobals.getOtherAppliance()
        this_app_ip = this_app['mgmt_addr']
        this_app_name = this_app['name'].upper()
        this_app_node = this_app_ip + ' (' + this_app_name + ')'
        other_app_ip = other_app['mgmt_addr']
        other_app_name = other_app['name'].upper()
        other_app_node = other_app_ip + ' (' + other_app_name + ')'

        self.step.genStep("Generate one alarm for one appliance, select this appliance")
        restRaiseAppAlarm()
        self.tree.select(this_app_node)
        self.step.genStep("Verify the UI data include this appliance data and GMS data.The UI data equals to GMS rest data and this appliance rest data.")
        gms_ui = self.report.tb.data(columns = [self.report.el['table his_host_name']])
        self.step.genInfo("gms_ui====%s"%gms_ui)
        assert_true(['Orchestrator'] in gms_ui)
        assert_true([this_app_name] in gms_ui)

        self.step.genStep("Generate one alarm for one appliance, select this appliance")
        restRaiseAppAlarm(alarm='262199', other_app='yes')
        time.sleep(30)
        self.tree.disselect(this_app_node)
        self.tree.select(other_app_node)
        self.step.genStep("Verify the UI data include this appliance data and GMS data.The UI data equals to GMS rest data and this appliance rest data.")
        gms_ui = self.report.tb.data(columns = [self.report.el['table his_host_name']])
        self.step.genInfo("gms_ui====%s"%gms_ui)
        assert_true(['Orchestrator'] in gms_ui)
        assert_true([other_app_name] in gms_ui)

        self.step.genStep("Generate some alarms for two appliance, select two appliances")

        self.tree.select(self.tree.el['link tree_root'])
        self.step.genStep("Verify the UI data include two appliances data and GMS data.The UI data equals to GMS rest data and two appliances rest data.")
        gms_ui = self.report.tb.data(columns = [self.report.el['table his_host_name']])
        self.step.genInfo("gms_ui====%s"%gms_ui)
        assert_true(['Orchestrator'] in gms_ui)
        assert_true([this_app_name] in gms_ui)
        assert_true([other_app_name] in gms_ui)

    def tearDown(self):
        try:
            restClearAppAlarm('262166')
            restClearAppAlarm('262157', other_app='yes')
            restClearAppAlarm('262158')
            restClearAppAlarm(alarm='262199', other_app='yes')
            delGmsAlarm()
            Logout().logout()
        except Exception as e:
            self.step.genWarning("Exception: %s" % e)
        finally:
            Sel().quit()
