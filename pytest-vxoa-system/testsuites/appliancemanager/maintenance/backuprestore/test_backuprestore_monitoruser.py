import pytest
from api.common.apmgm_dependency import *

pytestmark = [
    pytest.mark.appliancemanager,
    pytest.mark.maintenance,
    pytest.mark.backuprestore,
    pytest.mark.test_backuprestore_monitoruser,
    pytest.mark.monitoruser
]
class TestBackupRestoreMonitorUser(unittest.TestCase):
    """
    Verify monitor user can not do any operation in Backup/Restore page
    author: rwei
    """
    def setUp(self):
        self.step = StepGenerator(self.__class__.__doc__)
        self.drive_data = LoadDriveData.getDriveData(os.path.dirname(__file__)+"/drivedata.csv")
        assert_true(Login().login(self.drive_data["monitoruser"][0], self.drive_data["monitoruser"][1]))
    
    def test_BackupRestoreMonitorUser(self):
        br = BackupRestore()
        self.step.genStep("Verify monitor user can not backup settings")
        br.be.inputbox(ui_name=br.el['inputbox file_name']).set(genRandomChar('alphabet', 8))
        br.be.button(ui_name=br.el['button def_backup']).click()
        br.waitWaitingDialogInvisiable()
        assert_true(br.be.text(ui_name=br.be.el['common_element']['text no_permission']).is_displayed())
        br.be.icon(attr=br.be.el['common_element']['icon delete_icon'],section=br.be.icon(attr=br.be.el['common_element']['icon global_msg'],ignore_hidden=True).xpath).click()
        
        table = br.tb.data()
        if len(table) > 1:
            self.step.genStep("Verify monitor user can not restore settings")
            unactive_file = [x for x in table if x[1] == 'false'][0][0]
            br.tb.select(row=unactive_file)
            br.be.button(ui_name=br.el['button def_restore']).click()
            br.be.button(ui_name=br.el['button ok']).click()
            br.waitWaitingDialogInvisiable()
            assert_true(br.be.text(ui_name=br.be.el['common_element']['text no_permission']).is_displayed())
            br.be.icon(attr=br.be.el['common_element']['icon delete_icon'],section=br.be.icon(attr=br.be.el['common_element']['icon global_msg'],ignore_hidden=True).xpath).click()
            self.step.genStep("Verify monitor user can not delete backups")
            br.tb.delete(row=unactive_file)
            br.be.button(ui_name=br.el['button confirm_delete']).click()
            br.waitWaitingDialogInvisiable()
            time.sleep(1)
            assert_true(br.be.text(ui_name=br.be.el['common_element']['text no_permission']).is_displayed())
            br.be.icon(attr=br.be.el['common_element']['icon delete_icon'],section=br.be.icon(attr=br.be.el['common_element']['icon global_msg'],ignore_hidden=True).xpath).click()
            self.step.genStep("Verify monitor user can not download settings")
            br.be.button(ui_name=br.el['button def_download']).click(1)
            assert_true(br.be.text(ui_name=br.be.el['common_element']['text no_permission']).is_displayed())
        
    def tearDown(self):
        try:
            Logout().logout()
        except Exception as e:
            self.step.genWarning("Exception: %s" % e)
        finally:
            Sel().quit()
