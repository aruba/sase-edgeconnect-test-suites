import pytest
from api.common.apmgm_dependency import *

pytestmark = [
    pytest.mark.appliancemanager,
    pytest.mark.maintenance,
    pytest.mark.backuprestore,
    pytest.mark.test_AppMaintBrBackupUnsave
]
class Test_AppMaintBrBackupUnsave(unittest.TestCase):
    """
    Sel-646:Backup configuration with unsaved changes.
    author: bdong
    """

    def setUp(self):
        self.step = StepGenerator(self.__class__.__doc__)
        assert_true(Login().login())
        self.sp = ApMgmGlobals.getAppliance()
        self.spsession = ApplianceSession(self.sp)
    
    def test_AppMaintBrBackupUnsave(self):
        self.step.genStep('Open page "Configuration---> System", change the configuration of "IP Id auto optimization" and apply.')
        cs = System()
        ip_opt = cs.be.checkbox(ui_name=cs.el['checkbox def_ipid_opt'])
        self.ip_opt_val = ip_opt_value = ip_opt.value
        ip_opt.set(not ip_opt_value)
        btn_apply = cs.be.button(ui_name=cs.el['button def_apply'])
        btn_apply.click(2)
        
        self.step.genStep('Success message is displayed.')
        assert_true(cs.be.text(ui_name=cs.el['text success_apply']).is_displayed())
        
        self.name1 = name1 = genRandomChar('alphabet', 8)
        self.step.genStep('Open page "Maintenance ---> Backup/Restore", and click button backup after name "%s" is inputted.' % name1)
        self.br = br = BackupRestore()
        org_entries = br.tb.data([br.el['table hdr_filename'], br.el['table hdr_active']])
        self.cur_entry = [x for x in br.tb.data() if x[1]=='true'][0][0]
        file_name = br.be.inputbox(ui_name=br.el['inputbox file_name'])
        file_name.set(name1)
        btn_backup = br.be.button(ui_name=br.el['button def_backup'])
        btn_backup.click(0.5)
        
        self.step.genStep('Verify confirm dialog "%s" is popped out, and its content is right.' % br.el['text confirm_backup_title'])
        assert_true(br.be.text(ui_name=br.el['text confirm_backup_title']).is_displayed())
        assert_true(br.be.text(ui_name=br.el['text confirm_backup_cnt']).is_displayed())
        btn_discard = br.be.button(ui_name=br.el['button confirm_discard'])
        btn_cnl = br.be.button(ui_name=br.el['button confirm_cancel'])
        btn_save = br.be.button(ui_name=br.el['button confirm_save'])
        assert_true(btn_discard.is_displayed() and btn_discard.is_enabled())
        assert_true(btn_cnl.is_displayed() and btn_cnl.is_enabled())
        assert_true(btn_save.is_displayed() and btn_save.is_enabled())
        
        self.step.genStep('Click cancel and verify no backup entry is added to table.')
        btn_cnl.click(2)
        now_entries = br.tb.data([br.el['table hdr_filename'], br.el['table hdr_active']])
        assert_equal(org_entries, now_entries)
        
        self.step.genStep('Click backup again and verify confirm dialog is popped out again.')
        btn_backup.click(0.5)
        assert_true(br.be.text(ui_name=br.el['text confirm_backup_cnt']).is_displayed())
        
        self.step.genStep('Choose "Discard and backup".')
        br.be.button(ui_name=br.el['button confirm_discard']).click(0.5)
        br.waitWaitingDialogInvisiable()
        
        self.step.genStep('Verify success message of backup is showed.')
        assert_true(br.be.text(ui_name=br.el['text success_backup']).is_displayed())
        
        self.step.genStep('Verify the new backup entry is added to the table and the status is right.')
        time.sleep(1.5)
        all_entry = br.tb.data([br.el['table hdr_filename'], br.el['table hdr_active']])
        assert_true([name1, 'false'] in all_entry)
        
        self.step.genStep('Verify button "Save changes" is still showed.')
        save_change = cs.be.icon(attr=cs.be.el['vxoa_common_element']['icon save_changes'])
        assert_true(save_change.is_displayed() and save_change.is_enabled())
        
        self.name2 = name2 = genRandomChar('alphabet', 8)
        self.step.genStep('Click backup again after name "%s" is inputted.' % name2)
        file_name.set(name2)
        btn_backup.click(0.5)
        
        self.step.genStep('Verify confirm dialog is popped out.')
        assert_true(br.be.text(ui_name=br.el['text confirm_backup_cnt']).is_displayed())
        
        self.step.genStep('Choose "Save and backup".')
        br.be.button(ui_name=br.el['button confirm_save']).click(0.5)
        br.waitWaitingDialogInvisiable()
        
        self.step.genStep('Verify success message of backup is showed.')
        assert_true(br.be.text(ui_name=br.el['text success_backup']).is_displayed())
        
        self.step.genStep('Verify the new backup entry is added to the table and the status is right.')
        all_entry = br.tb.data([br.el['table hdr_filename'], br.el['table hdr_active']])
        assert_true([name2, 'false'] in all_entry)
        
        self.step.genStep('Verify button "Save changes" is concealed.')
        assert_false(save_change.is_displayed())
        time.sleep(5)
        
        self.step.genStep('Use backup file "%s" to restore the appliance.' % name1)
        br.tb.select(name1)
        btn_rst = br.be.button(ui_name=br.el['button def_restore'])
        btn_rst.click(0.8)
        br.be.button(ui_name=br.el['button ok']).click()
        assert_true(session.waitForAppliancesToReboot([self.spsession], unreachableTimeout=240))
        time.sleep(45)
        
        self.step.genStep('Switch to page "system" and verify configuration of "%s" is %s."' % (cs.el['checkbox def_ipid_opt'], ip_opt_value))
        assert_true(Login().login())
        cs.switchToHome()
        assert_equal(ip_opt_value, cs.be.checkbox(ui_name=cs.el['checkbox def_ipid_opt']).value)
        
        self.step.genStep('Use backup file "%s" to restore the appliance.' % name2)
        br.switchToHome()
        br.tb.select(name2)
        btn_rst = br.be.button(ui_name=br.el['button def_restore'])
        btn_rst.click(0.8)
        br.be.button(ui_name=br.el['button ok']).click()
        assert_true(session.waitForAppliancesToReboot([self.spsession], unreachableTimeout=240))
        time.sleep(45)
        
        self.step.genStep('Switch to page "system" and verify configuration of "%s" is %s."' % (cs.el['checkbox def_ipid_opt'], not ip_opt_value))
        assert_true(Login().login())
        cs.switchToHome()
        assert_equal(not ip_opt_value, cs.be.checkbox(ui_name=cs.el['checkbox def_ipid_opt']).value)
        
    def tearDown(self):
        try:
            self.step.genStep('Restore configuration of "system".')
            self.br.switchToHome()
            if self.cur_entry != [x for x in self.br.tb.data() if x[1]=='true'][0][0]:
                self.br.saveChanges()
                self.br.tb.select(self.cur_entry)
                self.br.be.button(ui_name=self.br.el['button def_restore']).click(0.8)
                self.br.be.button(ui_name=self.br.el['button ok']).click()
                assert_true(session.waitForAppliancesToReboot([self.spsession], unreachableTimeout=240))
                time.sleep(45)
                assert_true(Login().login())
                self.br.switchToHome()
            all_names = [entry[0] for entry in self.br.tb.data()]
            if self.name1 in all_names:
                self.step.genStep('Delete backup entry "%s".' % self.name1)
                self.br.tb.delete(self.name1)
                self.br.be.button(ui_name=self.br.el['button confirm_delete']).click(3)
            if self.name2 in all_names:
                self.step.genStep('Delete backup entry "%s".' % self.name2)
                self.br.tb.delete(self.name2)
                self.br.be.button(ui_name=self.br.el['button confirm_delete']).click(3)
            Logout().logout()
        except Exception as e:
            self.step.genWarning("Exception: %s" % e)
        finally:
            Sel().quit()
