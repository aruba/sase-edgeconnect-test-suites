import pytest
from api.common.gms_dependency import *
import datetime

pytestmark = [
    pytest.mark.gms,
    pytest.mark.gms_monitoring,
    pytest.mark.schedule_run_reports,
    pytest.mark.test_schedule_run_report_schedule_save_cancel
]
class TestReportScheduleSaveCancel(unittest.TestCase):
    """
    Verify section "Scheduled or Single Report" can be saved and canceled
    author: yizhang
    """
    def setUp(self):
        self.step = StepGenerator(self.__class__.__doc__)
        assert_true(Login().login())
        self.drive_data = LoadDriveData.getDriveData(os.path.dirname(__file__)+"/drivedata.csv")
        self.rct = ReportConfTab()
        menu = Menu()
        menu.open(self.rct.menu_nav[0], self.rct.menu_nav[1])
        self.rct.waitWaitingDialogInvisiable()
        self.newreport = genRandomChar('alphabet', 8)
        self.rct.createReport(self.newreport)
    
    def __initial(self):
        self.save = self.rct.be.button(ui_name=self.rct.el['button def_save'])
        self.cancel = self.rct.be.button(ui_name=self.rct.el['button def_cancel'])
        self.daily = self.rct.be.radiobutton(ui_name=self.rct.el['radiobutton widget_daily_every_day'])
        self.weekday = self.rct.be.radiobutton(ui_name=self.rct.el['radiobutton widget_daily_every_week_day'])
        self.hour = self.rct.be.select(ui_name=self.rct.el['select widget_hour'])
        self.minute = self.rct.be.select(ui_name=self.rct.el['select widget_minute'], num=2)
    
    def __getCurrentValue(self):
        current_value = {}
        current_value['Daily'] = self.daily.value
        current_value['WeekDay'] = self.weekday.value
        current_value['Hour'] = self.hour.value
        current_value['Minute'] = self.minute.value
        return current_value
    
    def __setValues(self):
        options = self.hour.options
        self.hour.set(random.choice(options))
        options = self.hour.options
        self.hour.set(random.choice(options))
        self.step.genStep("Switch Daily or Weekday button")
        random.choice([self.weekday, self.daily]).set()
    
    def test_reportScheduleSaveCancel(self):
        self.step.genStep("Select radiobutton 'Run Scheduled Report'")
        self.rct.be.radiobutton(ui_name=self.rct.el['radiobutton def_scheduled_report']).set(True)
        
        self.step.genStep("Verify 'Start Time' and 'Daily/Weekday' changes can be saved")
        self.rct.be.text(ui_name=self.rct.el['text def_edit']).click(2)
        self.step.genStep("Input At hour and minute with random values.")
        self.__initial()
        self.__setValues()
        changed_value = self.__getCurrentValue()
        self.rct.be.button(ui_name=self.rct.el['button ok'], section='Schedule').click(1)
        assert_true(self.save.is_enabled())#Save
        assert_true(self.cancel.is_enabled())#Cancel
        self.step.genStep("Click 'Save' button and refresh the page")
        self.save.click()#Save
        Sel().refresh()
        self.rct.currentReport(self.newreport)
        self.rct.be.text(ui_name=self.rct.el['text def_edit']).click(2)
        self.__initial()
        assert_false(self.save.is_enabled())#Save
        assert_false(self.cancel.is_enabled())#Cancel
        self.step.genStep("Verify the changes are saved")
        current_value = self.__getCurrentValue()
        self.rct.be.button(ui_name=self.rct.el['button ok'], section='Schedule').click(1)
        self.step.genInfo("Current value: %s, Expected value: %s" % (current_value, changed_value))
        assert_equal(current_value, changed_value)

        self.step.genStep("Verify 'Start Time' and 'Daily/Weekday' changes can be canceled")
        self.rct.be.text(ui_name=self.rct.el['text def_edit']).click(2)
        self.__initial()
        original_value = self.__getCurrentValue()
        self.__setValues()
        changed_value = self.__getCurrentValue()
        self.rct.be.button(ui_name=self.rct.el['button ok'], section='Schedule').click(1)
        self.step.genInfo("changed_value: %s" % changed_value)
        self.step.genStep("Click 'Cancel' button to restore the value")
        self.cancel.click()#Cancel
        assert_false(self.save.is_enabled())#Save
        assert_false(self.cancel.is_enabled())#Cancel
        self.rct.be.text(ui_name=self.rct.el['text def_edit']).click(2)
        self.__initial()
        current_value = self.__getCurrentValue()
        self.rct.be.button(ui_name=self.rct.el['button ok'], section='Schedule').click(1)
        self.step.genInfo("original_value: %s, current_value: %s" % (original_value, current_value))
        assert_equal(original_value, current_value)
        
    def tearDown(self):
        try:
            self.rct.deleteReports()
            Logout().logout()
        except Exception as e:
            self.step.genWarning("Exception: %s" % e)
        finally:
            Sel().quit()
