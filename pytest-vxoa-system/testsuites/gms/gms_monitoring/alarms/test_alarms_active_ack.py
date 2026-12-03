import pytest
from api.common.gms_dependency import *

pytestmark = [
    pytest.mark.gms,
    pytest.mark.gms_monitoring,
    pytest.mark.alarms,
    pytest.mark.test_alarms_active_ack
]
class TestAlarmsActiveAck(unittest.TestCase):
    """
    sel-1109:Verify that "Select All", "Ack", "UnAck" buttons work well for Active table
    author:llei
    """
    def setUp(self):
        self.step = StepGenerator(self.__class__.__doc__)
        assert_true(Login().login())
        restRaiseAppAlarm()
        app = ApMgmGlobals.getAppliance()
        tree = DynaTree()
        tree.select(tree.el['link tree_root'])
        
    def __verifyUIRestData(self):
        self.step.genStep("Verify the UI data equals to rest data")
        app_gms_ui = self.report.tb.data()
        gms_rest = self.report.parseGMSalarmsActiveRest(getGmsRestSession(GmsRestURL.ALARM_GMS),None)
        
        this_app = ApMgmGlobals.getAppliance()
        other_app = ApMgmGlobals.getOtherAppliance()
        this_app_name = this_app['name'].upper()
        other_app_name = other_app['name'].upper()
        
        app2_rest = self.report.parseApplianceAlarmsActiveRest(applianceGet(RestURL.ALARM, 'no'),this_app_name,None,'active')
        app1_rest = self.report.parseApplianceAlarmsActiveRest(applianceGet(RestURL.ALARM, 'yes'),other_app_name,None,'active')
        app_gms_rest = gms_rest + app1_rest + app2_rest
        assert_true(assertRecordsEqual(sorted(app_gms_ui), sorted(app_gms_rest)))
        
    
    def __verifySelectedOrNot(self):
        loc = self.report.be.icon(attr=self.report.el['icon table']).loc
        div_table = loc.find_element_by_xpath('./div/div/div')
        self.div_class = div_table.get_attribute('class')
        
    def test_alarmActiveAck(self):
        self.report = AlarmTab()
        menu = Menu()
        self.step.genStep("Open Alarm tab")
        menu.open(self.report.menu_nav[0],self.report.menu_nav[1])
        self.report.be.button(ui_name=self.report.el['button def_active']).click(2)
        
        app_alarms = self.report.tb.data()
        self.step.genStep("Select the first unacknowledged row")
        row_num = list(map(list, list(zip(*app_alarms))))[6].index(False)
        row_data = app_alarms[row_num]
        self.report.tb.select(row=row_num+1)
        
        self.step.genStep("Verify alarm can be acknowledged, and the UI data equals to rest data.")
        self.report.be.button(ui_name=self.report.el['button def_unack']).click(3)
        self.__verifyUIRestData()
        
        self.step.genStep("Verify alarm can be unacknowledged, and the UI data equals to rest data.")
        self.report.be.button(ui_name=self.report.el['button def_unack']).click(3)
        self.__verifyUIRestData()
        
        self.step.genStep("Click the button 'Select All', and then click the button 'Ack', verify all of cases has been acked, and the UI data equals to rest data.")
        self.report.be.button(ui_name=self.report.el['button def_select_all']).click(3)
        self. __verifySelectedOrNot()
        assert_true('selected' in self.div_class)
        self.report.be.button(ui_name=self.report.el['button def_ack']).click(3)
        self.__verifyUIRestData()

        self.step.genStep("Click the button 'unAck', verify all of cases has been unacked, and the UI data equals to rest data.")
        self.report.be.button(ui_name=self.report.el['button def_unack']).click(3)
        self.__verifyUIRestData()
        
        self.step.genStep("Click the button 'Deselect All', verify all of cases don't select")
        self.report.be.button(ui_name=self.report.el['button deselect_all']).click()
        self. __verifySelectedOrNot()
        assert_true('selected' not in self.div_class)
         
    def tearDown(self):
        try:
            restClearAppAlarm()
            Logout().logout()
        except Exception as e:
            self.step.genWarning("Exception: %s" % e)
        finally:
            Sel().quit()
