import pytest
from api.common.gms_dependency import *

pytestmark = [
    pytest.mark.gms,
    pytest.mark.gms_monitoring,
    pytest.mark.schedule_run_reports,
    pytest.mark.test_schedule_run_report_data_granularity_save_cancel
]
class TestReportDataGranularitySaveCacnel(unittest.TestCase):
    """
    Verify section 'Data Granularity - Time Range' can be saved and canceled
    author: yizhang
    """
    def setUp(self):
        self.step = StepGenerator(self.__class__.__doc__)
        assert_true(Login().login())
        self.rct = ReportConfTab()
        self.tabnav = TabNav()
        menu = Menu()
        menu.open(self.rct.menu_nav[0], self.rct.menu_nav[1])
        self.rct.waitWaitingDialogInvisiable()
        self.newreport = genRandomChar('alphabet', 8)
        
        self.step.genStep("Create a new report: %s" % self.newreport)
        self.rct.createReport(self.newreport)
        
        self.__setDGCheckboxes(False)
        self.rct.be.button(ui_name=self.rct.el['button def_save']).click(1)
        self.rct.waitWaitingDialogInvisiable()
    
    def __setDGCheckboxes(self, stat):
        self.rct.dailyReport(stat)
        self.rct.hourlyReport(stat)
        self.rct.minuteReport(stat)
        
    def __setDGInputboxes(self, days, hours, minutes):
        self.rct.be.inputbox(ui_name=self.rct.el["inputbox def_days"]).set(days)
        self.rct.be.inputbox(ui_name=self.rct.el["inputbox def_hours"]).set(hours)
        self.rct.be.inputbox(ui_name=self.rct.el["inputbox def_minutes"]).set(minutes)
        
    def __assertions(self, stat):
        eval("assert_%s(self.rct.dailyReport())" % str(stat).lower())
        eval("assert_%s(self.rct.hourlyReport())" % str(stat).lower())
        eval("assert_%s(self.rct.minuteReport())" % str(stat).lower())
        eval("assert_%s(self.rct.be.inputbox(ui_name=self.rct.el['inputbox def_days']).is_enabled())" % str(stat).lower())
        eval("assert_%s(self.rct.be.inputbox(ui_name=self.rct.el['inputbox def_hours']).is_enabled())" % str(stat).lower())
        eval("assert_%s(self.rct.be.inputbox(ui_name=self.rct.el['inputbox def_minutes']).is_enabled())" % str(stat).lower())
        assert_equal(self.rct.be.inputbox(ui_name=self.rct.el["inputbox def_days"]).value, self.days)
        assert_equal(self.rct.be.inputbox(ui_name=self.rct.el["inputbox def_hours"]).value, self.hours)
        assert_equal(self.rct.be.inputbox(ui_name=self.rct.el["inputbox def_minutes"]).value, self.minutes)
    
    def test_reportDataGranularitySaveCancel(self):
        self.step.genStep("Make changes to 'Data Granularity - Time Range' section and click 'Save'")
        self.days = str(random.randint(2, 240))
        self.hours = str(random.randint(2, 240))
        self.minutes = str(random.randint(2, 240))
        self.__setDGCheckboxes(True)
        self.__setDGInputboxes(self.days, self.hours, self.minutes)
        self.rct.be.button(ui_name=self.rct.el['button def_save']).click()
        #assert_true(self.rct.elementSavedMsg(self.rct.el['text save_msg'] % self.newreport))
        Sel().refresh()
        self.tabnav.switch(self.rct.menu_nav[1])
        self.rct.currentReport(self.newreport)
        self.step.genStep("Verify the changes are saved")
        self.__assertions(True)
        
        self.step.genStep("Restore the changes and click 'Save'")
        self.__setDGCheckboxes(False)
        self.rct.be.button(ui_name=self.rct.el['button def_save']).click()
        #assert_true(self.rct.elementSavedMsg(self.rct.el['text save_msg'] % self.newreport))
        Sel().refresh()
        self.tabnav.switch(self.rct.menu_nav[1])
        self.rct.currentReport(self.newreport)
        self.step.genStep("Verify the changes are saved")
        self.__assertions(False)
        
        self.step.genStep("Make changes to 'Data Granularity - Time Range' section and click 'Cancel'")
        self.__setDGCheckboxes(True)
        self.__setDGInputboxes(random.randint(1, 240), random.randint(1, 240), random.randint(1, 240))
        self.rct.be.button(ui_name=self.rct.el['button def_cancel']).click()
        self.step.genStep("Verify the changes are restored")
        self.__assertions(False)
        
    def tearDown(self):
        try:
            self.step.genStep("Delete the report")
            self.rct.deleteReports()
            Logout().logout()
        except Exception as e:
            self.step.genWarning("Exception: %s" % e)
        finally:
            Sel().quit()
