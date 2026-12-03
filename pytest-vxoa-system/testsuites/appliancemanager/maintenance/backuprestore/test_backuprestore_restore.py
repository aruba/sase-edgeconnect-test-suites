import pytest
from api.common.apmgm_dependency import *

pytestmark = [
    pytest.mark.appliancemanager,
    pytest.mark.maintenance,
    pytest.mark.backuprestore,
    pytest.mark.test_AppMaintBrRestore
]
class Test_AppMaintBrRestore(unittest.TestCase):
    """
    Sel-645:Verify restore after saving changes works well.
    author: bdong
    """

    def setUp(self):
        self.step = StepGenerator(self.__class__.__doc__)
        assert_true(Login().login())
        self.sp = ApMgmGlobals.getAppliance()
        self.spsession = ApplianceSession(self.sp)
    
    def test_AppMaintBrRestore(self):
        self.name1 = name1 = genRandomChar('alphabet', 8)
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
        
        self.step.genStep('Open page "Configuration---> System", input a random string to "Contact" input box.')
        self.cs = cs = System()
        ipb_contact = cs.be.inputbox(ui_name=cs.el['inputbox def_contact'])
        ipb_val = ipb_contact.value
        contact_str = genRandomChar('alphabet', 12)
        ipb_contact.set(contact_str)
        btn_apply = cs.be.button(ui_name=cs.el['button def_apply'])
        btn_apply.click(2)
        
        self.step.genStep('Save changes and select backup entry "%s".' % name1)
        br.switchToHome()
        #First saving
        br.be.icon(attr=br.be.el['vxoa_common_element']['icon save_changes']).click()
        br.tb.select(name1)
        
        self.step.genStep('Verify buttons "%s" and "%s" are enabled.' % (br.el['button def_restore'], br.el['button def_download']))
        btn_restore = br.be.button(ui_name=br.el['button def_restore'])
        assert_true(btn_restore.is_enabled() and br.be.button(ui_name=br.el['button def_download']).is_enabled())
        
        self.step.genStep('Click button restore and verify the dialog of confirm restore is popped out.')
        btn_restore.click(0.5)
        assert_true(br.be.text(ui_name=br.el['text confirm_restore_title']).is_displayed())
        
        self.step.genStep('Verify the buttons and content of the dialog are right.')
        assert_true(br.be.text(ui_name=br.el['text confirm_restore_cnt']).is_displayed())
        btn_ok = br.be.button(ui_name=br.el['button ok'])
        btn_cnl = br.be.button(ui_name=br.el['button confirm_cancel'])
        assert_true(btn_ok.is_displayed() and btn_ok.is_enabled())
        assert_true(btn_cnl.is_displayed() and btn_cnl.is_enabled())
        
        self.step.genStep('Click cancel and verify appliance is not rebooting.')
        btn_cnl.click(0.5)
        assert_false(session.waitForAppliancesToReboot([self.spsession], unreachableTimeout=20))
        
        self.step.genStep('Verify input box "Contact" of "system" is not restored.')
        cs.switchToHome()
        assert_equal(contact_str, cs.be.inputbox(ui_name=cs.el['inputbox def_contact']).value)
        
        self.step.genStep('Select backup entry "%s" again.' % name1)
        br.switchToHome()
        br.tb.select(name1)
        
        self.step.genStep('Click button restore and click OK.')
        br.be.button(ui_name=br.el['button def_restore']).click(0.5)
        br.be.button(ui_name=br.el['button ok']).click()
        
        self.step.genStep('Waiting dialog of "Restore appliance date..." is showed.')
        assert_true(br.be.text(ui_name=br.el['text restore_data']).is_displayed())
        
        self.step.genStep('Wait appliance to boot up.')
        assert_true(session.waitForAppliancesToReboot([self.spsession], unreachableTimeout=240))
        time.sleep(45)
        
        self.step.genStep('Verify backup entry "%s" is active.')
        assert_true(Login().login())
        br.switchToHome()
        assert_true([name1, 'true'] in br.tb.data([br.el['table hdr_filename'], br.el['table hdr_active']]))
    
        self.step.genStep('Switch to page "Configuration-->System" and verify input box "Contact" is restored.')
        cs.switchToHome()
        assert_equal(ipb_val, cs.be.inputbox(ui_name=cs.el['inputbox def_contact']).value)

        #Using original config file to restore and verify configuration is restored to the point of after first saving.
        self.step.genStep('Select original backup entry "%s" again.' % self.cur_entry)
        br.switchToHome()
        br.tb.select(self.cur_entry)

        self.step.genStep('Click button restore and click OK.')
        br.be.button(ui_name=br.el['button def_restore']).click(0.5)
        br.be.button(ui_name=br.el['button ok']).click()

        self.step.genStep('Wait appliance to boot up.')
        assert_true(session.waitForAppliancesToReboot([self.spsession], unreachableTimeout=240))
        time.sleep(45)

        self.step.genStep('Switch to page "Configuration-->System" and verify input box "Contact" is restored.')
        assert_true(Login().login())
        cs.switchToHome()
        assert_equal(contact_str, cs.be.inputbox(ui_name=cs.el['inputbox def_contact']).value)

    def tearDown(self):
        try:
            self.step.genStep('Restore configuration of "system".')
            self.cs.switchToHome()
            self.cs.be.inputbox(ui_name=self.cs.el['inputbox def_contact']).set('')
            self.cs.be.button(ui_name=self.cs.el['button def_apply']).click(2)
            self.br.saveChanges()
            self.br.switchToHome()
            self.br.clearNoneActiveCfgFile()
            Logout().logout()
            self.spsession.close()
        except Exception as e:
            self.step.genWarning("Exception: %s" % e)
        finally:
            Sel().quit()
