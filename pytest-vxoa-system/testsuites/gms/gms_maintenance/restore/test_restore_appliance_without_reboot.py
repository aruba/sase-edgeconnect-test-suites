import pytest
from api.common.gms_dependency import *

#Because checkbox of rebooting appliance after restore is moved, appliance always reboots after restored, so disalbe this test case.
pytestmark = [
    pytest.mark.gms,
    pytest.mark.gms_maintenance,
    pytest.mark.restore,
    pytest.mark.TestRestoreApplianceWithoutReboot,
    pytest.mark.skip()
]
class TestRestoreApplianceWithoutReboot(unittest.TestCase):
    """
    Verify switch 'Activate and Reboot After Restore' can be disabled and works well.
    author: bdong
    """
    def setUp(self):
        self.step = StepGenerator(self.__class__.__doc__)
        self.drive_data = LoadDriveData.getDriveData(os.path.dirname(__file__)+"/drivedata.csv")
        assert_true(Login().login())
        
    def test_restoreApplianceWithoutReboot(self):
        ra = RestoreApp()
        other_app = ApMgmGlobals.getOtherAppliance()
        app_ip = other_app['mgmt_addr']
        app_name = other_app['name'].upper()
        self.step.genStep('Select appliance %s in the tree menu.' % app_name)
        test_app = app_ip + ' ' + '(' + app_name + ')'
        DynaTree().select(test_app)
        
        self.step.genStep('Backup the appliance.')
        ba = BackupApp()
        ba.openBackupDlg()
        comment = ba.genBackupComment()
        ba.doBackupApp(comment)
        
        self.step.genStep('Verify configuration backup Completed.')
        btn_close = ba.be.button(ui_name=ba.elb['button close'], section=ba.elb['section backup'])
        ba.waitBtnClickable(btn_close)
        details_a = ba.elb['text dynamic_details_after'] % app_ip
        assert_equal(details_a, ba.getBackupTable()[0][4])
        btn_close.click()
        
        self.step.genStep('Open the restore dialog.')
        ra.openRestoreDlg()
        
        self.step.genStep('Disable the checkbox "Activate and Reboot After Restore".')
        ra.be.checkbox(ui_name=ra.elr['checkbox reboot']).set(False)
        
        self.step.genStep('Restore the appliance.')
        assert_true(ra.restoreConfApp(comment))
        
        self.step.genStep('Close the restore dialog.')
        ra.be.button(ui_name=ra.elr['button close']).click()
        
        self.step.genStep('Wait the restore is completed.')
        ra.waitCloseButtonClickable(int(self.drive_data['time_wait_restore'][0]))
        
        self.step.genStep('Verify the status log is right.')
        real_log1 = ra.getElementText('restoreapp_status_log1')
        real_log2 = ra.getElementText('restoreapp_status_log2')
        assert_equal(real_log1, ra.elr['text db_uploaded'])
        assert_equal(real_log2, ra.elr['text restore_success'])
        
        self.step.genStep('Close the restore dialog.')
        ra.be.button(ui_name=ra.elr['button close']).click()
        
        self.step.genStep('Verify the appliance is NOT rebooting now.')        
        sql_command = self.drive_data['query_reachability_data'][0] + " where HOSTNAME='" + app_name + "';"
        app_status = doJsonSQL(sql_command)
        assert_equal(app_status[0][5], 1) #1 means appliance is reachable.
        
    def tearDown(self):
        try:
            Sel().refresh()
            cfg_his = ConfHistory()
            menu = Menu()
            menu.open(cfg_his.menu_nav[0], cfg_his.menu_nav[1])
            cfg_his.delCfg()
            cfg_his.be.icon(attr=cfg_his.be.el['common_element']['icon dlg_titlebar_close'], section=cfg_his.el['text title']).click(0.5)
            Logout().logout()
        except Exception as e:
            self.step.genWarning("Exception: %s" % e)
        finally:
            Sel().quit()
            
