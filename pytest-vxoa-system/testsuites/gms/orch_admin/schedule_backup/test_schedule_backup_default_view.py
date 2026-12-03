import pytest
from api.common.gms_dependency import *
from api.common.temp_dependency import *

pytestmark = [
    pytest.mark.gms,
    pytest.mark.gms_orch_admin,
    pytest.mark.schedule_backup,
    pytest.mark.test_schedule_backup_default_view,
    pytest.mark.sanity_test
]
class TestschedulebackupDefaultView(ReportDefaultViewTemp,unittest.TestCase):
    """
    Verify the default view of Schedule Backup 
    author: zzhou
    """
    def init(self):
        self.report = ScheduleBackup()
        self.exp_btn_status = {self.report.el['button def_close']:True}
        
    def before(self):
        self.el_section = self.report.be.icon(attr=self.report.el['icon whole'],ignore_hidden=True).xpath
        self.help_link = False
        self.step.genStep("verify the select elements under schedule backup tab")
        assert_equal(self.drive_data['protocol'],self.report.be.select(ui_name=self.report.el['select def_protocol'],section = self.el_section).options)
        
        assert_true(self.report.be.icon(attr=self.report.el['icon close'],section=self.el_section).is_displayed())
        assert_true(self.report.be.icon(attr=self.report.el['icon close'],section=self.el_section).is_enabled())
            
    def after(self):
        self.report.be.icon(attr=self.report.el['icon close'],section=self.el_section).click(1)

    def test_schedulebackupDefaultView(self):
        self.reportDefaultViewTemp()
        

        
