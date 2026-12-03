import pytest
from api.common.apmgm_dependency import *

pytestmark = [
    pytest.mark.appliancemanager,
    pytest.mark.administration,
    pytest.mark.management_ip_hostname,
    pytest.mark.test_mgmtip_monitoruser,
    pytest.mark.monitoruser
]
class TestMgmtipMonitorUser(unittest.TestCase):
    """
    Verify monitor user can not do any operation in Administration-Management IP/Hostname page
    author: tjiaen
    """
    def setUp(self):
        self.step = StepGenerator(self.__class__.__doc__)
        self.drive_data = LoadDriveData.getDriveData(os.path.dirname(__file__)+"/drivedata.csv")
        assert_true(Login().login(self.drive_data["monitoruser"][0], self.drive_data["monitoruser"][1]))
    
    def test_MgmtipMonitorUser(self):
        mgmtip = AdminMgmtip()
        el = mgmtip.be.el['vxoa_admin_managementip']
        self.step.genStep("Input a new hostname.")
        mgmtip.be.inputbox(ui_name=el['inputbox appliance_hostname'],axes='following-sibling').set('SEL3-9999A')
        mgmtip.be.button(ui_name=el['button def_apply']).click(1)
        self.step.genStep("Verify the error message is displayed.")
        assert_true(mgmtip.be.el['common_element']['text no_permission'])
        
    def tearDown(self):
        try:
            Logout().logout()
        except Exception as e:
            self.step.genWarning("Exception: %s" % e)
        finally:
            Sel().quit()
