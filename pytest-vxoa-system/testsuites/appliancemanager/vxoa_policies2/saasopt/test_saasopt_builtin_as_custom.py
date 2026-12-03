import pytest
from api.common.apmgm_dependency import *
import os, glob
from OpenSSL import crypto

pytestmark = [
    pytest.mark.appliancemanager,
    pytest.mark.vxoa_policies2,
    pytest.mark.saasopt,
    pytest.mark.test_saasopt_builtin_as_custom
]
class TestSaaSOptBuiltinAsCustom(unittest.TestCase):
    """
    Verify user cannot download a built-in CA Cert and upload it as Custom cert
    author : xjiang
    """
    def setUp(self):
        self.step = StepGenerator(self.__class__.__doc__)
        self.drive_data = LoadDriveData.getDriveData(os.path.dirname(__file__)+"/drivedata.csv")
        assert_true(Login().login())
        self.saasopt = SaasOpt()
        self.filename =  os.environ['HOME'] + '/Downloads/' + self.drive_data['downloaded_builtin_cert_filename'][0]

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
        assert_true(waitDownloadFinished(self.filename + '.cer'), 'Downloading timeout')
        if key:
            saasopt.be.inputbox(ui_name = saasopt.el['inputbox filename'], ignore_hidden = True,
                                section = saasopt.el['section save_key']).set(self.drive_data['downloaded_builtin_cert_filename'][0] + '.key')
            saasopt.be.button(ui_name = saasopt.el['button save'], section = saasopt.el['section save_key']).click()
            assert_true(waitDownloadFinished(self.filename + '.key'), 'Downloading timeout')
        self.step.genStep('Verify the cert file with openssl and REST API')
        assert_equal(self.__getCertSN(self.filename + '.cer'),
                     int(saasopt.getBuiltinCertSN(), 16))

    def __rmCertFiles(self):
        self.step.genStep('Clear cert and key files')
        files = glob.glob(self.filename + '.*')
        for f in files:
            os.remove(f)

    def __getCertSN(self, certfile):
        cert = crypto.load_certificate(crypto.FILETYPE_PEM, file(certfile).read())
        return cert.get_serial_number()

    def test_saasopt_builtin_as_custom(self):

        saasopt = self.saasopt
        time.sleep(10)
        e_builtin_ca = saasopt.be.radiobutton(ui_name = saasopt.el['radiobutton def_builtin_ca'],
                                              ignore_hidden=True, axes="preceding-sibling")
        if not e_builtin_ca.value:
            e.set(True)
            saasopt.be.button(ui_name = saasopt.el['button def_apply']).click()
            saasopt.waitWaitingDialogInvisiable()

        self.step.genStep('Download CA cert with key non-encrypted')
        self.__download(True, False)

        self.step.genStep('Switch to Custome CA')
        e_custom_ca = saasopt.be.radiobutton(ui_name = saasopt.el['radiobutton def_custom_ca'],
                                             ignore_hidden=True, axes="preceding-sibling")
        e_custom_ca.set(True)
        self.step.genStep('Upload the downloaded builtin CA cert and kye files')
        saasopt.be.button(ui_name = saasopt.el['button def_upload_replace']).click()
        name = self.drive_data['ca_custom_file'][0]
        saasopt.be.uploadfile(ui_name = saasopt.el['uploadfile cert'],
                              section = saasopt.el['section add_ssl_cert']).set(self.filename + '.cer')
        saasopt.be.uploadfile(ui_name = saasopt.el['uploadfile key'],
                              section = saasopt.el['section add_ssl_cert']).set(self.filename + '.key')
        saasopt.be.button(ui_name = saasopt.el['button add_cert'],
                          section = saasopt.el['section add_ssl_cert']).click()
        saasopt.waitWaitingDialogInvisiable()
        self.step.genStep('Apply the changes')
        saasopt.be.button(ui_name = saasopt.el['button def_apply']).click()
        saasopt.waitWaitingDialogInvisiable()
        self.step.genStep('Verify the err msg %s' % saasopt.el['text failed_cs_same_as_builtin_msg'])
        assert_true(saasopt.be.text(ui_name = saasopt.el['text failed_cs_same_as_builtin_msg']).is_displayed())
        saasopt.be.button(ui_name = saasopt.el['button def_cancel']).click()
        saasopt.waitWaitingDialogInvisiable()

    def tearDown(self):
        try:
            if not self.saasopt.be.radiobutton(ui_name = self.saasopt.el['radiobutton def_builtin_ca'],
                                        ignore_hidden=True, axes="preceding-sibling").value:
                self.saasopt.be.radiobutton(ui_name = self.saasopt.el['radiobutton def_builtin_ca'],
                                        ignore_hidden=True, axes="preceding-sibling").set(True)
                self.saasopt.be.button(ui_name = self.saasopt.el['button def_apply']).click()
                self.saasopt.waitWaitingDialogInvisiable()
            Logout().logout()
        except Exception as e:
            self.step.genWarning("Exception: %s" % e)
        finally:
            Sel().quit()
