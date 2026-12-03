import pytest
from api.common.apmgm_dependency import *

pytestmark = [
    pytest.mark.appliancemanager,
    pytest.mark.maintenance,
    pytest.mark.erasemem,
    pytest.mark.TestEraseMemMonitorUser,
    pytest.mark.monitoruser
]
class TestEraseMemMonitorUser(unittest.TestCase):
    """
    Verify monitor user can not do any operation in Erase Network Memory page
    author: rwei
    """
    def setUp(self):
        self.step = StepGenerator(self.__class__.__doc__)
        self.drive_data = LoadDriveData.getDriveData(os.path.dirname(__file__)+"/drivedata.csv")
        assert_true(Login().login(self.drive_data["monitoruser"][0], self.drive_data["monitoruser"][1]))
    
    def test_EraseMemMonitorUser(self):
        self.page = EraseNetworkMem()
        self.step.genStep("Verify 'Erase Network Memory' Function can not be excuted")
        self.page.be.button(ui_name=self.page.el['button def_erase_network_mem']).click(0.1)
        self.page.be.button(ui_name=self.page.el['button erase'], section=self.page.be.icon(attr=self.page.el['section confirm_msg_box']).xpath).click(0.1)
        assert_true(self.page.be.text(ui_name=self.page.el['text msg_monitor']).is_displayed())
        
    def tearDown(self):
        try:
            Logout().logout()
        except Exception as e:
            self.step.genWarning("Exception: %s" % e)
        finally:
            Sel().quit()
