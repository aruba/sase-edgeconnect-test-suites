import pytest
from api.common.gms_dependency import *
from api.common.temp_dependency import *

pytestmark = [
    pytest.mark.gms,
    pytest.mark.gms_orch_admin,
    pytest.mark.schedule_backup,
    pytest.mark.testScheduleBackupYearlyJob
]
class TestschedulebackupYearlyJob(ScheduleBackupCreateJobTemp, unittest.TestCase):
    '''
    Sel-1327:Verify a yearly job can work well.
    author: bdong
    '''
    def init(self):
        self.page = ScheduleBackup()
    
    def main_process(self):
        self.setDlgScheduleBackup()
        self.step.genStep('Click button "Add".')
        self.page.be.icon(attr=self.page.el['icon add']).click(1)
        self.page.be.button(ui_name=self.page.el['button yearly']).click()
        sub_dlg = self.page.be.icon(attr=self.page.el['icon whole'], num=2)
        opts_heads = [[self.page.el['radiobutton every_month_day_year'], 'Every January 1'], 
                        [self.page.el['radiobutton some_weekday_month'], 'First Monday of January'],]
        for opt_head in opts_heads:
            self.step.genStep('Set a job on "{}".'.format(opt_head[1]))
            self.page.be.radiobutton(ui_name=opt_head[0], ignore_hidden=True).set(True)
            self.createJobAndVeify(opt_head[1], sub_sec=sub_dlg)
            if opt_head != opts_heads[-1]:
                self.menu.open(self.page.menu_nav[0],self.page.menu_nav[1])
                self.page.be.icon(attr=self.page.el['icon add']).click(1)
                sub_dlg = self.page.be.icon(attr=self.page.el['icon whole'], num=2)
        
    def test_scheduleBackupYearlyJob(self):
        self.scheduleBackupCreateJobTemp()

