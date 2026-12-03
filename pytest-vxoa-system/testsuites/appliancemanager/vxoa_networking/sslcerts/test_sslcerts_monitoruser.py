import pytest
from api.common.apmgm_dependency import *
from api.common.temp_dependency import *

pytestmark = [
    pytest.mark.appliancemanager,
    pytest.mark.vxoa_networking,
    pytest.mark.sslcerts,
    pytest.mark.test_sslcerts_monitoruser,
    pytest.mark.monitoruser
]
class TestSslCertsMonitorUser(VxoaMonitorUserTemp,unittest.TestCase):
    """
    Verify monitor user can not apply any changes to SSL certs page
    author: rwei
    """
    def init(self):
        self.page = SslCerts()
    
    def before(self):
        self.orig_table = self.page.tb.data()
    
    def config(self):
        self.step.genStep('Add a PEM certificate file')
        name = random.choice(self.drive_data['cert_files'])
        self.page.be.button(ui_name=self.page.el['button def_add']).click()
        self.page.be.uploadfile(ui_name=self.page.el['uploadfile cert'], section=self.page.el['section add_cert']).set(self.page.path + name + '.pem')
        self.page.be.uploadfile(ui_name=self.page.el['uploadfile key'], section=self.page.el['section add_cert']).set(self.page.path + name + '.key')
        if 'none' not in name:
            self.page.be.inputbox(ui_name=self.page.el['inputbox passphrase'], section=self.page.el['section add_cert']).set(self.drive_data['passphrase'])
        self.page.be.button(ui_name=self.page.el['button dialog_add'], section=self.page.el['section add_cert']).click(1)
        self.page.waitWaitingDialogInvisiable()
        
    def verify(self):
        self.step.genStep('Verify the settings are not saved.')
        Sel().refresh()
        time.sleep(5)
        self.act_table = self.page.tb.data()
        assert_true(assertRecordsEqual(self.act_table, self.orig_table))
    
    def test_SslCertsMonitorUser(self):
        self.vxoaMonitorUserTemp()
