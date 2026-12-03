import pytest
from api.common.gms_dependency import *

pytestmark = [
    pytest.mark.gms,
    pytest.mark.gms_orch_admin,
    pytest.mark.schedule_backup,
    pytest.mark.testScheduleBackupCloseDlg
]
class TestschedulebackupCloseDlg(unittest.TestCase):
    '''
    Sel-1328:Verify button close and icon "X" are works well.
    author: bdong
    '''
    
    def setUp(self):
        self.step = StepGenerator(self.__class__.__doc__)
        self.login = Login()
        assert_true(self.login.login())
        
    def test_scheduleBackupCloseDlg(self):
        sob = ScheduleBackup()
        self.step.genStep('Open main dialog.')
        menu = Menu()
        menu.open(sob.menu_nav[0], sob.menu_nav[1])
        
        self.step.genStep('Verify main dialog is popped out.')
        whl_dlg = sob.be.icon(attr=sob.el['icon whole'])
        assert_true(whl_dlg.is_displayed())
        
        self.step.genStep('Click icon "X" and verify the dialog is closed.')
        sob.be.icon(attr=sob.be.el['common_element']['icon x_close'], section=whl_dlg.loc).click(1)
        assert_false(whl_dlg.is_existed())
        
        self.step.genStep('Open main dialog again.')
        menu.open(sob.menu_nav[0], sob.menu_nav[1])
        
        self.step.genStep('Verify main dialog is popped out.')
        whl_dlg = sob.be.icon(attr=sob.el['icon whole'])
        assert_true(whl_dlg.is_displayed())
        
        self.step.genStep('Click button close and verify the dialog is closed.')
        sob.be.button(ui_name=sob.el['button def_close']).click(1)
        assert_false(whl_dlg.is_existed())
            
    def tearDown(self):
        try:
            Logout().logout()
        except Exception as e:
            self.step.genWarning("Exception: %s" % e)
        finally:
            Sel().quit()
