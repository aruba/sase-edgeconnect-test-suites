import pytest
from api.common.gms_dependency import *

pytestmark = [
    pytest.mark.gms,
    pytest.mark.gms_administration,
    pytest.mark.httpscertificatetab,
    pytest.mark.test_httpscertificatetab_edit_validation
]
class TestHTTPSCertificateTabEditValidation(unittest.TestCase):
    """
    Validations for HTTPS Certificates tab Edit dialog
    author: yizhang
    """
    def setUp(self):
        self.step = StepGenerator(self.__class__.__doc__)
        self.drive_data = LoadDriveData.getDriveData(os.path.dirname(__file__)+"/drivedata.csv")
        assert_true(Login().login())
        self.tree = DynaTree()
        self.app = ApMgmGlobals.getAppliance()
        self.app_name = self.app['mgmt_addr'] + ' ' + '(' + self.app['name'].upper() + ')'
        self.tree.select(self.app_name)
        self.menu = Menu()
        self.report = HTTPSCertificateTab()
        self.report.tgel = self.report.be.el['gms_templates_https_certificate']
        self.report.vel = self.report.be.el['vxoa_admin_https_certificate']
        self.common_el = self.report.be.el['common_element']
        self.menu.open(self.report.menu_nav[0],self.report.menu_nav[1])
        
    def test_HTTPSCertificateTabEditValidation(self):
        self.step.genStep("click edit icon")
        self.report.tb.select(row=1,column=self.report.el['table edit'],click=10)
        self.edit_sec = self.report.be.icon(attr=self.common_el['icon edit_dialog'], attr_partial=False)
        self.edit_section = self.edit_sec.xpath
        self.public_key = ['rsa', 'dsa']
        self.bits = ['1024', '2048']
        self.signature = ['rsa', 'ecdsa', 'dsa']
        self.hash = ['sha256', 'sha384', 'sha512', 'sha224', 'sha1', 'md5']
        
        # 6 Valid certificates
        # server_rsa_2048_ecdsa_sha256.crt
        # server_rsa_2048_ecdsa_sha384.crt
        # server_rsa_2048_ecdsa_sha512.crt
        # server_rsa_2048_rsa_sha256.crt
        # server_rsa_2048_rsa_sha384.crt
        # server_rsa_2048_rsa_sha512.crt
        
        # Failed to add certificate: Please verify if certificate is valid.
        # Error: Message: We only support public key algorithm of RSA.
        for signature in self.signature[:2]:
            for hash in self.hash[:3]:
                certs = ["ca_%s" % signature, 
                         "server_%s_%s_%s_%s" % (self.public_key[1], self.bits[1], signature, hash), 
                         "server_%s_%s_pkcs1" % (self.public_key[1], self.bits[1])]
                msg = self.report.tgel['text error_public_key']
                self.__verify(certs, msg)
        
        # Failed to add certificate: Please verify if certificate is valid.
        # Error: Message: Bits allowed for public key certificates should not be less than 2048.
        for signature in self.signature[:2]:
            for hash in self.hash[:3]:
                certs = ["ca_%s" % signature, 
                         "server_%s_%s_%s_%s" % (self.public_key[0], self.bits[0], signature, hash), 
                         "server_%s_%s_pkcs1" % (self.public_key[0], self.bits[0])]
                msg = self.report.tgel['text error_bits']
                self.__verify(certs, msg)
        
        # Failed to add certificate: Please verify if certificate is valid.
        # Error: Message: We only support signature algorithms of RSA, ECDSA.
        certs = ["ca_%s" % self.signature[2], 
                 "server_%s_%s_%s_%s" % (self.public_key[0], self.bits[1], self.signature[2], self.hash[0]), 
                 "server_%s_%s_pkcs1" % (self.public_key[0], self.bits[1])]
        msg = self.report.tgel['text error_signature']
        self.__verify(certs, msg)
        
        # Failed to add certificate: Please verify if certificate is valid.
        # Error: Message: We only support hash algorithms of SHA512, SHA384, SHA256.
        for signature in self.signature[:2]:
            for hash in self.hash[3:]:
                if signature == 'ecdsa' and hash == 'md5': continue
                certs = ["ca_%s" % signature, 
                         "server_%s_%s_%s_%s" % (self.public_key[0], self.bits[1], signature, hash), 
                         "server_%s_%s_pkcs1" % (self.public_key[0], self.bits[1])]
                msg = self.report.tgel['text error_hash']
                self.__verify(certs, msg)
        
        # Failed to add certificate: Please verify if certificate is valid.
        # Error: Message: Unable to verify that key matches certificate.
        certs = ["ca_%s" % self.signature[0],
                 "server_%s_%s_%s_%s" % (self.public_key[0], self.bits[1],  self.signature[0], self.hash[0]), 
                 "server_%s_%s_pkcs1" % (self.public_key[0], self.bits[0])]
        msg = self.report.tgel['text error_imcompatible']
        self.__verify(certs, msg)
        
        certs = ["ca_%s" % self.signature[0],
                 "server_%s_%s_%s_%s" % (self.public_key[0], self.bits[1],  self.signature[0], self.hash[0]), 
                 "server_%s_%s_pkcs1_encryped_aes128" % (self.public_key[0], self.bits[1])]
        msg = self.report.tgel['text error_imcompatible']
        self.__verify(certs, msg, genRandomChar("alphabet", 8))
        
        # Failed to add certificate: Please verify if certificate is valid.
        # Error: Message: Unable to find certificate start string '-----' in the file
        certs = ["ca_%s" % self.signature[1],
                 "server_%s_%s_%s_%s" % (self.public_key[0], self.bits[1],  self.signature[2], self.hash[2]), 
                 "server_%s_%s_pkcs1" % (self.public_key[0], self.bits[1])]
        msg = self.report.tgel['text error_empty']
        self.__verify(certs, msg)
        
        # Failed to add certificate: Please verify if certificate is valid.
        # Error: Message: This key is encrypted
        certs = ["ca_%s" % self.signature[0],
                 "server_%s_%s_%s_%s" % (self.public_key[0], self.bits[1],  self.signature[0], self.hash[0]), 
                 "server_%s_%s_pkcs1_encryped_aes128" % (self.public_key[0], self.bits[1])]
        msg = self.report.tgel['text error_encryped']
        self.__verify(certs, msg)
        
    def __verify(self, certs, msg, passphrase=''):
        self.step.genStep("Add certificate: %s." % certs)
        self.report.addCustomCert(certs, passphrase)
        
        self.step.genStep("Click on button Add.")
        self.report.be.button(ui_name=self.report.vel['button add_dlg_add']).click()
        self.report.waitWaitingDialogInvisiable()
        
        self.step.genStep("Verify error '%s' is displayed." % msg)
        assert_equal(self.report.be.icon(attr=self.report.vel['icon error'], ignore_hidden=True).text, msg)
        
        self.step.genStep("Click on button Cancel.")
        self.report.be.button(ui_name=self.report.vel['button add_dlg_cancel'], section=self.report.vel['text add_dlg_title']).click()
        
    def tearDown(self):
        try:
            self.report.be.button(ui_name=self.common_el['button close_dialog'], section=self.edit_section).click()
            Logout().logout()
        except Exception as e:
            self.step.genWarning("Exception: %s" % e)
        finally:
            Sel().quit()
