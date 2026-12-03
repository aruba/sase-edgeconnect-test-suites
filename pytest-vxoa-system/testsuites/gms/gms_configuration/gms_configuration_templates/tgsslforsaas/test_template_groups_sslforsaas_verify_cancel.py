import pytest
from api.common.gms_dependency import *
from api.common.temp_dependency import *

pytestmark = [
    pytest.mark.gms,
    pytest.mark.gms_configuration,
    pytest.mark.gms_configuration_templates,
    pytest.mark.tgsslforsaas,
    pytest.mark.test_template_groups_sslforsaas_verify_cancel
]
class TestTemplateGroupsSslforsaasverifycancel(TGSaveCancelTemp,unittest.TestCase):
    """
    Verify 'Save','Save As','Cancel' buttons in GMS-SSL for SaaS template group
    author: zzhou
    """
    def init(self):
        self.temp = self.tg.el['link tn_sslforsaas']
        self.tgel = dict(list(self.tg.be.el["gms_templates"].items()) + list(self.tg.be.el["gms_templates_sslforsaas"].items()))
        self.drive_data = LoadDriveData.getDriveData(os.path.dirname(__file__)+"/drivedata.csv")
        self.path = self.drive_data['path'][0]
        self.certs = self.drive_data['cert_files'][0]
        self.cert_pfx = self.drive_data['cert_files'][1]
        
    def configDef(self):
        self.step.genStep('select the radio button under "Decrypt - Use CA Certificate" as true')
        self.tg.be.radiobutton(ui_name=self.tgel["radiobutton decrypt_ca"], ignore_hidden=True, axes='preceding-sibling').set()
        self.tg.be.button(ui_name=self.tgel["button approve"], ignore_hidden=True,section=self.tgel['section ssl_decypt']).click(1)
        self.tg.be.radiobutton(ui_name=self.tgel["radiobutton custom_ca"], ignore_hidden=True, axes='preceding-sibling').set(True)
        
        self.step.genStep('upload a PEM and key in template group')
        self.tg.be.button(ui_name=self.tgel["button add_cert"], ignore_hidden=True).click(1)
        self.tg.be.uploadfile(ui_name=self.tgel['uploadfile cert'], section=self.tgel['section add_cert']).set(self.path + self.certs + '.pem')
        self.tg.be.uploadfile(ui_name=self.tgel['uploadfile key'], section=self.tgel['section add_cert']).set(self.path + self.certs + '.key')
        if 'none' not in self.certs:
            self.tg.be.inputbox(ui_name=self.tgel['inputbox passphrase'], section=self.tgel['section add_cert']).set(self.drive_data['passphrase'][0])
        self.tg.be.button(ui_name=self.tgel['button dialog_add'], section=self.tgel['section add_cert']).click(1)
        self.tg.waitWaitingDialogInvisiable()
        
        assert_true(self.tg.be.button(ui_name=self.tgel["button download_cert"]).is_enabled())
        assert_true(self.tg.be.button(ui_name=self.tgel["button delete_cert"]).is_enabled())
    
    def configUsr(self):
        self.step.genStep('upload a pfx and password in template group')
        self.tg.be.button(ui_name = self.tgel["button add_cert"], ignore_hidden = True).click(1)
        self.tg.be.checkbox(ui_name = self.tgel["checkbox pfx"],section=self.tgel['section add_cert']).click(1)
        self.tg.be.uploadfile(ui_name = self.tgel['uploadfile cert'], section=self.tgel['section add_cert']).set(self.path + self.cert_pfx + '.pfx')
        self.tg.be.inputbox(ui_name= self.tgel['inputbox password'], section=self.tgel['section add_cert']).set(self.drive_data['password'][0])
        self.tg.be.button(ui_name = self.tgel['button dialog_add'], section=self.tgel['section add_cert']).click(1)
        self.tg.waitWaitingDialogInvisiable()
        
    def verifyCancel(self):
        self.step.genStep("verify the status about radiobutton")
        assert_true(self.tg.be.radiobutton(ui_name=self.tgel["radiobutton no_decrypt"], ignore_hidden=True, axes='preceding-sibling').value)
        assert_true(self.tg.be.radiobutton(ui_name=self.tgel["radiobutton builtin_ca"], ignore_hidden=True, axes='preceding-sibling').value) 
        assert_false(self.tg.be.radiobutton(ui_name=self.tgel["radiobutton decrypt_ca"], ignore_hidden=True, axes='preceding-sibling').value)
        assert_false(self.tg.be.radiobutton(ui_name=self.tgel["radiobutton custom_ca"], ignore_hidden=True, axes='preceding-sibling').value)
        assert_false(self.tg.be.button(ui_name=self.tgel["button download_cert"]).is_enabled())
        assert_false(self.tg.be.button(ui_name=self.tgel["button delete_cert"]).is_enabled())
        assert_false(self.tg.be.button(ui_name=self.tgel["button add_cert"]).is_enabled())
        
    def verifySaveAs(self):
        assert_true(self.tg.be.radiobutton(ui_name=self.tgel["radiobutton decrypt_ca"], ignore_hidden=True, axes='preceding-sibling').value)
        assert_true(self.tg.be.radiobutton(ui_name=self.tgel["radiobutton custom_ca"], ignore_hidden=True, axes='preceding-sibling').value)
        assert_false(self.tg.be.radiobutton(ui_name=self.tgel["radiobutton no_decrypt"], ignore_hidden=True, axes='preceding-sibling').value)
        assert_false(self.tg.be.radiobutton(ui_name=self.tgel["radiobutton builtin_ca"], ignore_hidden=True, axes='preceding-sibling').value)
        assert_equal(self.tg.be.icon(attr=self.tgel['icon issuerlabel'],num='2').text, self.certs)
        assert_equal(self.tg.be.icon(attr=self.tgel['icon issuedtolabel'],num='2').text, self.certs)
    
    def verifySave(self):
        assert_true(self.tg.be.radiobutton(ui_name=self.tgel["radiobutton decrypt_ca"], ignore_hidden=True, axes='preceding-sibling').value)
        assert_true(self.tg.be.radiobutton(ui_name=self.tgel["radiobutton custom_ca"], ignore_hidden=True, axes='preceding-sibling').value)
        assert_false(self.tg.be.radiobutton(ui_name=self.tgel["radiobutton no_decrypt"], ignore_hidden=True, axes='preceding-sibling').value)
        assert_false(self.tg.be.radiobutton(ui_name=self.tgel["radiobutton builtin_ca"], ignore_hidden=True, axes='preceding-sibling').value)
        assert_equal(self.tg.be.icon(attr=self.tgel['icon issuerlabel'],num='2').text, self.cert_pfx)
        assert_equal(self.tg.be.icon(attr=self.tgel['icon issuedtolabel'],num='2').text, self.cert_pfx)
        
    def test_templategroupssslforsaasvarifycancel(self):
        self.tgSaveCancelTemp()
        
