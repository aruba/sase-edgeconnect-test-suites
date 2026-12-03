import pytest
from api.common.apmgm_dependency import *

pytestmark = [
    pytest.mark.appliancemanager,
    pytest.mark.maintenance,
    pytest.mark.backuprestore,
    pytest.mark.test_AppMaintBrRestoreUnsave
]
class Test_AppMaintBrRestoreUnsave(unittest.TestCase):
    """
    Sel-647:Verify restore before saving changes works well.
    author: bdong
    """

    def setUp(self):
        self.step = StepGenerator(self.__class__.__doc__)
        assert_true(Login().login())
        self.sp = ApMgmGlobals.getAppliance()
        self.spsession = ApplianceSession(self.sp)
    
    def verifyDialogB(self):
        self.step.genStep('Verify the buttons and content of the dialog are right.')
        assert_true(self.br.be.text(ui_name=self.br.el['text confirm_restore_title_unsave']).is_displayed())
        assert_true(self.br.be.text(ui_name=self.br.el['text confirm_restore_cnt2']).is_displayed())
        self.btn_discard = btn_discard = self.br.be.button(ui_name=self.br.el['button confirm_restore_discard'])
        self.btn_save = btn_save = self.br.be.button(ui_name=self.br.el['button confirm_restore_save'])
        self.btn_cnl = btn_cnl = self.br.be.button(ui_name=self.br.el['button confirm_cancel'])
        assert_true(btn_discard.is_displayed() and btn_discard.is_enabled())
        assert_true(btn_save.is_displayed() and btn_save.is_enabled())
        assert_true(btn_cnl.is_displayed() and btn_cnl.is_enabled())
    
    def test_AppMaintBrRestoreUnsave(self):
        self.step.genStep('Disable auto save from gms.')
        self.cur_setting = getGmsRestSession(GmsRestURL.GMS_OVERLAYS_MANAGER_SETTINGS)
        self.cur_setting['enableAutoSaveOnVXOA'] = False
        postGmsRestSession(GmsRestURL.GMS_OVERLAYS_MANAGER_SETTINGS, self.cur_setting)

        self.name1 = name1 = 'Test_' + genRandomChar(str_type='alphabet', length=4)
        self.step.genStep('Open page "Maintenance ---> Backup/Restore", and click button backup after name "%s" is inputted.' % name1)
        self.br = br = BackupRestore()
        time.sleep(3)
        br.saveChanges()
        self.cur_entry = [x for x in br.tb.data() if x[1]=='true'][0][0]
        file_name = br.be.inputbox(ui_name=br.el['inputbox file_name'])
        file_name.set(name1)
        btn_backup = br.be.button(ui_name=br.el['button def_backup'])
        btn_backup.click(0.5)
        br.waitWaitingDialogInvisiable()
        
        #Verify the scenario "Click restore and cancel".
        self.step.genStep('Open page "Configuration---> System", input a random string to "Contact" input box.')
        self.cs = cs = System()
        time.sleep(5)
        ipb_contact = cs.be.inputbox(ui_name=cs.el['inputbox def_contact'])
        ipb_val = ipb_contact.value
        contact_str1 = 'contact_str1'
        ipb_contact.set(contact_str1)
        btn_apply = cs.be.button(ui_name=cs.el['button def_apply'])
        btn_apply.click(2)
        
        self.step.genStep('Select backup entry "%s".' % name1)
        br.switchToHome()
        br.tb.select(name1)
        
        self.step.genStep('Click button restore and verify the dialog of confirm restore is popped out.')
        btn_restore = br.be.button(ui_name=br.el['button def_restore'])
        btn_restore.click(0.5)
        self.verifyDialogB()
            
        self.step.genStep('Click cancel and verify appliance is not rebooting.')
        self.btn_cnl.click(0.5)
        assert_false(session.waitForAppliancesToReboot([self.spsession], unreachableTimeout=20))
        
        self.step.genStep('Verify the active entry is not changed.')
        assert_true([self.cur_entry, 'true'] in br.tb.data([br.el['table hdr_filename'], br.el['table hdr_active']]))
        
        self.step.genStep('Verify input box "Contact" of "system" is not restored.')
        cs.switchToHome()
        assert_equal(contact_str1, cs.be.inputbox(ui_name=cs.el['inputbox def_contact']).value)

        #Verify the scenario "Click restore and discard save".
        self.step.genStep('Select backup entry "%s" again.' % name1)
        br.switchToHome()
        br.tb.select(name1)
        
        self.step.genStep('Click button restore and verify the dialog of confirm restore is popped out.')
        btn_restore = br.be.button(ui_name=br.el['button def_restore'])
        btn_restore.click(0.5)
        self.verifyDialogB()
        self.step.genStep('Click "Discard and Restore" and wait appliance boot up.')
        self.btn_discard.click(0.5)
        
        assert_true(session.waitForAppliancesToReboot([self.spsession], unreachableTimeout=240))
        time.sleep(65)
        assert_true(Login().login())
        
        self.step.genStep('Open page "Configuration---> System" and verify "Contact" value of "System" is restored.')
        cs = System()
        assert_equal(ipb_val, cs.be.inputbox(ui_name=cs.el['inputbox def_contact']).value)

        #Verify the scenario "Click restore and save".
        self.step.genStep('Input a random string to "Contact" input box.')
        ipb_contact = cs.be.inputbox(ui_name=cs.el['inputbox def_contact'])
        contact_str2 = 'contact_str2'
        ipb_contact.set(contact_str2)
        btn_apply = cs.be.button(ui_name=cs.el['button def_apply'])
        btn_apply.click(2)
        
        self.step.genStep('Select backup entry "%s" again.' % self.cur_entry)
        br.switchToHome()
        time.sleep(5)
        br.tb.select(self.cur_entry)
        
        self.step.genStep('Click button restore and verify the dialog of confirm restore is popped out.')
        br.be.button(ui_name=br.el['button def_restore']).click(0.5)
        self.verifyDialogB()
        self.step.genStep('Click "OK" and wait appliance boot up.')
        self.btn_save.click(0.5)
        assert_true(session.waitForAppliancesToReboot([self.spsession], unreachableTimeout=240))
        time.sleep(65)
        assert_true(Login().login())
        
        self.step.genStep('Verify "Contact" value of "System" is restored.')
        cs = System()
        assert_equal(ipb_val, cs.be.inputbox(ui_name=cs.el['inputbox def_contact']).value)

    def tearDown(self):
        try:
            self.step.genStep('Enable auto save from gms.')
            self.cur_setting['enableAutoSaveOnVXOA'] = True
            postGmsRestSession(GmsRestURL.GMS_OVERLAYS_MANAGER_SETTINGS, self.cur_setting)
            self.step.genStep('Restore configuration of "system".')
            self.cs.switchToHome()
            self.cs.be.inputbox(ui_name=self.cs.el['inputbox def_contact']).set('')
            self.cs.be.button(ui_name=self.cs.el['button def_apply']).click(2)
            self.br.saveChanges()
            self.br.switchToHome()
            self.br.clearNoneActiveCfgFile()
            Logout().logout()
        except Exception as e:
            self.step.genWarning("Exception: %s" % e)
        finally:
            Sel().quit()
