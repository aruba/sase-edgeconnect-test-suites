import pytest
from api.common.gms_apmgm_dependency import *
import random

pytestmark = [
    pytest.mark.gms,
    pytest.mark.gms_maintenance,
    pytest.mark.backupapp,
    pytest.mark.TestBackupappOneAppliance
]
class TestBackupappOneAppliance(unittest.TestCase):
    """
    Verify functions about only backuping one appliance work well.
    author: bdong
    """
    def setUp(self):
        self.step = StepGenerator(self.__class__.__doc__)
        self.drive_data = LoadDriveData.getDriveData(os.path.dirname(__file__)+"/drivedata.csv")
        assert_true(LoginGms().login())
        
    def test_backupappOneAppliance(self):
        ba = BackupAppGms()
        self.step.genStep('Only select one appliance in the tree menu.')
        other_app = ApMgmGlobals.getOtherAppliance()
        app_ip = other_app['mgmt_addr']
        app_name = other_app['name'].upper()
        test_app = app_ip + ' ' + '(' + app_name + ')'
        DynaTreeGms().select(test_app)
        
        self.step.genStep('Open the backup dialog window.')
        ba.openBackupDlg()
        
        self.step.genStep('Verfiy the backup window is opened successfully.')
        assert_true(ba.isBackupDlgOpen())
        
        self.step.genStep('Verify table data in the dialog is correct.')
        duration_before = ba.elb['text dynamic_duration']
        details_before = ''
        status_before = ba.elb['text dynamic_status_before']
        expect_data = [[app_name, status_before, duration_before, details_before]]
        real_data = ba.getBackupTable()
        assert_equal(expect_data, real_data)
        
        self.step.genStep('Backup configuraion of the appliance.')
        comment = ba.genBackupComment()
        btn_start_name = ba.elb['button start']
        btn_close_name = ba.elb['button close']
        btn_start = ba.be.button(ui_name=btn_start_name)
        btn_close = ba.be.button(ui_name=btn_close_name)
        ba.doBackupApp(comment)
        
        self.step.genStep('Verify the status of buttons "%s" and "%s" are right.' % (btn_start_name, btn_close_name))
        assert_false(btn_start.is_enabled())
        assert_false(btn_close.is_enabled())
        
        self.step.genStep('Verify dynamic backup info is right.')
        status_processing = ba.elb['text dynamic_status_middle']
        status_complete = ba.elb['text dynamic_status_after']
        ba.waitBackupTableChange(status_processing, 15)
        details_processing = ''
        time.sleep(3)
        table_data =  ba.getBackupTable()
        real_status = table_data[0][1]
        real_duration = table_data[0][2]
        real_details = table_data[0][3]
        assert_true(status_processing == real_status or status_complete == real_status)
        assert_not_equal(duration_before, real_duration)
        assert_true(details_processing in real_details)
        
        self.step.genStep('Wait the backup process is finished.')
        ba.waitBtnClickable(btn_close)
        
        self.step.genStep('Verify dynamic backup info is right.')
        details_finish = ba.elb['text dynamic_details_after']
        table_data =  ba.getBackupTable()
        real_status = table_data[0][1]
        real_duration = table_data[0][2]
        real_details = table_data[0][3]
        assert_equal(status_complete, real_status)
        assert_not_equal(duration_before, real_duration)
        assert_equal(details_finish, real_details)
        
        self.step.genStep('Verify the status of buttons "%s" and "%s" are right.' % (btn_start_name, btn_close_name))
        assert_true(btn_start.is_enabled())
        assert_true(btn_close.is_enabled())
        
        self.step.genStep('Close the backup dialog.')
        btn_close.click()
        
        self.step.genStep('Get the configuration of session management of this appliance.')
        self.gms_window = Sel().getCurrentWindow()
        self.app_window = Sel().openNewWindow()
        Sel().switchWindow(self.app_window)
        Sel().refresh()
        assert_true(LoginAp(other_app).login())
        asm = AdminSessionMgmtAp()
        cfg = asm.getWebconfByRestURL(other_app = 'yes')
        
        self.step.genStep('Set table "Session management" randomly.')
        al_val = random.randint(int(self.drive_data['timeout_range'][0]), int(self.drive_data['timeout_range'][1]))
        ipb_al = asm.be.inputbox(ui_name=asm.el['inputbox al'])
        ipb_al.set(al_val)
        asm.be.button(ui_name=asm.el['button def_apply']).click(0.5)
        asm.waitWaitingDialogInvisiable()
        asm.saveChanges()
        LogoutAp().logout()
        
        self.step.genStep('Switch to GMS window and restore the appliance.')
        Sel().switchWindow(self.gms_window)
        ra = RestoreAppGms()
        ra.openRestoreDlg()
        sp = ApMgmGlobals.getOtherAppliance()
        time.sleep(10)
        self.spsession = spsession = ApplianceSession(sp)
        assert_true(ra.restoreConfApp(comment))
        ra.be.button(ui_name=ra.elr['button close']).click()
        
        self.step.genStep('Switch to appliance window and verify the "Session management" is restored.')
        assert_true(session.waitForAppliancesToReboot([spsession]))
        time.sleep(30)
        Sel().switchWindow(self.app_window)
        Sel().refresh()
        assert_true(LoginAp(other_app).login())
        asm = AdminSessionMgmtAp()
        cfg_after = asm.getWebconfByRestURL(other_app = 'yes')
        assert_equal(cfg, cfg_after)
        
    def tearDown(self):
        try:
            Sel().switchWindow(self.gms_window)
            Sel().refresh()
            cfg_his = ConfHistoryGms()
            menu = MenuGms()
            menu.open(cfg_his.menu_nav[0], cfg_his.menu_nav[1])
            cfg_his.delCfg()
            cfg_his.be.icon(attr=cfg_his.be.el['common_element']['icon dlg_titlebar_close'], section=cfg_his.el['text title']).click(0.5)
            LogoutGms().logout()
            Sel().switchWindow(self.app_window)
            LogoutAp().logout()
        except Exception as e:
            self.step.genWarning("Exception: %s" % e)
        finally:
            self.spsession.close()
            Sel().quit()
