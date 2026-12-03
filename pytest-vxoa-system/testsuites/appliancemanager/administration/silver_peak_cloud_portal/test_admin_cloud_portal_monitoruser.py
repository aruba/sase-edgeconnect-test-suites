import pytest
from api.common.apmgm_dependency import *

pytestmark = [
    pytest.mark.appliancemanager,
    pytest.mark.administration,
    pytest.mark.EcorgCloudPortal,
    pytest.mark.Testcloudportalmonitoruser
]
class TestcloudportalMonitorWeb(unittest.TestCase):
    """
    Verify that the monitor user can not change 'Ecorg cloud portal' page settings
    also it is work fine in monitor mode
    author: zzhou
    """
    def setUp(self):
        self.step = StepGenerator(self.__class__.__doc__)
        self.drive_data = LoadDriveData.getDriveData(os.path.dirname(__file__)+"/drivedata.csv")
        user_name = self.drive_data['monitor_account'][0]
        passwd = self.drive_data['monitor_account'][1]
        assert_true(Login().login(user_name, passwd))

    def test_cloudportalMonitorWeb(self):
        self.acp = AdminCloudPortal()
        el = self.acp.be.el['vxoa_admin_cloud_portal']
        btn_apply = self.acp.be.button(ui_name=self.acp.el['button def_apply'])
        self.step.genStep("Input a new hostname.")
        self.acp.be.inputbox(ui_name=el['inputbox def_host']).set(genRandomChar('alphabet', 10))
        btn_apply.click(1)
        self.step.genStep("Verify the error message is displayed.")
        assert_true(self.acp.be.text(ui_name=self.acp.be.el['common_element']['text no_permission']).is_displayed())
    
    def tearDown(self):
        try:
            Logout().logout()
        except Exception as e:
            self.step.genWarning("Exception: %s" % e)
        finally:
            Sel().quit()
