import pytest
from api.common.gms_dependency import *
from api.common.temp_dependency import *

pytestmark = [
    pytest.mark.gms,
    pytest.mark.gms_configuration,
    pytest.mark.gms_configuration_networking,
    pytest.mark.sslforsaastab,
    pytest.mark.test_sslforsaastab_selecting_appliances
]
class TestSslforsaasTabSelectingAppliances(ReportSelAppliancesTemp,unittest.TestCase):
    """
    Verify Ssl for saas Tab is displayed correctly when selecting different appliances.
    author: zzhou
    """
    def init(self):
        self.report = SslforsaasTab()
    
    def before(self):
        self.drive_data = LoadDriveData.getDriveData(os.path.dirname(sys.modules[self.__class__.__module__].__file__)+"/drivedata.csv")
    
    def config(self):
        self.els = self.tg.be.el["gms_templates_sslforsaas"]
        self.path = self.drive_data['path'][0]
        self.certs = random.choice(self.drive_data['cert_files'])
        temps = self.temps = self.tg.be.el['gms_templates']["link tn_sslforsaas"]

        self.step.genStep("choose custom ca certificate and choose decrypt-use ca certificate")
        self.tg.be.radiobutton(ui_name=self.els["radiobutton decrypt_ca"], ignore_hidden=True, axes='preceding-sibling').set()
        self.tg.be.button(ui_name=self.els["button approve"], ignore_hidden=True,section=self.els['section ssl_decypt']).click(3)
        
        self.tg.be.radiobutton(ui_name=self.els["radiobutton custom_ca"], ignore_hidden=True, axes='preceding-sibling').set(True)
        
        self.step.genStep('upload a PEM and key in template group')
        self.tg.be.button(ui_name=self.els["button add_cert"], ignore_hidden=True).click(1)
        self.tg.be.uploadfile(ui_name=self.els['uploadfile cert'], section=self.els['section add_cert']).set(self.path + self.certs + '.pem')
        self.tg.be.uploadfile(ui_name=self.els['uploadfile key'], section=self.els['section add_cert']).set(self.path + self.certs + '.key')
        if 'none' not in self.certs:
            self.tg.be.inputbox(ui_name=self.els['inputbox passphrase'], section=self.els['section add_cert']).set(self.drive_data['passphrase'][0])
        self.tg.be.button(ui_name=self.els['button dialog_add'], section=self.els['section add_cert']).click(1)
        self.tg.waitWaitingDialogInvisiable()
            
    def test_SslforsaasTabSelectingAppliances(self):
        self.reportSelAppliancesTemp(config_req=True)
