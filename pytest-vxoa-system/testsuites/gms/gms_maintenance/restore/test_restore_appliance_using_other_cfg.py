import pytest
from api.common.gms_dependency import *

pytestmark = [
    pytest.mark.gms,
    pytest.mark.gms_maintenance,
    pytest.mark.restore,
    pytest.mark.TestRestoreApplianceUsingOtherCfg
]
class TestRestoreApplianceUsingOtherCfg(unittest.TestCase):
    """
    Verify a appliance can't be restored by other appliance's backup file.
    author: bdong
    """
    def setUp(self):
        self.step = StepGenerator(self.__class__.__doc__)
        self.drive_data = LoadDriveData.getDriveData(os.path.dirname(__file__)+"/drivedata.csv")
        assert_true(Login().login())
        
    def test_restoreApplianceUsingOtherCfg(self):
        ra = RestoreApp()
        tree = DynaTree()
        apps = tree.getAppliances()
        self.step.genStep('Select appliance %s in the tree menu.' % apps[0])
        tree.select(apps[0])
        
        self.step.genStep('Backup the appliance.')
        ba = BackupApp()
        ba.openBackupDlg()
        comment = ba.genBackupComment()
        ba.doBackupApp(comment)
        self.step.genStep('Verify configuration backup Completed.')
        ba.waitBtnClickable(ba.be.button(ui_name=ba.elb['button close']))
        status_cpl = ba.elb['text dynamic_status_after']
        real_status = ba.getBackupTable()[0][1]
        assert_equal(status_cpl, real_status)
        ba.be.button(ui_name=ba.elb['button close']).click()
        
        self.step.genStep('Only select appliance %s.' % apps[1])
        tree.select(apps[1])
        tree.disselect(apps[0])
        
        self.step.genStep('Open the restore dialog.')
        ra.openRestoreDlg()
        
        self.step.genStep('Verify the record of backup generated in last steps can NOT be found in the dialog.')
        assert_false(ra.restoreConfApp(comment))
        
        self.step.genStep('Close the restore dialog.')
        ra.be.icon(attr=ra.elr['icon rst_btn_close'], ignore_hidden=True).click()
        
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
            
