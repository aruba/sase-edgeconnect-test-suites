import pytest
from api.common.gms_dependency import *

pytestmark = [
    pytest.mark.gms,
    pytest.mark.gms_monitoring,
    pytest.mark.schedule_run_reports,
    pytest.mark.test_schedule_run_reports_custom_time_range
]
class TestReportCustomTimeRange(unittest.TestCase):
    """
    Verify selecting option 'Run Single Report with Custom Time Range' 
    author: yizhang
    """
    def setUp(self):
        self.step = StepGenerator(self.__class__.__doc__)
        assert_true(Login().login())
        self.rct = ReportConfTab()
        menu = Menu()
        menu.open(self.rct.menu_nav[0], self.rct.menu_nav[1])
        self.rct.waitWaitingDialogInvisiable()
        
    def test_reportCustomTimeRange(self):
        self.newreport = genRandomChar('alphabet', 8)
        self.rct.createReport(self.newreport)
        time.sleep(5)
        self.step.genStep("Select checkboxes 'Daily Report', 'Hourly Report', 'Minute Report'")
        self.rct.dailyReport(True)
        self.rct.hourlyReport(True)
        self.rct.minuteReport(True)
        
        self.step.genStep("Select option 'Run Single Report with Custom Time Range'")
        self.rct.be.radiobutton(ui_name=self.rct.el["radiobutton def_custom_time_range"]).set(True)
        
        self.step.genStep("Verify the elements' status(disabled/enabled)")
        assert_false(self.rct.be.button(ui_name=self.rct.el['button def_save']).is_enabled())
        assert_true(self.rct.be.button(ui_name=self.rct.el['button def_cancel']).is_enabled())
        assert_true(self.rct.be.button(ui_name=self.rct.el['button def_run_now']).is_enabled())
        assert_true(self.rct.be.inputbox(ui_name=self.rct.el['inputbox def_custom_start_time']).is_enabled())
        assert_true(self.rct.be.inputbox(ui_name=self.rct.el["inputbox def_custom_end_time"], num=2).is_enabled())
        assert_false(self.rct.be.inputbox(ui_name=self.rct.el["inputbox def_days"]).is_enabled())
        assert_false(self.rct.be.inputbox(ui_name=self.rct.el["inputbox def_hours"]).is_enabled())
        assert_false(self.rct.be.inputbox(ui_name=self.rct.el["inputbox def_minutes"]).is_enabled())
        
        self.step.genStep("Select option 'Run Scheduled Report'")
        self.rct.be.radiobutton(ui_name=self.rct.el["radiobutton def_scheduled_report"]).set(True)
        
        self.step.genStep("Verify the elements' status(disabled/enabled)")
        assert_true(self.rct.be.button(ui_name=self.rct.el['button def_save']).is_enabled())
        assert_true(self.rct.be.button(ui_name=self.rct.el['button def_cancel']).is_enabled())
        assert_false(self.rct.be.button(ui_name=self.rct.el['button def_run_now']).is_enabled())
        assert_false(self.rct.be.inputbox(ui_name=self.rct.el['inputbox def_custom_start_time']).is_enabled())
        assert_false(self.rct.be.inputbox(ui_name=self.rct.el["inputbox def_custom_end_time"], num=2).is_enabled())
        assert_true(self.rct.be.inputbox(ui_name=self.rct.el["inputbox def_days"]).is_enabled())
        assert_true(self.rct.be.inputbox(ui_name=self.rct.el["inputbox def_hours"]).is_enabled())
        assert_true(self.rct.be.inputbox(ui_name=self.rct.el["inputbox def_minutes"]).is_enabled())
        
    def tearDown(self):
        try:
            self.rct.deleteReports()
            Logout().logout()
        except Exception as e:
            self.step.genWarning("Exception: %s" % e)
        finally:
            Sel().quit()
