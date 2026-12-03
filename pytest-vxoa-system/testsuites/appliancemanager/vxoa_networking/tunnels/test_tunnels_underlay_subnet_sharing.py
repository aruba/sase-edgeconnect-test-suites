import pytest
from api.common.apmgm_dependency import *

pytestmark = [
    pytest.mark.appliancemanager,
    pytest.mark.vxoa_networking,
    pytest.mark.tunnels,
    pytest.mark.test_tunnels_underlay_subnet_sharing
]
class TestTunnelsUnderlaySubnetsharing(unittest.TestCase):
    """
    Check the gre mode work well after click edit and modify
    author: zzhou
    """
    def setUp(self):
        self.step = StepGenerator(self.__class__.__doc__)
        self.drive_data = LoadDriveData.getDriveData(os.path.dirname(sys.modules[self.__class__.__module__].__file__)+"/drivedata.csv")
        assert_true(Login().login())
        self.page = ConfTunnels()
        
    def test_tunnels_underlay_subnet_sharing(self):
        self.step.genStep("set true about subnet information")
        self.page.be.checkbox(ui_name=self.page.el['checkbox def_use_subnet']).set(True)
        time.sleep(5)
        pt_data = applianceGet(RestURL.SYSTEM, other_app="no")['auto_subnet']['self']
        assert_equal(self.page.be.checkbox(ui_name=self.page.el['checkbox def_use_subnet']).value,pt_data)
        
        self.page.be.checkbox(ui_name=self.page.el['checkbox def_use_subnet']).set(False)
        time.sleep(5)
        second_time = applianceGet(RestURL.SYSTEM, other_app="no")['auto_subnet']['self']
        assert_equal(self.page.be.checkbox(ui_name=self.page.el['checkbox def_use_subnet']).value,second_time)
        
    def tearDown(self):
        try:
            self.page.be.checkbox(ui_name=self.page.el['checkbox def_use_subnet']).set(True)
            Logout().logout()
        except Exception as e:
            self.step.genWarning("Exception: %s" % e)
        finally:
            Sel().quit()

