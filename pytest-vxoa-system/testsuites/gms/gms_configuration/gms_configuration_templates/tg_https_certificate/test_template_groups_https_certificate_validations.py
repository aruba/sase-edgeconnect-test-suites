import pytest
from api.common.gms_dependency import *

pytestmark = [
    pytest.mark.gms,
    pytest.mark.gms_configuration,
    pytest.mark.gms_configuration_templates,
    pytest.mark.tg_https_certificate,
    pytest.mark.test_template_groups_https_certificate_validations
]
class TestTemplateGroupsHttpscertificateValidations(unittest.TestCase):
    """
    GMS-10338: Validations for HTTPS Certificate template
    author: yizhang
    """
    def setUp(self):
        self.step = StepGenerator(self.__class__.__doc__)
        self.drive_data = LoadDriveData.getDriveData(os.path.dirname(__file__)+"/drivedata.csv")
        assert_true(Login().login())
        self.tg = TemplateGroups()
        self.el = self.tg.be.el['gms_templates_https_certificate']
        self.menu = Menu()
        self.menu.open(self.tg.menu_nav[0], self.tg.menu_nav[1])
        self.public_key = ['rsa', 'dsa']
        self.bits = ['1024', '2048']
        self.signature = ['rsa', 'ecdsa', 'dsa']
        self.hash = ['sha256', 'sha384', 'sha512', 'sha224', 'sha1', 'md5']
        
    def test_TemplateGroupsHttpscertificateValidations(self):
        # 6 Valid certificates
        # server_rsa_2048_ecdsa_sha256.crt
        # server_rsa_2048_ecdsa_sha384.crt
        # server_rsa_2048_ecdsa_sha512.crt
        # server_rsa_2048_rsa_sha256.crt
        # server_rsa_2048_rsa_sha384.crt
        # server_rsa_2048_rsa_sha512.crt
        
        self.temp = self.tg.el['link tn_https_certificate']
        self.step.genStep("Switch to template %s." % self.temp)
        self.tg.switchTemplate(self.temp)
        
        # Failed to add certificate: Please verify if certificate is valid.
        # Error: Message: We only support public key algorithm of RSA.
        for signature in self.signature[:2]:
            for hash in self.hash[:3]:
                certs = ["ca_%s" % signature, 
                         "server_%s_%s_%s_%s" % (self.public_key[1], self.bits[1], signature, hash), 
                         "server_%s_%s_pkcs1" % (self.public_key[1], self.bits[1])]
                msg = self.el['text error_public_key']
                self.__verify(certs, msg)
        
        # Failed to add certificate: Please verify if certificate is valid.
        # Error: Message: Bits allowed for public key certificates should not be less than 2048.
        for signature in self.signature[:2]:
            for hash in self.hash[:3]:
                certs = ["ca_%s" % signature, 
                         "server_%s_%s_%s_%s" % (self.public_key[0], self.bits[0], signature, hash), 
                         "server_%s_%s_pkcs1" % (self.public_key[0], self.bits[0])]
                msg = self.el['text error_bits']
                self.__verify(certs, msg)
        
        # Failed to add certificate: Please verify if certificate is valid.
        # Error: Message: We only support signature algorithms of RSA, ECDSA.
        certs = ["ca_%s" % self.signature[2], 
                 "server_%s_%s_%s_%s" % (self.public_key[0], self.bits[1], self.signature[2], self.hash[0]), 
                 "server_%s_%s_pkcs1" % (self.public_key[0], self.bits[1])]
        msg = self.el['text error_signature']
        self.__verify(certs, msg)
        
        # Failed to add certificate: Please verify if certificate is valid.
        # Error: Message: We only support hash algorithms of SHA512, SHA384, SHA256.
        for signature in self.signature[:2]:
            for hash in self.hash[3:]:
                if signature == 'ecdsa' and hash == 'md5': continue
                certs = ["ca_%s" % signature, 
                         "server_%s_%s_%s_%s" % (self.public_key[0], self.bits[1], signature, hash), 
                         "server_%s_%s_pkcs1" % (self.public_key[0], self.bits[1])]
                msg = self.el['text error_hash']
                self.__verify(certs, msg)
        
        # Failed to add certificate: Please verify if certificate is valid.
        # Error: Message: Unable to verify that key matches certificate.
        certs = ["ca_%s" % self.signature[0],
                 "server_%s_%s_%s_%s" % (self.public_key[0], self.bits[1],  self.signature[0], self.hash[0]), 
                 "server_%s_%s_pkcs1" % (self.public_key[0], self.bits[0])]
        msg = self.el['text error_imcompatible']
        self.__verify(certs, msg)
        
        certs = ["ca_%s" % self.signature[0],
                 "server_%s_%s_%s_%s" % (self.public_key[0], self.bits[1],  self.signature[0], self.hash[0]), 
                 "server_%s_%s_pkcs1_encryped_aes128" % (self.public_key[0], self.bits[1])]
        msg = self.el['text error_imcompatible']
        self.__verify(certs, msg, genRandomChar("alphabet", 8))
        
        # Failed to add certificate: Please verify if certificate is valid.
        # Error: Message: Unable to find certificate start string '-----' in the file
        certs = ["ca_%s" % self.signature[1],
                 "server_%s_%s_%s_%s" % (self.public_key[0], self.bits[1],  self.signature[2], self.hash[2]), 
                 "server_%s_%s_pkcs1" % (self.public_key[0], self.bits[1])]
        msg = self.el['text error_empty']
        self.__verify(certs, msg)
        
        
        # Failed to add certificate: Please verify if certificate is valid.
        # Error: Message: This key is encrypted
        certs = ["ca_%s" % self.signature[0],
                 "server_%s_%s_%s_%s" % (self.public_key[0], self.bits[1],  self.signature[0], self.hash[0]), 
                 "server_%s_%s_pkcs1_encryped_aes128" % (self.public_key[0], self.bits[1])]
        msg = self.el['text error_encryped']
        self.__verify(certs, msg)
    
    def __verify(self, certs, msg, passphrase=''):
        self.step.genStep("Add certificate: %s." % certs)
        self.tg.uploadHTTPSCertificate(certs, passphrase)
        
        self.step.genStep("Click on button Add.")
        self.tg.be.button(ui_name=self.el['button add_dlg_add']).click()
        self.tg.waitWaitingDialogInvisiable()
        
        err = self.tg.be.icon(attr=self.el['icon error'], ignore_hidden=True).text
        
        self.step.genStep("Click on button Cancel.")
        self.tg.be.button(ui_name=self.el['button add_dlg_cancel'], section=self.el['text add_dlg_title']).click()
        
        self.step.genStep("Verify error '%s' is displayed." % msg)
        assert_equal(err, msg)
        
    def tearDown(self):
        try:
            Logout().logout()
        except Exception as e:
            self.step.genWarning("Exception: %s" % e)
        finally:
            Sel().quit()
