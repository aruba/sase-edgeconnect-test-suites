import pytest
from api.common.gms_dependency import *
from api.common.temp_dependency import *

pytestmark = [
    pytest.mark.gms,
    pytest.mark.gms_configuration,
    pytest.mark.gms_configuration_networking,
    pytest.mark.sslcertstab,
    pytest.mark.test_sslcertstab_selecting_appliances
]
class TestSslCertsTabSelectingAppliances(ReportSelAppliancesTemp,unittest.TestCase):
    """
    Verify Ssl Certs Tab is displayed correctly when selecting different appliances.
    author: rwei
    """
    def init(self):
        self.report = SslCertsTab()
    
    def before(self):
        self.drive_data = LoadDriveData.getDriveData(os.path.dirname(sys.modules[self.__class__.__module__].__file__)+"/drivedata.csv")
    
    def config(self):
        els = self.tg.be.el["gms_templates_sslcerts"]
        path = self.drive_data['path'][0]
        cert = random.choice(self.drive_data['cert_files'])
        passphrase = self.drive_data['passphrase'][0]
        self.tg.be.radiobutton(ui_name=els["radiobutton replace"], ignore_hidden=True, axes='preceding-sibling').set(True)
        self.tg.be.button(ui_name=els["button addcert"], ignore_hidden=True).click()
        self.tg.be.uploadfile(ui_name=els['uploadfile cert'], section=els['section add_cert']).set(path + cert + '.pem')
        self.tg.be.uploadfile(ui_name=els['uploadfile key'], section=els['section add_cert']).set(path + cert + '.key')
        if 'none' not in cert:
            self.tg.be.inputbox(ui_name=els['inputbox passphrase'], section=els['section add_cert']).set(passphrase)
        self.tg.be.inputbox(ui_name=els['inputbox comment'], section=els['section add_cert']).set(cert)
        self.tg.be.button(ui_name=els['button dialog_add'], section=els['section add_cert']).click(1)
        self.tg.waitWaitingDialogInvisiable()
    
    def restore(self):
        self.tg.tb.delete()
    
    def test_SslCertsTabSelectingAppliances(self):
        self.reportSelAppliancesTemp(config_req=True)
