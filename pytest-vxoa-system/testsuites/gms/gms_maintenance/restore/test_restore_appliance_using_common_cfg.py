import pytest
from api.common.gms_apmgm_dependency import *
from api.common.globals import ApMgmGlobals
import random

pytestmark = [
    pytest.mark.gms,
    pytest.mark.gms_maintenance,
    pytest.mark.restore,
    pytest.mark.TestRestoreApplianceUsingCommonCfg,
    pytest.mark.sanity_test
]
class TestRestoreApplianceUsingCommonCfg(unittest.TestCase):
    """
    Verify the function restoring a appliance using common configuration works well.
    author: bdong
    """
    def setUp(self):
        self.step = StepGenerator(self.__class__.__doc__)
        self.drive_data = LoadDriveData.getDriveData(os.path.dirname(__file__)+"/drivedata.csv")
        assert_true(LoginGms().login())
        
    def __setApplianceRandomly(self, app, other='no'):
        assert_true(LoginAp(app).login())
        asm = AdminSessionMgmtAp()
        al_val = random.randint(int(self.drive_data['timeout_range'][0]), int(self.drive_data['timeout_range'][1]))
        ipb_al = asm.be.inputbox(ui_name=asm.el['inputbox al'])
        ipb_al.set(al_val)
        asm.be.button(ui_name=asm.el['button def_apply']).click(0.5)
        asm.waitWaitingDialogInvisiable()
        time.sleep(5)
        cfg = asm.getWebconfByRestURL(other_app = other)
        assert_true(LogoutAp().logout())
        return cfg
        
    def test_restoreApplianceUsingCommonCfg(self):
        ba = BackupAppGms()
        self.step.genStep('Select all appliances in the tree menu.')
        this_app = ApMgmGlobals.getAppliance()
        other_app = ApMgmGlobals.getOtherAppliance()
        this_app_ip = this_app['mgmt_addr']
        this_app_name = this_app['name'].upper()
        this_app_node = this_app_ip + ' (' + this_app_name + ')'
        other_app_ip = other_app['mgmt_addr']
        other_app_name = other_app['name'].upper()
        other_app_node = other_app_ip + ' (' + other_app_name + ')'
        tree = DynaTreeGms()
        tree.select(this_app_node)
        tree.select(other_app_node)
        
        self.step.genStep('Open the backup dialog window.')
        ba.openBackupDlg()
        
        self.step.genStep('Backup configuraion of the appliances.')
        comment = ba.genBackupComment()
        ba.doBackupApp(comment)
        
        self.step.genStep('Verify configuration backup Completed.')
        btn_close = ba.be.button(ui_name=ba.elb['button close'], section=ba.elb['section backup'])
        ba.waitBtnClickable(btn_close)
        details_a = ba.elb['text dynamic_details_after']
        details_b = ba.elb['text dynamic_details_after']
        assert_true(assertRecordsEqual([details_a, details_b], [x[3] for x in ba.getBackupTable()]))
        btn_close.click()
        
        self.step.genStep('Set "Session Management" of the appliance %s randomly.' % this_app['name'].upper())
        self.gms_window = Sel().getCurrentWindow()
        self.app_window = Sel().openNewWindow()
        Sel().switchWindow(self.app_window)
        cfg = self.__setApplianceRandomly(this_app)
        
        self.step.genStep('Set "Session Management" of the appliance %s randomly.' % other_app['name'].upper())
        cfg_b = self.__setApplianceRandomly(other_app, other='yes')
        
        self.step.genStep('Switch to GMS window and restore the appliance %s.' % this_app_name)
        Sel().switchWindow(self.gms_window)
        tree.disselect(other_app_node)
        ra = RestoreAppGms()
        ra.openRestoreDlg()
        self.spsession = spsession = ApplianceSession(this_app)
        assert_true(ra.restoreConfApp(comment))
        ra.be.button(ui_name=ra.elr['button close']).click()
        
        self.step.genStep('Switch to appliance %s window and verify the "Session Management" is restored.' % this_app_name)
        assert_true(session.waitForAppliancesToReboot([spsession], unreachableTimeout=300))
        time.sleep(45)
        Sel().switchWindow(self.app_window)
        assert_true(LoginAp(this_app).login())
        asm = AdminSessionMgmtAp()
        cfg_after = asm.getWebconfByRestURL()
        assert_not_equal(cfg, cfg_after)
        LogoutAp().logout()
        
        self.step.genStep('Login appliance %s and verify it is not restored.' % other_app_name)
        assert_true(LoginAp(other_app).login())
        asm = AdminSessionMgmtAp()
        cfg_b_after = asm.getWebconfByRestURL(other_app='yes')
        assert_equal(cfg_b, cfg_b_after)
        LogoutAp().logout()
        
        self.step.genStep('Switch to GMS window and restore the appliance %s.' % other_app_name)
        Sel().switchWindow(self.gms_window)
        tree.select(other_app_node)
        tree.disselect(this_app_node)
        ra.openRestoreDlg()
        self.other_spsession = ApplianceSession(other_app)
        assert_true(ra.restoreConfApp(comment))
        ra.be.button(ui_name=ra.elr['button close']).click()
        assert_true(session.waitForAppliancesToReboot([self.other_spsession], unreachableTimeout=300))
                    
    def tearDown(self):
        try:
            Sel().switchWindow(self.gms_window)
            LogoutGms().logout()
        except Exception as e:
            self.step.genWarning("Exception: %s" % e)
        finally:
            self.spsession.close()
            self.other_spsession.close()
            Sel().quit()
