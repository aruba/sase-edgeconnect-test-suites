import pytest
from api.common.apmgm_dependency import *

pytestmark = [
    pytest.mark.appliancemanager,
    pytest.mark.maintenance,
    pytest.mark.backuprestore,
    pytest.mark.test_AppMaintBrBackupDelete
]
class Test_AppMaintBrBackupDelete(unittest.TestCase):
    """
    Sel-640:Verify backup and delete function works well.
    author: bdong
    """

    def setUp(self):
        self.step = StepGenerator(self.__class__.__doc__)
        assert_true(Login().login())
    
    def test_AppMaintBrBackupDelete(self):
        br = BackupRestore()
        name1 = genRandomChar('alphabet', 8)
        self.step.genStep('Input a random string "%s" to the backup file name.' % name1)
        br.be.inputbox(ui_name=br.el['inputbox file_name']).set(name1)
        
        self.step.genStep('Verify button "%s" is enabled.' % br.el['button def_backup'])
        btn_backup = br.be.button(ui_name=br.el['button def_backup'])
        assert_true(btn_backup.is_enabled())
        
        self.step.genStep('Click button "%s".' % br.el['button def_backup'])
        btn_backup.click()
        br.waitWaitingDialogInvisiable()
        
        self.step.genStep('Verify success message of backup is showed.')
        assert_true(br.be.text(ui_name=br.el['text success_backup']).is_displayed())
        
        self.step.genStep('Verify the new backup entry is added to the table and the status is right.')
        time.sleep(5)
        all_entry = br.tb.data([br.el['table hdr_filename'], br.el['table hdr_active']])
        assert_true([name1, 'false'] in all_entry)
        
        self.step.genStep('Delete the new entry "%s".' % name1)
        br.tb.delete(name1)
        
        self.step.genStep('Verify confirm dialog "%s" is popped out, content of the dialog is "%s", buttons "Delete" and "Cancel" are showed and enabled.' % (br.el['text confirm_del_title'], br.el['text confirm_del_cnt']))
        assert_true(br.be.text(ui_name=br.el['text confirm_del_title']).is_displayed())
        assert_true(br.be.text(ui_name=br.el['text confirm_del_cnt']).is_displayed())
        btn_del = br.be.button(ui_name=br.el['button confirm_delete'])
        btn_cnl = br.be.button(ui_name=br.el['button confirm_cancel'])
        assert_true(btn_del.is_displayed() and btn_del.is_enabled())
        assert_true(btn_cnl.is_displayed() and btn_cnl.is_enabled())
        
        self.step.genStep('Click cancel and verify the entry is still in the table.')
        btn_cnl.click(1.5)
        all_entry = br.tb.data([br.el['table hdr_filename'], br.el['table hdr_active']])
        assert_true([name1, 'false'] in all_entry)
        
        self.step.genStep('Delete the new entry "%s" again and verify the confirm dialog is showed again.' % name1)
        br.tb.delete(name1)
        assert_true(br.be.text(ui_name=br.el['text confirm_del_title']).is_displayed())
        
        self.step.genStep('Click button delete.')
        br.be.button(ui_name=br.el['button confirm_delete']).click(1)
        
        self.step.genStep('Verify success message for deleting is showed.')
        assert_true(br.be.text(ui_name=br.el['text success_del']).is_displayed())
        
        self.step.genStep('Verify the entry is removed from the table.')
        all_entry = br.tb.data([br.el['table hdr_filename'], br.el['table hdr_active']])
        assert_true([name1, 'false'] not in all_entry)
        
    def tearDown(self):
        try:
            Logout().logout()
        except Exception as e:
            self.step.genWarning("Exception: %s" % e)
        finally:
            Sel().quit()
