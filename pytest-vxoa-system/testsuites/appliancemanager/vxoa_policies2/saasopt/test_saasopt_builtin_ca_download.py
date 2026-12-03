import pytest
from api.common.apmgm_dependency import *
import os, glob
from OpenSSL import crypto

pytestmark = [
    pytest.mark.appliancemanager,
    pytest.mark.vxoa_policies2,
    pytest.mark.saasopt,
    pytest.mark.test_saasopt_builtin_ca_download
]
class TestSaaSOptBuiltinCADownload(unittest.TestCase):
    """
    Verify the Download functions for built-in cert
    author : xjiang
    """
    def setUp(self):
        self.step = StepGenerator(self.__class__.__doc__)
        self.drive_data = LoadDriveData.getDriveData(os.path.dirname(__file__)+"/drivedata.csv")
        assert_true(Login().login())
        self.saasopt = SaasOpt()

    def __verifyStatus(self, btn):
        saasopt = self.saasopt
        self.step.genStep('Verify the buttons enabled : %s' % btn)
        assert_equal(btn, saasopt.be.button(ui_name = saasopt.el['button def_apply']).is_enabled())
        assert_equal(btn, saasopt.be.button(ui_name = saasopt.el['button def_cancel']).is_enabled())

    def __download(self, key, encrypt = True):
        self.__rmCertFiles()
        saasopt = self.saasopt
        saasopt.be.button(ui_name = saasopt.el['button builtin_ca_download'],
                          section=saasopt.el['radiobutton def_builtin_ca']).click()
        saasopt.be.checkbox(ui_name = saasopt.el['checkbox download_key'],
                                section = saasopt.el['section cert_info']).set(key)
        if key:
            if encrypt:
                saasopt.be.radiobutton(ui_name = saasopt.el['radiobutton encrypt_yes'],
                                       ignore_hidden = True, axes="preceding-sibling").set(True)
                self.step.genStep('Verify the OK button is disabled when Encrypt is Yes but passphrase is empty')
                assert_false(saasopt.be.button(ui_name = saasopt.el['button ok'],
                                               section = saasopt.el['section cert_info']).is_enabled())
                saasopt.be.inputbox(ui_name = saasopt.el['inputbox passphrase'],
                                    section = saasopt.el['section cert_info']).set(self.drive_data['passphrase'][0])
            else:
                saasopt.be.radiobutton(ui_name = saasopt.el['radiobutton encrypt_no'],
                                       ignore_hidden = True, axes="preceding-sibling").set(True)
                self.step.genStep('Verify Passphrase is disabled')
                assert_false(saasopt.be.inputbox(ui_name = saasopt.el['inputbox passphrase'],
                                                 section = saasopt.el['section cert_info']).is_enabled())
        else:
            self.step.genStep('Verify encrypt options, passphrase are disabled')
            assert_false(saasopt.be.radiobutton(ui_name = saasopt.el['radiobutton encrypt_yes'],
                                                ignore_hidden = True, axes="preceding-sibling").is_enabled())
            assert_false(saasopt.be.radiobutton(ui_name = saasopt.el['radiobutton encrypt_no'],
                                                ignore_hidden = True, axes="preceding-sibling").is_enabled())
            assert_false(saasopt.be.inputbox(ui_name = saasopt.el['inputbox passphrase'],
                                             section = saasopt.el['section cert_info']).is_enabled())
        saasopt.be.button(ui_name = saasopt.el['button ok'], section = saasopt.el['section cert_info']).click()
        saasopt.be.inputbox(ui_name = saasopt.el['inputbox filename'], ignore_hidden = True,
                            section = saasopt.el['section save_cert']).set(self.drive_data['downloaded_builtin_cert_filename'][0] + '.cer')
        saasopt.be.button(ui_name = saasopt.el['button save'], section = saasopt.el['section save_cert']).click()
        assert_true(waitDownloadFinished(os.environ['HOME'] + '/Downloads/' +
                                         self.drive_data['downloaded_builtin_cert_filename'][0] + '.cer'), 'Downloading timeout')
        if key:
            saasopt.be.inputbox(ui_name = saasopt.el['inputbox filename'], ignore_hidden = True,
                                section = saasopt.el['section save_key']).set(self.drive_data['downloaded_builtin_cert_filename'][0] + '.key')
            saasopt.be.button(ui_name = saasopt.el['button save'], section = saasopt.el['section save_key']).click()
            assert_true(waitDownloadFinished(os.environ['HOME'] + '/Downloads/' +
                                             self.drive_data['downloaded_builtin_cert_filename'][0] + '.key'), 'Downloading timeout')

        self.step.genStep('Verify the cert file with openssl and REST API')
        assert_equal(self.__getCertSN(self.drive_data['downloaded_builtin_cert_filename'][0] + '.cer'),
                     int(saasopt.getBuiltinCertSN(), 16))

    def __rmCertFiles(self):
        self.step.genStep('Clear cert and key files')
        files = glob.glob(os.environ['HOME'] + '/Downloads/' +
                          self.drive_data['downloaded_builtin_cert_filename'][0] + '.*')
        for f in files:
            os.remove(f)

    def __getCertSN(self, certfile):
        cert = crypto.load_certificate(crypto.FILETYPE_PEM, file(os.environ['HOME'] + '/Downloads/' + certfile).read())
        return cert.get_serial_number()


    def test_saasopt_builtin_ca_download(self):

        saasopt = self.saasopt
        time.sleep(10)
        e_builtin_ca = saasopt.be.radiobutton(ui_name = saasopt.el['radiobutton def_builtin_ca'],
                                              ignore_hidden=True, axes="preceding-sibling")
        if not e_builtin_ca.value:
            e.set(True)
            saasopt.be.button(ui_name = saasopt.el['button def_apply']).click()
            saasopt.waitWaitingDialogInvisiable()

        self.step.genStep('Download CA cert with encrypt key')
        self.__download(True, True)

        self.step.genStep('Download CA cert with key non-encrypted')
        self.__download(True, False)

        self.step.genStep('Download CA cert without key')
        self.__download(False, False)

    def tearDown(self):
        try:
            Logout().logout()
        except Exception as e:
            self.step.genWarning("Exception: %s" % e)
        finally:
            Sel().quit()
