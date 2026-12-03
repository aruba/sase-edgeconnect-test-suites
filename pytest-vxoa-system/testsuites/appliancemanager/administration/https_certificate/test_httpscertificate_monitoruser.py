import pytest
from api.common.apmgm_dependency import *

pytestmark = [
    pytest.mark.appliancemanager,
    pytest.mark.administration,
    pytest.mark.httpscertificate,
    pytest.mark.test_httpscertificate_monitoruser,
    pytest.mark.monitoruser
]
class TestHTTPSCertificateMonitoruser(unittest.TestCase):
    """
    sel-1397:Verify monitor user can not update certificate.
    author: yizhang
    """
    def setUp(self):
        self.step = StepGenerator(self.__class__.__doc__)
        self.drive_data = LoadDriveData.getDriveData(os.path.dirname(__file__)+"/drivedata.csv")
        assert_true(Login().login(self.drive_data["monitoruser"][0], self.drive_data["monitoruser"][1]))
        self.certs = self.drive_data["certs"]
        self.page = AdminHTTPSCertificate()
    
    def test_HTTPSCertificateMonitoruser(self):
        self.step.genStep("Add custom certificate.")
        self.page.addCustomCert(self.certs, '')
        
        self.step.genStep("Click on button Add.")
        self.page.be.button(ui_name=self.page.el['button add_dlg_add']).click()
        self.page.waitWaitingDialogInvisiable()
        
        self.step.genStep("Verify msg '%s' is showed." % self.page.be.el['common_element']['text no_permission'])
        assert_true(self.page.be.text(ui_name=self.page.be.el['common_element']['text no_permission']).is_displayed())
        
    def tearDown(self):
        try:
            self.page.be.button(ui_name=self.page.el['button add_dlg_cancel'],section=self.page.el['text add_dlg_title']).click()
            Logout().logout()
        except Exception as e:
            self.step.genWarning("Exception: %s" % e)
        finally:
            Sel().quit()
