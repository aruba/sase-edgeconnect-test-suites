import pytest
from api.common.apmgm_dependency import *

pytestmark = [
    pytest.mark.appliancemanager,
    pytest.mark.maintenance,
    pytest.mark.restartsys,
    pytest.mark.TestRestartSysMonitorUser,
    pytest.mark.monitoruser
]
class TestRestartSysMonitorUser(unittest.TestCase):
    """
    Verify monitor user can not do any operation in Restart System page
    author: rwei
    """
    def setUp(self):
        self.step = StepGenerator(self.__class__.__doc__)
        self.drive_data = LoadDriveData.getDriveData(os.path.dirname(__file__)+"/drivedata.csv")
        assert_true(Login().login(self.drive_data["monitoruser"][0], self.drive_data["monitoruser"][1]))
    
    def test_RestartSysMonitorUser(self):
        restartsys = Restart()
        self.step.genStep("Verify all buttons are disabled.")
        for btn in list(restartsys.be.dict_filter(restartsys.el, ['button def_']).values()):
            assert_false(restartsys.be.button(ui_name=btn).is_enabled())
        
    def tearDown(self):
        try:
            Logout().logout()
        except Exception as e:
            self.step.genWarning("Exception: %s" % e)
        finally:
            Sel().quit()
