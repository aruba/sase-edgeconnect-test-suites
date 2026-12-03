import pytest
from api.common.apmgm_dependency import *
pytestmark = [
    pytest.mark.appliancemanager,
    pytest.mark.vxoa_networking,
    pytest.mark.tunnels,
    pytest.mark.test_tunnels_monitoruser,
    pytest.mark.monitoruser
]

class TestTunnelsMonitorUser(unittest.TestCase):
    """
    Verify monitor user can not do any operation in Configuration-tunnel tab page
    author: zzhou
    """
    def setUp(self):
        self.step = StepGenerator(self.__class__.__doc__)
        self.drive_data = LoadDriveData.getDriveData(os.path.dirname(sys.modules[self.__class__.__module__].__file__)+"/drivedata.csv")
        assert_true(Login().login(self.drive_data['monitor_user'][0], self.drive_data['monitor_user'][1]))
        self.page = ConfTunnels(True)

    def test_tunnels_monitoruser(self):
        self.step.genStep('Verify message "%s" is displayed.' % self.page.be.el['common_element']['text no_permission'])
        assert_true(self.page.be.text(ui_name=self.page.be.el['common_element']['text no_permission']).is_displayed())
        
    def tearDown(self):
        try:
            Logout().logout()
        except Exception as e:
            self.step.genWarning("Exception: %s" % e)
        finally:
            Sel().quit()
