import pytest
from api.common.gms_dependency import *

pytestmark = [
    pytest.mark.gms,
    pytest.mark.gms_orch_admin,
    pytest.mark.schedule_backup,
    pytest.mark.testScheduleBackupCancelClsoeSchedule
]
class TestschedulebackupCancelClsoeSchedule(unittest.TestCase):
    '''
    Sel-1329:Verify button cancel and icon "X" are works well in dialog of time schedule.
    author: bdong
    '''
    
    def setUp(self):
        self.step = StepGenerator(self.__class__.__doc__)
        self.login = Login()
        assert_true(self.login.login())
        
    def test_scheduleBackupCancelClsoeSchedule(self):
        sob = ScheduleBackup()
        self.step.genStep('Open window of schedule orchestrator backup.')
        menu = Menu()
        menu.open(sob.menu_nav[0], sob.menu_nav[1])
        
        self.step.genStep('Click button add.')
        whl_dlg = sob.be.icon(attr=sob.el['icon whole'])
        sob.be.icon(attr=sob.el['icon add'], section=whl_dlg.xpath).click(1)
        
        self.step.genStep('Verify schedule dialog is popped out.')
        sub_dlg = sob.be.icon(attr=sob.el['icon whole'], num=2)
        assert_true(sub_dlg.is_enabled())
        
        self.step.genStep('Click icon X and verify this dialog is closed and no schedule text is showed in schecule box.')
        sob.be.icon(attr=sob.el['icon close'], section=sub_dlg.xpath).click()
        assert_false(sub_dlg.is_displayed())
        text_schd = sob.be.textarea(ui_name=sob.el['text def_schedule'], section=whl_dlg.xpath)
        assert_equal('', text_schd.text.replace(' ',''))
        
        self.step.genStep('Reopen the dialog.')
        sob.be.icon(attr=sob.el['icon add'], section=whl_dlg.xpath).click(1)
        
        self.step.genStep('Verify schedule dialog is popped out.')
        sub_dlg = sob.be.icon(attr=sob.el['icon whole'], num=2)
        assert_true(sub_dlg.is_enabled())
        
        self.step.genStep('Click button cancel and verify this dialog is closed and no schedule text is showed in schecule box.')
        sob.be.button(ui_name=sob.el['button cancel'], section=sub_dlg.xpath).click()
        assert_false(sub_dlg.is_displayed())
        assert_equal('', text_schd.text.replace(' ',''))
        
        self.step.genStep('Reopen the dialog and click button ok.')
        sob.be.icon(attr=sob.el['icon add'], section=whl_dlg.xpath).click(1)
        sob.be.button(ui_name=sob.el['button ok'], section=sub_dlg.xpath).click()
        schd_str = text_schd.text
        
        self.step.genStep('Reopen the dialog.')
        sob.be.icon(attr=sob.el['icon add'], section=whl_dlg.xpath).click(1)
        
        self.step.genStep('Verify schedule dialog is popped out.')
        sub_dlg = sob.be.icon(attr=sob.el['icon whole'], num=2)
        assert_true(sub_dlg.is_enabled())
        
        self.step.genStep('Click close icon X and verify this dialog is closed and schedule text is not changed in schecule box.')
        sob.be.icon(attr=sob.el['icon close'], section=sub_dlg.xpath).click()
        assert_false(sub_dlg.is_displayed())
        assert_equal(schd_str, text_schd.text)
        
        self.step.genStep('Reopen the dialog.')
        sob.be.icon(attr=sob.el['icon add'], section=whl_dlg.xpath).click(1)
        
        self.step.genStep('Verify schedule dialog is popped out.')
        sub_dlg = sob.be.icon(attr=sob.el['icon whole'], num=2)
        assert_true(sub_dlg.is_enabled())
        
        self.step.genStep('Click button cancel and verify this dialog is closed and schedule text is not changed in schecule box.')
        sob.be.button(ui_name=sob.el['button cancel'], section=sub_dlg.xpath).click()
        assert_false(sub_dlg.is_displayed())
        assert_equal(schd_str, text_schd.text)
        
    def tearDown(self):
        try:
            Logout().logout()
        except Exception as e:
            self.step.genWarning("Exception: %s" % e)
        finally:
            Sel().quit()
