import pytest
from api.common.apmgm_dependency import *

pytestmark = [
    pytest.mark.appliancemanager,
    pytest.mark.vxoa_networking,
    pytest.mark.sslcacerts,
    pytest.mark.test_sslcacerts_validation_pfx_cert
]
class TestSslcaCertsValidationPfxcert(unittest.TestCase):
    """
    Verify the PFX certificate with wrong file can get right feedback, entering right file but wrong password also 
    can get right feedback
    author: zzhou
    """
    def setUp(self):
        self.step = StepGenerator(self.__class__.__doc__)
        self.drive_data = LoadDriveData.getDriveData(os.path.dirname(sys.modules[self.__class__.__module__].__file__)+"/drivedata.csv")
        assert_true(Login().login())
        
    def __config(self,name,pwd):
        self.step.genStep('Add a PFX certificate file')
        self.page.be.button(ui_name=self.page.el['button def_add']).click(2)
        self.page.be.checkbox(ui_name=self.page.el['checkbox sub_box'], section=self.page.el['section add_cert']).click(1)
        self.page.be.uploadfile(ui_name=self.page.el['uploadfile cert'], section=self.page.el['section add_cert']).set(name)
        self.page.be.inputbox(ui_name=self.page.el['inputbox password'], section=self.page.el['section add_cert']).set(pwd)
        self.page.be.button(ui_name=self.page.el['button dialog_add'], section=self.page.el['section add_cert']).click(5)
        self.page.waitWaitingDialogInvisiable()
        
    def test_sslcacertsvalidationpfxcert(self):
        self.page = SslcaCerts()
        self.page.tb.delete()
        self.step.genStep("Upload a wrong file like PEM cert into PFX certificate")
        file1 = self.drive_data['cert_files'][1]
        gotfile = self.page.path + file1 + '.pem'
        pwd1 = self.drive_data['password']
        self.__config(gotfile,pwd1)
        assert_true(self.page.el['text add_pfx_msg'] in self.page.be.icon(attr=self.page.el['icon add_content'],ignore_hidden = True).text)
        self.page.be.button(ui_name=self.page.el['button dialog_cancel'], section=self.page.el['section add_cert']).click(2)
        self.step.genStep("upload a right file but enter wrong password")
        file2 = self.drive_data['cert_files'][2]
        name2 = self.page.path + file2 + '.pfx'
        pwd2 = genRandomChar('alphabet', 5)
        self.__config(name2,pwd2)
        assert_true(self.page.el['text pass_msg'] in self.page.be.icon(attr=self.page.el['icon add_content'],ignore_hidden = True).text)
       
    def tearDown(self):
        try:
            Logout().logout()
        except Exception as e:
            self.step.genWarning("Exception: %s" % e)
        finally:
            Sel().quit()
            
