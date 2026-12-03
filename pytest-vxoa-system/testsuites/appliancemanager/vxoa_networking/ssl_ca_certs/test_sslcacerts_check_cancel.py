import pytest
from api.common.apmgm_dependency import *

pytestmark = [
    pytest.mark.appliancemanager,
    pytest.mark.vxoa_networking,
    pytest.mark.sslcacerts,
    pytest.mark.test_sslcacerts_check_cancel
]
class TestSslcaCertscheckcancel(unittest.TestCase):
    """
    Verify the cancel button can work fine and make sure data is right
    author: zzhou
    """
    def setUp(self):
        self.step = StepGenerator(self.__class__.__doc__)
        self.drive_data = LoadDriveData.getDriveData(os.path.dirname(__file__)+"/drivedata.csv")
        assert_true(Login().login())
        
    def __mi_config(self,name):
        self.page.be.button(ui_name=self.page.el['button def_add']).click(1)
        self.page.be.uploadfile(ui_name=self.page.el['uploadfile cert'], section=self.page.el['section add_cert']).set(self.page.path + name + '.pem')
        self.page.be.button(ui_name=self.page.el['button dialog_add'], section=self.page.el['section add_cert']).click(2)
        self.page.waitWaitingDialogInvisiable()
        
    def test_sslcacertscheckcancel(self):
        self.page = SslcaCerts()
        self.page.tb.delete()
        self.page.be.button(ui_name=self.page.el['button def_apply']).click(3)
        self.tb_table = self.page.parseSslCaCertsRest()
        self.step.genStep("Add a PEM certificate")
        name = self.drive_data['cert_files'][0]
        self.__mi_config(name)
        self.step.genStep("cancel the add step to check if data is correct")
        self.page.be.button(ui_name=self.page.el['button def_cancel']).click(3)
        self.orig_table = self.page.tb.data(columns=[self.page.el['table hdr_issuer'],self.page.el['table hdr_issuedto'],self.page.el['table hdr_date']])
        assert_equal(self.orig_table,self.tb_table)
        
        self.step.genStep("Add two PEM certificate again, and just apply the first one")
        self.__mi_config(name)
        self.page.be.button(ui_name=self.page.el['button def_apply']).click(3)
        self.ap_table = self.page.tb.data(columns=[self.page.el['table hdr_issuer'],self.page.el['table hdr_issuedto'],self.page.el['table hdr_date']])
        name1 = self.drive_data['cert_files'][1]
        self.__mi_config(name1)
        self.page.be.button(ui_name=self.page.el['button def_cancel']).click(3)
        self.step.genStep("verify the cancel button work fine and data is correct")
        self.now_table = self.page.parseSslCaCertsRest()
        assert_true(assertRecordsEqual(self.ap_table,self.now_table))
        
    def tearDown(self):
        try:
            self.page.tb.delete()
            self.page.be.button(ui_name=self.page.el['button def_apply']).click(3)
            Logout().logout()
        except Exception as e:
            self.step.genWarning("Exception: %s" % e)
        finally:
            Sel().quit()
