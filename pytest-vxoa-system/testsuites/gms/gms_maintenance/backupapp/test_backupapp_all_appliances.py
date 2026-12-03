import pytest
from api.common.gms_apmgm_dependency import *
from api.common.globals import ApMgmGlobals
import random

pytestmark = [
    pytest.mark.gms,
    pytest.mark.gms_maintenance,
    pytest.mark.backupapp,
    pytest.mark.TestBackupappAllAppliances,
    pytest.mark.sanity_test
]
class TestBackupappAllAppliances(unittest.TestCase):
    """
    Verify functions about backup all appliances work well.
    author: bdong
    """
    def setUp(self):
        self.step = StepGenerator(self.__class__.__doc__)
        self.drive_data = LoadDriveData.getDriveData(os.path.dirname(__file__)+"/drivedata.csv")
        assert_true(LoginGms().login())
    
    def __verifyApplianceCanBeRestored(self, app, comment, other='no'):
        self.step.genStep('Get the configuration of session management of appliance. %s.' % app['name'].upper())
        Sel().refresh()
        assert_true(LoginAp(app).login())
        asm = AdminSessionMgmtAp()
        cfg = asm.getWebconfByRestURL(other_app = other)
        
        self.step.genStep('Set table "Session management" randomly.')
        al_val = random.randint(int(self.drive_data['timeout_range'][0]), int(self.drive_data['timeout_range'][1]))
        ipb_al = asm.be.inputbox(ui_name=asm.el['inputbox al'])
        ipb_al.set(al_val)
        asm.be.button(ui_name=asm.el['button def_apply']).click(0.5)
        asm.waitWaitingDialogInvisiable()
        time.sleep(5)
        asm.be.button(ui_name=asm.be.el['vxoa_common_element']['button save_changes']).click(0.5)
        assert_true(LogoutAp().logout())
        
        self.step.genStep('Switch to GMS window and restore the appliance %s.' % app['name'].upper())
        Sel().switchWindow(self.gms_window)
        ra = RestoreAppGms()
        ra.openRestoreDlg()
        if other == 'no':
            sp = ApMgmGlobals.getAppliance()
        else:
            sp = ApMgmGlobals.getOtherAppliance()
        self.spsession = spsession = ApplianceSession(sp)
        assert_true(ra.restoreConfApp(comment))
        ra.be.button(ui_name=ra.elr['button close']).click()
        
        self.step.genStep('Switch to appliance window and verify the "Session management" is restored.')
        assert_true(session.waitForAppliancesToReboot([spsession]))
        time.sleep(45)
        Sel().switchWindow(self.app_window)
        Sel().refresh()
        assert_true(LoginAp(app).login())
        asm = AdminSessionMgmtAp()
        cfg_after = asm.getWebconfByRestURL(other_app = other)
        assert_equal(cfg, cfg_after)
        time.sleep(10)
        assert_true(LogoutAp().logout())
    
    def test_backupappAllAppliances(self):
        ba = BackupAppGms()
        self.step.genStep('Select all appliances in the tree menu.')
        this_app = ApMgmGlobals.getAppliance()
        other_app = ApMgmGlobals.getOtherAppliance()
        this_app_ip = this_app['mgmt_addr']
        this_app_name = this_app['name'].upper()
        self.this_app_node = this_app_node = this_app_ip + ' (' + this_app_name + ')'
        other_app_ip = other_app['mgmt_addr']
        other_app_name = other_app['name'].upper()
        other_app_node = other_app_ip + ' (' + other_app_name + ')'
        time.sleep(15)
        self.tree = tree = DynaTreeGms()
        tree.select(this_app_node)
        tree.select(other_app_node)
        
        self.step.genStep('Open the backup dialog window.')
        ba.openBackupDlg()
        
        self.step.genStep('Verify the default veiw of the dialog is right.')
        section_backup = ba.elb['section backup']
        elements = ba.be.dict_filter(ba.elb, ['text', 'section', 'table', 'icon '], included=False)
        for key, val in list(elements.items()):
            assert_true(ba.be.auto_detect(element_type=key, ui_name=val, section=section_backup).is_displayed())
        assert_true(ba.be.text(ui_name=ba.elb['section backup']).is_displayed())
        
        self.step.genStep("Verify there are two appliances's data in the table.")
        duration_before = ba.elb['text dynamic_duration']
        details_before = ''
        status_before = ba.elb['text dynamic_status_before']
        this_app_data = [this_app_name, status_before, duration_before, details_before]
        expect_data = [this_app_data, [other_app_name, status_before, duration_before, details_before]]
        real_data = ba.getBackupTable()
        assert_true(assertRecordsEqual(expect_data, real_data))
        
        self.step.genStep('Input name of appliance %s to "search" textbox.' % this_app_name)
        ba.be.inputbox(ui_name=ba.elb['inputbox appliance_search'], section=ba.elb['section backup']).set(this_app_name)
        
        self.step.genStep('Verify only data for appliance %s is displayed in the talbe.' % this_app_name)
        expect_data = [this_app_data]
        real_data = ba.getBackupTable()
        assert_equal(expect_data, real_data)
        
        self.step.genStep('Backup configuraion of the appliances.')
        comment = ba.genBackupComment()
        ba.doBackupApp(comment)
        
        self.step.genStep('Verify configuration backup Completed.')
        btn_close = ba.be.button(ui_name=ba.elb['button close'], section=ba.elb['section backup'])
        ba.waitBtnClickable(btn_close)
        status_finish = ba.elb['text dynamic_details_after']
        real_status = ba.getBackupTable()[0][3]
        assert_equal(status_finish, real_status)
        btn_close.click()
        
        tree.disselect(other_app_node)
        self.gms_window = Sel().getCurrentWindow()
        self.app_window = Sel().openNewWindow()
        Sel().switchWindow(self.app_window)
        self.__verifyApplianceCanBeRestored(this_app, comment)
        
        Sel().switchWindow(self.gms_window)
        tree.select(other_app_node)
        tree.disselect(this_app_node)
        Sel().switchWindow(self.app_window)
        self.__verifyApplianceCanBeRestored(other_app, comment, other='yes')
        
    def tearDown(self):
        try:
            Sel().switchWindow(self.gms_window)
            Sel().refresh()
            cfg_his = ConfHistoryGms()
            self.tree.select(self.tree.getParent(self.this_app_node))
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
