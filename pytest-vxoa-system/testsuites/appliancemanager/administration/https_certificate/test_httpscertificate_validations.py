import pytest
from api.common.apmgm_dependency import *

pytestmark = [
    pytest.mark.appliancemanager,
    pytest.mark.administration,
    pytest.mark.httpscertificate,
    pytest.mark.test_httpscertificate_validations
]
class TestHTTPSCertificateValidations(unittest.TestCase):
    """
    sel-1396:Validations for uploading invalid certificates
    author: yizhang
    """
    def setUp(self):
        self.step = StepGenerator(self.__class__.__doc__)
        assert_true(Login().login())
        self.page = AdminHTTPSCertificate()
        self.public_key = ['rsa', 'dsa']
        self.bits = ['1024', '2048']
        self.signature = ['rsa', 'dsa', 'ecdsa']
        self.hash = ['sha224', 'sha256', 'sha384', 'sha512', 'sha1', 'md5']
    
    def __verify(self, certs, msg):
        self.step.genStep("Add certificate: %s." % certs)
        self.page.addCustomCert(certs, '')
        
        self.step.genStep("Click on button Add.")
        self.page.be.button(ui_name=self.page.el['button add_dlg_add']).click()
        self.page.waitWaitingDialogInvisiable()
        
        self.step.genStep("Verify error '%s' is displayed." % msg)
        assert_equal(self.page.be.icon(attr=self.page.el['icon error'], ignore_hidden=True).text, msg)
        
        self.step.genStep("Click on button Cancel.")
        self.page.be.button(ui_name=self.page.el['button add_dlg_cancel'], section=self.page.el['text add_dlg_title']).click()
    
    def test_HTTPSCertificateValidations(self):
        # 10 Valid certificates
        # server_rsa_2048_dsa_sha224.crt
        # server_rsa_2048_dsa_sha256.crt
        # server_rsa_2048_ecdsa_sha224.crt
        # server_rsa_2048_ecdsa_sha256.crt
        # server_rsa_2048_ecdsa_sha384.crt
        # server_rsa_2048_ecdsa_sha512.crt
        # server_rsa_2048_rsa_sha224.crt
        # server_rsa_2048_rsa_sha256.crt
        # server_rsa_2048_rsa_sha384.crt
        # server_rsa_2048_rsa_sha512.crt
        
        # Failed to apply changes: Please verify if certificate is valid. 
        # Error: Error while processing certs.The certificate is not of type RSA
        for signature in self.signature:
            for hash in self.hash[:4]:
                if signature == 'dsa' and hash in ['sha384', 'sha512']: continue
                certs = ["ca_%s" % signature, 
                         "server_%s_%s_%s_%s" % (self.public_key[1], self.bits[1], signature, hash), 
                         "server_%s_%s_pkcs1" % (self.public_key[1], self.bits[1])]
                msg = self.page.el['text error_public_key']
                self.__verify(certs, msg)
        
        # Failed to apply changes: Please verify if certificate is valid. 
        # Error: Error while processing certs.Bits allowed for public key certificates should not be less than 2048.
        for signature in self.signature:
            for hash in self.hash[:4]:
                if signature == 'dsa' and hash in ['sha384', 'sha512']: continue
                certs = ["ca_%s" % signature, 
                         "server_%s_%s_%s_%s" % (self.public_key[0], self.bits[0], signature, hash), 
                         "server_%s_%s_pkcs1" % (self.public_key[0], self.bits[0])]
                msg = self.page.el['text error_bits']
                self.__verify(certs, msg)
        
        # Failed to apply changes: Please verify if certificate is valid. 
        # Error: Error while processing certs.We only support hash algorithms of sha512, sha384, sha256, sha224.
        for signature in self.signature:
            for hash in self.hash[4:]:
                if signature in ['dsa', 'ecdsa'] and hash == 'md5': continue
                certs = ["ca_%s" % signature, 
                         "server_%s_%s_%s_%s" % (self.public_key[0], self.bits[1], signature, hash), 
                         "server_%s_%s_pkcs1" % (self.public_key[0], self.bits[1])]
                msg = self.page.el['text error_hash']
                self.__verify(certs, msg)

        # Failed to apply changes: Please verify if certificate is valid. 
        # Error: Error while processing certs.The key and certificate are not compatible
        certs = ["ca_%s" % self.signature[0],
                 "server_%s_%s_%s_%s" % (self.public_key[0], self.bits[1],  self.signature[0], self.hash[0]), 
                 "server_%s_%s_pkcs1" % (self.public_key[0], self.bits[0])]
        msg = self.page.el['text error_imcompatible']
        self.__verify(certs, msg)
        
        # Failed to apply changes: Please verify if certificate is valid. 
        # Error: Error while processing certs.Error reading private key data: could be due to incorrect file format or incorrect passphrase Details:     error:0906A068:PEM routines:PEM_do_header:bad password read Key load error: could be due to incorrect file format or an incorrect passphrase
        certs = ["ca_%s" % self.signature[0],
                 "server_%s_%s_%s_%s" % (self.public_key[0], self.bits[1],  self.signature[0], self.hash[0]), 
                 "server_%s_%s_pkcs1_encryped_aes128" % (self.public_key[0], self.bits[1])]
        msg = self.page.el['text error_encryped']
        self.__verify(certs, msg)
        
        # Failed to apply changes: Please verify if certificate is valid. 
        # Error: Error while processing certs.Error reading certificate data Details:     error:0906D06C:PEM routines:PEM_read_bio:no start line X509 cert load error
        certs = ["ca_%s" % self.signature[1],
                 "server_%s_%s_%s_%s" % (self.public_key[0], self.bits[1],  self.signature[1], self.hash[3]), 
                 "server_%s_%s_pkcs1" % (self.public_key[0], self.bits[1])]
        msg = self.page.el['text error_empty']
        self.__verify(certs, msg)
    
    def tearDown(self):
        try:
            Logout().logout()
        except Exception as e:
            self.step.genWarning("Exception: %s" % e)
        finally:
            Sel().quit()
