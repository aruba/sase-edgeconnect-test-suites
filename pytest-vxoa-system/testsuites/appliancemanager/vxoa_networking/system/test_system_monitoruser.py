import pytest
from api.common.apmgm_dependency import *
from api.common.temp_dependency import *

pytestmark = [
    pytest.mark.appliancemanager,
    pytest.mark.vxoa_networking,
    pytest.mark.system,
    pytest.mark.test_system_monitoruser,
    pytest.mark.monitoruser
]
class TestSystemMonitorUser(VxoaMonitorUserTemp,unittest.TestCase):
    """
    Verify monitor user can not make any changes to System page
    author: rwei
    """
    def init(self):
        self.page = System()
        self.basic_element = {"self.page.be.inputbox(ui_name=self.page.el['inputbox def_contact'],axes='following-sibling')":genRandomChar("alphabet", 8),
                              "self.page.be.inputbox(ui_name=self.page.el['inputbox def_location'],axes='following-sibling')":genRandomChar("alphabet", 8)}
        
    def test_SystemMonitorUser(self):
        self.vxoaMonitorUserTemp()
