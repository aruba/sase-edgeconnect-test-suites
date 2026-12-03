import pytest
from api.common.gms_dependency import *

pytestmark = [
    pytest.mark.gms,
    pytest.mark.gms_monitoring,
    pytest.mark.alarms,
    pytest.mark.test_alarms_all_ack
]
class TestAlarmsAllAck(unittest.TestCase):
    """
    sel-1110:Verify that "Select All", "Ack", "UnAck" buttons work well for All table
    author:llei
    """
    def setUp(self):
        self.step = StepGenerator(self.__class__.__doc__)
        assert_true(Login().login())
        #restRaiseAppAlarm()
        app = ApMgmGlobals.getAppliance()
        tree = DynaTree()
        self.report = AlarmTab()
        tree.select(tree.el['link tree_root'])

    def __verifyUIRestData(self):
        self.step.genStep("Verify the UI data equals to rest data")
        app_gms_ui = self.report.tb.data()
        gms_rest = self.report.parseGMSalarmsAllRest(getGmsRestSession(GmsRestURL.ALARM_GMS),'Orchestrator')

        this_app = ApMgmGlobals.getAppliance()
        other_app = ApMgmGlobals.getOtherAppliance()
        this_app_name = this_app['name'].upper()
        other_app_name = other_app['name'].upper()

        app2_active_rest = self.report.parseApplianceAlarmsActiveRest(applianceGet(RestURL.ALARM, 'no'),this_app_name,None,'all')
        app1_active_rest = self.report.parseApplianceAlarmsActiveRest(applianceGet(RestURL.ALARM, 'yes'),other_app_name,None,'all')

        post_data = {
                      "ids": [
                        "0.NE","1.NE"
                      ]
        }
        app_history_rest = self.report.parseGMSalarmsHistoryRest(postGmsRestSession(GmsRestURL.APPLIANCE_ALARM,post_data),'app')

        app_gms_rest = gms_rest + app1_active_rest + app2_active_rest + app_history_rest
        self.step.genInfo("sorted(app_gms_ui)===%s"%sorted(app_gms_ui))
        self.step.genInfo("sorted(app_gms_rest)===%s"%sorted(app_gms_rest))
        assert_true(assertRecordsEqual(sorted(app_gms_ui), sorted(app_gms_rest)))

    def __verifySelected(self):
        loc = self.report.be.icon(attr=self.report.el['icon table']).loc
        self.step.genInfo("loc===%s" % loc)
        app_gms_ui = self.report.tb.data()
        len_ui = len(app_gms_ui)
        self.step.genInfo("len_ui===%s" % len_ui)
        for i in range(2,len_ui):
            self.step.genInfo("i===%s" % i)
            tr = loc.find_element_by_xpath('./div/div[%s]' %i)
            self.step.genInfo("tr===%s" % tr)
            col = tr.find_element_by_xpath('./div[3]')
            col_class = col.get_attribute('class')
            col_text = col.text
            self.step.genInfo("col_text===%s" % col_text)
            if col_text == "":
                assert_true('selected' in col_class)
            else:
                assert_true('selected' not in col_class)

    def __verifyUnSelected(self):
        loc = self.report.be.icon(attr=self.report.el['icon table']).loc
        app_gms_ui = self.report.tb.data()
        len_ui = len(app_gms_ui)+1
        self.step.genInfo("len_ui===%s" % len_ui)
        for i in range(2,len_ui):
            tr = loc.find_element_by_xpath('./div/div[%s]' %i)
            col = tr.find_element_by_xpath('./div[1]')
            col_class = col.get_attribute('class')
            assert_true('selected' not in col_class)

    def test_alarmApplianceAck(self):
        self.report = AlarmTab()
        menu = Menu()
        self.step.genStep("Open Alarm tab")
        menu.open(self.report.menu_nav[0],self.report.menu_nav[1])
        self.report.be.button(ui_name=self.report.el['button def_all']).click(2)
        self.report.be.button(ui_name=self.report.el['button def_refresh']).click()

        self.step.genStep("Click the button 'Select All', and then click the button 'Ack', verify all of cases has been acked, and the UI data equals to rest data.")
        self.report.be.button(ui_name=self.report.el['button def_select_all']).click(3)
        self. __verifySelected()
        self.report.be.button(ui_name=self.report.el['button def_ack']).click(3)
        self.__verifyUIRestData()

        self.step.genStep("Click the button 'unAck', verify all of cases has been unacked, and the UI data equals to rest data.")
        self.report.be.button(ui_name=self.report.el['button def_unack']).click(3)
        self.__verifyUIRestData()

        self.step.genStep("Click the button 'Deselect All', verify all of cases don't select")
        self.report.be.button(ui_name=self.report.el['button deselect_all']).click()
        self. __verifyUnSelected()

    def tearDown(self):
        try:
            #restClearAppAlarm()
            Logout().logout()
        except Exception as e:
            self.step.genWarning("Exception: %s" % e)
        finally:
            Sel().quit()
