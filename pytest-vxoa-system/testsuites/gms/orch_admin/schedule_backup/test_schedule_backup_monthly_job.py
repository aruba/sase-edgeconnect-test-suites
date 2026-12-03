import pytest
from api.common.gms_dependency import *
from api.common.temp_dependency import *

pytestmark = [
    pytest.mark.gms,
    pytest.mark.gms_orch_admin,
    pytest.mark.schedule_backup,
    pytest.mark.testScheduleBackupMonthlyJob
]
class TestschedulebackupMonthlyJob(ScheduleBackupCreateJobTemp, unittest.TestCase):
    '''
    Sel-1325:Verify a monthly job can work well.
    author: bdong
    '''
    def init(self):
        self.page = ScheduleBackup()
    
    def main_process(self):
        self.setDlgScheduleBackup()
        self.step.genStep('Click button "Add".')
        self.page.be.icon(attr=self.page.el['icon add']).click(1)
        self.page.be.button(ui_name=self.page.el['button monthly']).click()
        sub_dlg = self.page.be.icon(attr=self.page.el['icon whole'], num=2)
        opts_heads = [[self.page.el['radiobutton first_day_month'], 'First day of the month'], 
                        [self.page.el['radiobutton last_day_month'], 'Last day of the month'], 
                        [self.page.el['radiobutton day_x_y_month'],'Day 1 of every 1 month(s)'], 
                        [self.page.el['radiobutton some_weekday_month'],'First Monday of every 1 month(s)']]
        for opt_head in opts_heads:
            self.step.genStep('Set a job on "{}".'.format(opt_head[1]))
            self.page.be.radiobutton(ui_name=opt_head[0]).set(True)
            self.createJobAndVeify(opt_head[1], sub_sec=sub_dlg)
            if opt_head != opts_heads[-1]:
                self.menu.open(self.page.menu_nav[0],self.page.menu_nav[1])
                self.page.be.icon(attr=self.page.el['icon add']).click(1)
                sub_dlg = self.page.be.icon(attr=self.page.el['icon whole'], num=2)
        
    def test_scheduleBackupMonthlyJob(self):
        self.scheduleBackupCreateJobTemp()

