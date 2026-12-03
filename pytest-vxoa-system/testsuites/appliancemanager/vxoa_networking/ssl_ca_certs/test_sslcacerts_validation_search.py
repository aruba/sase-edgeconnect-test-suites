import pytest
from api.common.apmgm_dependency import *
from api.common.temp_dependency import *

pytestmark = [
    pytest.mark.appliancemanager,
    pytest.mark.vxoa_networking,
    pytest.mark.sslcacerts,
    pytest.mark.test_sslcacerts_validation_search
]
class TestSslcaCertsValidationSearch(VxoaTableSearchTemp,unittest.TestCase):
    """
    Verify inputbox "search" can search correct information
    author: zzhou
    """
    def init(self):
        self.page = SslcaCerts()
        self.search_columns = [self.page.el['table hdr_issuedto']]
        self.drive_data = LoadDriveData.getDriveData(os.path.dirname(__file__)+"/drivedata.csv")
        
    def before(self):
        self.page.tb.delete()
        for name in self.drive_data['cert_files']:
            self.step.genStep('Add certificate file %s' % name)
            self.page.be.button(ui_name=self.page.el['button def_add']).click(1)
            self.page.be.uploadfile(ui_name=self.page.el['uploadfile cert'], section=self.page.el['section add_cert']).set(self.page.path + name + '.pem')
            self.page.be.button(ui_name=self.page.el['button dialog_add'], section=self.page.el['section add_cert']).click(2)
            self.page.waitWaitingDialogInvisiable()
            self.page.be.button(ui_name=self.page.el['button def_apply']).click(3)
            
    def test_sslcacert_validationsearch(self):
        self.vxoaTableSearchTemp()
        
    def restore(self):
        self.step.genStep("restore back the search")
        self.page.tb.delete()
        self.page.be.button(ui_name=self.page.el['button def_apply']).click(3)
        
    
    
