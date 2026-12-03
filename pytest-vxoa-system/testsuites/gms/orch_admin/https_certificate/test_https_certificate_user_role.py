import pytest
from api.common.gms_dependency import *
from api.common.temp_dependency import *

pytestmark = [
    pytest.mark.gms,
    pytest.mark.gms_orch_admin,
    pytest.mark.https_certificate,
    pytest.mark.test_https_certificate_user_role,
    pytest.mark.userrole
]
class TestHttpsCertificateUserRole(GmsHTTPSCertificateUploadTemp,unittest.TestCase):
    """
    sel-1344:Verify user role works properly -- HTTPS Certificate
    author: yizhang
    """
    def setUp(self):
        self.step = StepGenerator(self.__class__.__doc__)
        self.drive_data = LoadDriveData.getDriveData(os.path.dirname(__file__)+"/drivedata.csv")
        self.report = Httpscertificate()
        self.monitor = self.report.be.el['initialization']['text mon_user']
        self.manager = self.report.be.el['initialization']['text mgmt_user']
        self.menu = Menu()
        self.intercert = self.drive_data['intercerts'][2]
        self.certfile = self.drive_data['valid_certfiles'][0]
        self.keyfile = self.drive_data['keyfiles'][6]
        self.path = self.drive_data['path'][0]
        self.sel_session = session.Traffic_Generator(GmsTestGlobals.getSelServer())
    
    def test_HttpsCertificateUserRole(self):
        self.step.genStep("Login with monitor user")
        assert_true(Login().login(self.monitor, self.monitor))
        
        self.step.genStep("Open HTTPS Certificate dialog.")
        self.menu.open(self.report.menu_nav[0], self.report.menu_nav[1])
        
        self.step.genStep("Verify dialog with text '%s' is showed." % self.report.be.el['common_element']['text no_permission_dialog'])
        assert_true(self.report.be.text(ui_name=self.report.be.el['common_element']['text no_permission_dialog']).is_displayed())
        self.report.be.button(ui_name=self.report.be.el['common_element']['button no_permission_dialog_close']).click(1)
        Logout().logout()
        
        self.step.genStep("Login with manager user.")
        assert_true(Login().login(self.manager, self.manager))
        
        self.step.genStep("Open HTTPS Certificate dialog.")
        self.menu.open(self.report.menu_nav[0], self.report.menu_nav[1])
        
        self.gmsHTTPSCertificateUploadTemp(self.manager)
