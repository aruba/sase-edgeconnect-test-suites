import pytest
from api.common.gms_dependency import *

pytestmark = [
    pytest.mark.gms,
    pytest.mark.gms_monitoring,
    pytest.mark.alarms,
    pytest.mark.TestAlarmApplianceDisplay,
    pytest.mark.skip()
]
class TestAlarmApplianceDisplay(unittest.TestCase):
    """
    Verify the alarms displayed when you click on "Active","History" and "All" tabs.
    author: bdong
    """
    def setUp(self):
        self.step = StepGenerator(self.__class__.__doc__)
        self.drive_data = LoadDriveData.getDriveData(os.path.dirname(__file__)+"/drivedata.csv")
        assert_true(Login().login())
        self.view = self.drive_data["alarm_tab_view"]
        self.select_alarm = self.drive_data["sel_records_from_table"][0] + "appliancealarm where CLOSED=0 and "
        self.select_alarmhistory = self.drive_data["sel_records_from_table"][0] + "appliancealarm where CLOSED=1"
        
    def test_alarmApplianceDisplay(self):
        self.report = AlarmTab()
        menu = Menu()
        menu.open(self.report.menu_nav[0], self.report.menu_nav[1])
        tabnav = TabNav()
        tabnav.switch(self.report.menu_nav[1])
        self.step.genStep("Select all appliances")
        tree = DynaTree()
        tree.select(self.drive_data["tree_root"][0])
        self.step.genStep("Verify the default view is 'Active'.")
        btn_act = self.report.be.button(ui_name=self.view[0])
        assert_true('ui-state-active' in btn_act.loc.get_attribute('class'))
        self.report.tb.table = self.report.be.icon(attr=self.report.el['icon app_table']).xpath
        
        self.step.genStep('Count all kinds of alarm number showed in table.')
        all_recs = self.report.tb.data()
        war_rec = 0
        min_rec = 0
        maj_rec = 0
        cri_rec = 0
        for rec in all_recs:
            if rec[2] == 'Warning':
                war_rec += 1
            elif rec[2] == 'Minor':
                min_rec += 1
            elif rec[2] == 'Major':
                maj_rec += 1
            else:
                cri_rec += 1
                
        self.step.genStep('Count all kinds of alarm number form DB.')
        alarm_num = [doJsonSQL(sel_cmd)[0][0] for sel_cmd in [self.select_alarm+cmd for cmd in ['SEVERITY=4', 'SEVERITY=3', 'SEVERITY=2', 'SEVERITY=1']]]
        
        self.step.genStep('Verify numbers in table and in DB is same.')
        assert_equal([cri_rec, maj_rec, min_rec, war_rec], alarm_num)
        
        self.step.genStep("Get the active alarm summary from web and verify it is right.")
        sum_info = self.report.be.icon(attr=self.report.el['icon app_alarm_sum']).text
        p1 = re.compile('\d+')
        assert_equal(p1.findall(sum_info), [str(j) for j in alarm_num])

        views = self.view[1:]
        for view in views:
            self.step.genStep("Switch to %s view." % view)
            btn_view = self.report.be.button(ui_name=view)
            btn_view.click()
            assert_true('ui-state-active' in btn_view.loc.get_attribute('class'))
            
            self.step.genStep("Get the number of records displayed in web table.")
            records_number = len(self.report.tb.data())
            
            self.step.genStep("Get the total number of records in DB for this view.")
            if view == "History":
                total_number = doJsonSQL(self.select_alarmhistory)[0][0]
                self.step.genInfo("The total number of alarm records in DB is %s." % total_number)
                if total_number > 1000:
                    total_number = 1000
                history_number = total_number
            else:
                total_number = len(all_recs) + history_number
                self.step.genInfo("The total number of all alarm records is %s." % total_number)
            
            self.step.genStep('Verify the two numbers are same.')
            assert_equal(records_number, total_number, "The number isn't equal to the expected one.")
            
    def tearDown(self):
        try:
            Logout().logout()
        except Exception as e:
            self.step.genWarning("Exception: %s" % e)
        finally:
            Sel().quit()

