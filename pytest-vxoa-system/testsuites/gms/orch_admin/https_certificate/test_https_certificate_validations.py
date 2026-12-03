import pytest
from api.common.gms_dependency import *

pytestmark = [
    pytest.mark.gms,
    pytest.mark.gms_orch_admin,
    pytest.mark.https_certificate,
    pytest.mark.test_https_certificate_validations
]
class TestHttpsCertificateValidations(unittest.TestCase):
    """
    sel-1357:Validations for uploading invalid certificates
    author: yizhang
    """
    def setUp(self):
        self.step = StepGenerator(self.__class__.__doc__)
        self.drive_data = LoadDriveData.getDriveData(os.path.dirname(__file__)+"/drivedata.csv")
        assert_true(Login().login())
        self.report = Httpscertificate()
        self.menu = Menu()
        self.menu.open(self.report.menu_nav[0], self.report.menu_nav[1])
        self.report.be.wait(15).until(self.report.be.ec.visibility_of_element_located(self.report.be.icon(attr=self.report.el['icon issuer']).xpath))
        self.key_files = self.drive_data['keyfiles']
        self.path = self.drive_data['path'][0]
        self.public_keys = ['server_rsa_', 'server_dsa_']
        self.bits = ['1024_', '2048_']
        self.signatures = ['rsa_', 'dsa_', 'ecdsa_']
        self.hashes = ['sha1', 'md5', 'sha224', 'sha256', 'sha384', 'sha512']
        self.org_issuer = self.report.be.icon(attr=self.report.el['icon issuer'],ignore_hidden=True).text
        self.org_issueto = self.report.be.icon(attr=self.report.el['icon issue_to'],ignore_hidden=True).text
        self.org_expiration = self.report.be.icon(attr=self.report.el['icon expiration'],ignore_hidden=True).text
    
    def test_HttpsCertificateValidations(self):
        # Only support public key algorithm of RSA
        for signature in [self.signatures[0], self.signatures[2]]:
            cert = self.public_keys[1] + self.bits[1] + signature
            key = self.public_keys[1] + self.bits[1] + 'pkcs1.key'
            interkey = "ca_" + signature.split('_')[0] + '.pem'
            for hash in self.hashes[3:]:
                cert_with_hash = cert + hash + '.crt'
                self.__uploadAndVerify([interkey, cert_with_hash, key], self.report.el['text err_pk'])
        
        # Only support bits more than 2048
        for signature in [self.signatures[0], self.signatures[2]]:
            cert = self.public_keys[0] + self.bits[0] + signature
            key = self.public_keys[0] + self.bits[0] + 'pkcs1.key'
            interkey = "ca_" + signature.split('_')[0] + '.pem'
            for hash in self.hashes[3:]:
                cert_with_hash = cert + hash + '.crt'
                self.__uploadAndVerify([interkey, cert_with_hash, key], self.report.el['text err_bits'])
        
        # Only support signature algorithms of RSA, ECDSA
        self.__uploadAndVerify(['ca_dsa.pem', 'server_rsa_2048_dsa_sha256.crt', 'server_rsa_2048_pkcs1.key'], self.report.el['text err_signature'])
        
        # Only support hash algorithms of SHA512, SHA384, SHA256
        for signature in [self.signatures[0], self.signatures[2]]:
            cert = self.public_keys[0] + self.bits[1] + signature
            key = self.public_keys[0] + self.bits[1] + 'pkcs1.key'
            interkey = "ca_" + signature.split('_')[0] + '.pem'
            for hash in self.hashes[:3]:
                if signature == 'ecdsa_' and hash == 'md5': continue
                cert_with_hash = cert + hash + '.crt'
                self.__uploadAndVerify([interkey, cert_with_hash, key], self.report.el['text err_hash'])
                    
        # Unsupported certificates: unmatched bits between certificate and private key
        self.__uploadAndVerify(['ca_rsa.pem', 'server_rsa_2048_rsa_sha384.crt', 'server_rsa_1024_pkcs1.key'], self.report.el['text err_unmatch'])
        
        # Unsupported certificates: encryped private key
        self.__uploadAndVerify(['ca_rsa.pem', 'server_rsa_2048_rsa_sha384.crt', 'server_rsa_2048_pkcs1_encryped_aes128.key'], self.report.el['text err_encryped'])
        
    def __uploadAndVerify(self, keys, exp_error):
        #self.step.genStep("Set Intermediate Certificate File: %s." % keys[0])
        self.step.genStep("Set Certificate File: %s." % keys[1])
        self.step.genStep("Set Private Key File: %s." % keys[2])
        #if keys[0] != '':
        #    self.report.be.uploadfile(ui_name=self.report.el['uploadfile def_inter_cert'], ignore_hidden=True).set(self.path + keys[0])
        if keys[1] != '':
            self.report.be.uploadfile(ui_name=self.report.el['uploadfile def_certfile'], ignore_hidden=True).set(self.path + keys[1])
        if keys[2] != '':
            self.report.be.uploadfile(ui_name=self.report.el['uploadfile def_keyfile'], ignore_hidden=True).set(self.path + keys[2])
        
        self.step.genStep("Click on button Upload.")
        self.report.be.button(ui_name=self.report.el['button def_upload'], ignore_hidden=True).click(1)
        self.report.waitWaitingDialogInvisiable()
        
        self.step.genStep("Verify error '%s' is displayed." % exp_error)
        act_error = self.report.be.icon(attr=self.report.el['icon error'], ignore_hidden=True).text
        assert_equal(act_error, exp_error)
        
        self.step.genStep("Click on button Cancel.")
        self.report.be.button(ui_name=self.report.el['button def_cancel'], ignore_hidden=True).click(1)
        
        self.step.genStep("Re-open dialog, verify error is gone and settings are not changed.")
        self.menu.open(self.report.menu_nav[0], self.report.menu_nav[1])
        self.report.be.wait(15).until(self.report.be.ec.visibility_of_element_located(self.report.be.icon(attr=self.report.el['icon issuer']).xpath))
        assert_false(self.report.be.icon(attr=self.report.el['icon error'], ignore_hidden=True).text)
        assert_equal(self.report.be.icon(attr=self.report.el['icon issuer'],ignore_hidden=True).text, self.org_issuer)
        assert_equal(self.report.be.icon(attr=self.report.el['icon issue_to'],ignore_hidden=True).text, self.org_issueto)
        assert_equal(self.report.be.icon(attr=self.report.el['icon expiration'],ignore_hidden=True).text, self.org_expiration)
    
    def tearDown(self):
        try:
            self.report.be.button(ui_name=self.report.el['button def_cancel'], ignore_hidden=True).click(1)
            Logout().logout()
        except Exception as e:
            self.step.genWarning("Exception: %s" % e)
        finally:
            Sel().quit()
