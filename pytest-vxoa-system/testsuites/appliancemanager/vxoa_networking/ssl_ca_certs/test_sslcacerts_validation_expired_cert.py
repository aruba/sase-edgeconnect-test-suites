import pytest
from api.common.apmgm_dependency import *

pytestmark = [
    pytest.mark.appliancemanager,
    pytest.mark.vxoa_networking,
    pytest.mark.sslcacerts,
    pytest.mark.test_sslcacerts_validation_expired_cert
]
class TestSslcaCertsValidationExpiredcert(unittest.TestCase):
    """
    Verify the PEM certificate with expired file can get right feedback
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
        self.page.be.button(ui_name=self.page.el['button def_apply']).click(3)
        
    def test_sslcacertsvalidationexpiredcert(self):
        self.page = SslcaCerts()
        self.page.tb.delete()
        self.page.be.button(ui_name=self.page.el['button def_apply']).click(3)
        self.step.genStep("Upload a expired file into PEM certificate")
        mifile = self.drive_data['ex_files'][0]
        gotfile = self.page.expath + mifile + '.pem'
        self.config(gotfile)
        self.step.genStep("verify the expiration Date from black to red")
        colur = "color:red"
        assert_true(colur in self.page.tb.select(row=1, column=self.page.el['table hdr_date'])['loc'].get_attribute('innerHTML'))
        
    def tearDown(self):
        try:
            self.page.tb.delete()
            self.page.be.button(ui_name=self.page.el['button def_apply']).click(3)
            Logout().logout()
        except Exception as e:
            self.step.genWarning("Exception: %s" % e)
        finally:
            Sel().quit()
            
