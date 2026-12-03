import pytest
from api.common.apmgm_dependency import *

pytestmark = [
    pytest.mark.appliancemanager,
    pytest.mark.vxoa_networking,
    pytest.mark.sslcacerts,
    pytest.mark.test_sslcacerts_validation_pem_cert
]
class TestSslcaCertsValidationPemcert(unittest.TestCase):
    """
    Verify the PEM certificate with wrong file can get right feedback
    author: zzhou
    """
    def setUp(self):
        self.step = StepGenerator(self.__class__.__doc__)
        self.drive_data = LoadDriveData.getDriveData(os.path.dirname(sys.modules[self.__class__.__module__].__file__)+"/drivedata.csv")
        assert_true(Login().login())
        
    def config(self,name):
        self.step.genStep('Add a PEM certificate file')
        self.page.be.button(ui_name=self.page.el['button def_add']).click(2)
        self.page.be.uploadfile(ui_name=self.page.el['uploadfile cert'], section=self.page.el['section add_cert']).set(name)
        self.page.be.button(ui_name=self.page.el['button dialog_add'], section=self.page.el['section add_cert']).click(2)
        self.page.waitWaitingDialogInvisiable()
        
    def test_sslcacertsvalidationpemcert(self):
        self.page = SslcaCerts()
        self.page.tb.delete()
        self.step.genStep("Upload a wrong file into PEM certificate")
        mifile = self.drive_data['cert_files'][0]
        gotfile = self.page.path + mifile + '.key'
        self.config(gotfile)
        assert_true(self.page.el['text add_msg'] in self.page.be.icon(attr=self.page.el['icon add_content'],ignore_hidden = True).text)
        self.page.be.button(ui_name=self.page.el['button dialog_cancel'], section=self.page.el['section add_cert']).click(2)
       
    def tearDown(self):
        try:
            Logout().logout()
        except Exception as e:
            self.step.genWarning("Exception: %s" % e)
        finally:
            Sel().quit()
            
