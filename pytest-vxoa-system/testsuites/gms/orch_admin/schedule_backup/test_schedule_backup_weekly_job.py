import pytest
from api.common.gms_dependency import *
from api.common.temp_dependency import *

pytestmark = [
    pytest.mark.gms,
    pytest.mark.gms_orch_admin,
    pytest.mark.schedule_backup,
    pytest.mark.testScheduleBackupWeeklyJob
]
class TestschedulebackupWeeklyJob(ScheduleBackupCreateJobTemp, unittest.TestCase):
    '''
    Sel-1324:Verify a weekly job can work well.
    author: bdong
    '''
    def init(self):
        self.page = ScheduleBackup()
    
    def main_process(self):
        self.setDlgScheduleBackup()
        self.step.genStep('Click button "Add".')
        self.page.be.icon(attr=self.page.el['icon add']).click(1)
        
        self.step.genStep('Verify schedule dialog is popped out.')
        sub_dlg = self.page.be.icon(attr=self.page.el['icon whole'], num=2)
        assert_true(sub_dlg.is_enabled())
        
        self.step.genStep('Set the job on every day in a week.')
        self.page.be.button(ui_name=self.page.el['button weekly']).click()
        for day in ['Monday','Tuesday','Wednesday','Thursday','Friday','Saturday','Sunday']:
            self.page.be.checkbox(ui_name=day).set(True)
        schd_head = 'Every Monday,Tuesday,Wednesday,Thursday,Friday,Saturday,Sunday'
        
        self.createJobAndVeify(schd_head, sub_sec=sub_dlg)
        
        self.step.genStep('Reopen schedule dialog and change the protocol to other one(SCP).')
        self.menu.open(self.page.menu_nav[0],self.page.menu_nav[1])
        self.page.be.select(ui_name=self.page.el['select def_protocol']).set('SCP')
        self.page.be.icon(attr=self.page.el['icon add']).click(1)
        sub_dlg = self.page.be.icon(attr=self.page.el['icon whole'], num=2)
        self.createJobAndVeify(schd_head, sub_sec=sub_dlg)
        
    def test_scheduleBackupWeeklyJob(self):
        self.scheduleBackupCreateJobTemp()

