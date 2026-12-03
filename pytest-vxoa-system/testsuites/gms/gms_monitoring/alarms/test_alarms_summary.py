import pytest
from api.common.gms_dependency import *

pytestmark = [
    pytest.mark.gms,
    pytest.mark.gms_monitoring,
    pytest.mark.alarms,
    pytest.mark.test_alarms_summary,
    pytest.mark.skip()
]
class TestAlarmsSummary(unittest.TestCase):
    """
    sel-1115:Verify count(critical),count(Major),count(Minor),count(Warning)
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


    def test_alarmsSummary(self):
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

        self.step.genStep("Get the summary rest data from gms and appliances")
        sum_rest = getGmsRestSession(GmsRestURL.ALAEM_SUMMARY)
        self.step.genInfo("sum_rest===%s"%sum_rest)
        #={u'numOfMajorAlarms': 6, u'numOfCriticalAlarms': 4, u'numOfMinorAlarms': 2, u'numOfWarningAlarms': 4}

        self.step.genStep("Get the summary data from UI")
        data_ui = self.report.tb.data(columns = [self.report.el['table act_severity']])
        self.step.genInfo("data_ui===%s"%data_ui)
        sum_min_ui = data_ui.count(['Minor'])
        sum_maj_ui = data_ui.count(['Major'])
        sum_war_ui = data_ui.count(['Warning'])
        sum_cr_ui = data_ui.count(['Critical'])
        sum_ui = {"numOfMajorAlarms": sum_maj_ui, 'numOfCriticalAlarms': sum_cr_ui, 'numOfMinorAlarms': sum_min_ui, 'numOfWarningAlarms': sum_war_ui}

        self.step.genStep("Verify SUM(UI) = SUM(Rest) for every severity")
        assert_equal(sum_rest,sum_ui)

        self.step.genStep("Get the summary data from Menu")
        sel = Sel()
        sel.refresh()
        time.sleep(3)
        sum_maj_menu = int(self.report.be.icon(attr=self.report.el['icon alarm_maj']).text.split(" ")[0])
        sum_cr_menu = int(self.report.be.icon(attr=self.report.el['icon alarm_cri']).text.split(" ")[0])
        sum_min_menu = int(self.report.be.icon(attr=self.report.el['icon alarm_min']).text.split(" ")[0])
        sum_war_menu = int(self.report.be.icon(attr=self.report.el['icon alarm_war']).text.split(" ")[0])

        sum_menu = {"numOfMajorAlarms": sum_maj_menu, 'numOfCriticalAlarms': sum_cr_ui, 'numOfMinorAlarms': sum_min_menu, 'numOfWarningAlarms': sum_war_menu}

        self.step.genStep("Verify SUM(Menu)=SUM(rest) for every severity")
        assert_equal(sum_rest,sum_menu)
        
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
