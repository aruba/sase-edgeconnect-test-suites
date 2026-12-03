import pytest
from api.common.gms_apmgm_dependency import *
from api.common.globals import ApMgmGlobals
import random

pytestmark = [
    pytest.mark.gms,
    pytest.mark.gms_maintenance,
    pytest.mark.restore,
    pytest.mark.TestRestoreOneAppliance
]
class TestRestoreOneAppliance(unittest.TestCase):
    """
    Verify the 'restore' function works well while restoring only one appliance.
    author: bdong
    """
    def setUp(self):
        self.step = StepGenerator(self.__class__.__doc__)
        self.drive_data = LoadDriveData.getDriveData(os.path.dirname(__file__)+"/drivedata.csv")
        assert_true(LoginGms().login())
        self.step.genStep('Only select one appliance in the tree menu.')
        other_app = ApMgmGlobals.getOtherAppliance()
        app_ip = other_app['mgmt_addr']
        app_name = other_app['name'].upper()
        self.app_node = app_node = app_ip + ' (' + app_name + ')'
        DynaTreeGms().select(app_node)
        cfg_his = ConfHistoryGms()
        menu = MenuGms()
        menu.open(cfg_his.menu_nav[0], cfg_his.menu_nav[1])
        cfg_his.delCfg()
        cfg_his.be.icon(attr=cfg_his.be.el['common_element']['icon dlg_titlebar_close'], section=cfg_his.el['text title']).click(0.5)
        
    def test_restoreOneAppliance(self):
        ra = RestoreAppGms()
        other_app = ApMgmGlobals.getOtherAppliance()
        app_name = other_app['name'].upper()
        self.step.genStep('Backup the appliance.')
        ba = BackupAppGms()
        ba.openBackupDlg()
        comment = ba.genBackupComment()
        ba.doBackupApp(comment)
        
        self.step.genStep('Verify configuration backup Completed.')
        btn_close = ba.be.button(ui_name=ba.elb['button close'], section=ba.elb['section backup'])
        ba.waitBtnClickable(btn_close)
        details_a = ba.elb['text dynamic_details_after']
        assert_equal(details_a, ba.getBackupTable()[0][3])
        btn_close.click()
        
        self.step.genStep('Get the configuration of session management of this appliance.')
        self.gms_window = Sel().getCurrentWindow()
        self.app_window = Sel().openNewWindow()
        Sel().switchWindow(self.app_window)
        assert_true(LoginAp(other_app).login())
        time.sleep(5)
        asm = AdminSessionMgmtAp()
        cfg = asm.getWebconfByRestURL(other_app = 'yes')
        
        
        self.step.genStep('Set configuration of "Session management" randomly.')
        al_val = random.randint(int(self.drive_data['timeout_range'][0]), int(self.drive_data['timeout_range'][1]))
        ipb_al = asm.be.inputbox(ui_name=asm.el['inputbox al'])
        ipb_al.set(al_val)
        asm.be.button(ui_name=asm.el['button def_apply']).click(0.5)
        asm.waitWaitingDialogInvisiable()
        asm.saveChanges()
        LogoutAp().logout()
        
        self.step.genStep('Switch back to gms window and Open the restore dialog.')
        Sel().switchWindow(self.gms_window)
        ra.openRestoreDlg()
        
        self.step.genStep('Verify default view of the dialog is right.')
        section_restore = ra.elr['section restore']
        elements = ra.be.dict_filter(ra.elr, ['text def_', 'button restore', 'button close'], included=True)
        for key, val in list(elements.items()):
            assert_true(ra.be.auto_detect(element_type=key, ui_name=val, section=section_restore).is_displayed())
        
        self.step.genStep('Verify the record of backup generated in last steps can be found in the dialog and then use the record to restore the appliance.')
        self.spsession = spsession = ApplianceSession(other_app)
        assert_true(ra.restoreConfApp(comment))
        
        self.step.genStep('Verify the status log is right.')
        exp_log = [ra.elr['text status_log1'], ra.elr['text status_log2'], ra.elr['text status_log3'], ra.elr['text status_log4'], ra.elr['text status_log5']]
        real_log = ra.be.icon(attr=ra.elr['icon status_log'], section=section_restore).text
        for lgi in exp_log:
            assert_true(lgi in real_log)
        
        self.step.genStep('Close the restore dialog.')
        ra.be.button(ui_name=ra.elr['button close']).click()
        
        self.step.genStep('Verify the appliance is rebooting now.')
        assert_true(session.waitForAppliancesToReboot([spsession], unreachableTimeout=300))
        time.sleep(45)
        
        self.step.genStep('Switch to appliance window and verify the appliance can be start up.')
        Sel().switchWindow(self.app_window)
        time.sleep(15)
        assert_true(LoginAp(other_app).login())
        
        self.step.genStep('Verify the configuration of "session management" is restored.')
        asm = AdminSessionMgmtAp()
        cfg_after = asm.getWebconfByRestURL(other_app = 'yes')
        assert_equal(cfg, cfg_after)
        
    def tearDown(self):
        try:
            Sel().switchWindow(self.app_window)
            self.step.genStep("Clear configuration files of appliances.")
            br = BackupRestoreAp()
            br.clearNoneActiveCfgFile()
            LogoutAp().logout()
            this_app = ApMgmGlobals.getAppliance()
            assert_true(LoginAp(this_app).login())
            time.sleep(5)
            br = BackupRestoreAp()
            br.clearNoneActiveCfgFile()
            LogoutAp().logout()
            Sel().switchWindow(self.gms_window)
            Sel().refresh()
            cfg_his = ConfHistoryGms()
            DynaTreeGms().select(DynaTreeGms().getParent(self.app_node))
            menu = MenuGms()
            menu.open(cfg_his.menu_nav[0], cfg_his.menu_nav[1])
            cfg_his.delCfg()
            cfg_his.be.icon(attr=cfg_his.be.el['common_element']['icon dlg_titlebar_close'], section=cfg_his.el['text title']).click(0.5)
            LogoutGms().logout()
        except Exception as e:
            self.step.genWarning("Exception: %s" % e)
        finally:
            self.spsession.close()
            Sel().quit()
            
