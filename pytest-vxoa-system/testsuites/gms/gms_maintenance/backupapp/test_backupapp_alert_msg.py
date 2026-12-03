import pytest
from api.common.gms_dependency import *

pytestmark = [
    pytest.mark.gms,
    pytest.mark.gms_maintenance,
    pytest.mark.backupapp,
    pytest.mark.TestBackupappSelectNone
]
class TestBackupappAlertMsg(unittest.TestCase):
    """
    Verify backup dialog will pop out correctly while no appliance is selected from tree menu.
    author: bdong
    """
    def setUp(self):
        self.step = StepGenerator(self.__class__.__doc__)
        self.drive_data = LoadDriveData.getDriveData(os.path.dirname(__file__)+"/drivedata.csv")
        assert_true(Login().login())
        
    def test_backupappAlertMsg(self):
        ba = BackupApp()
        self.step.genStep('Open the backup dialog directly.')
        ba.openBackupDlg()
        
        self.step.genStep('Verfiy the backup window is opened successfully.')
        assert_true(ba.isBackupDlgOpen())
        
        self.step.genStep('Close this dialog.')
        ba.be.button(ui_name=ba.elb['button close']).click(1)
        
    def tearDown(self):
        try:
            Logout().logout()
        except Exception as e:
            self.step.genWarning("Exception: %s" % e)
        finally:
            Sel().quit()
