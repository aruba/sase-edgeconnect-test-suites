import pytest
from api.common.apmgm_dependency import *
import os, glob
from OpenSSL import crypto
from datetime import datetime

pytestmark = [
    pytest.mark.appliancemanager,
    pytest.mark.vxoa_policies2,
    pytest.mark.saasopt,
    pytest.mark.test_saasopt_custom_ca
]
class TestSaaSOptCustomCA(unittest.TestCase):
    """
    sel-784:Verify custom CA cert functions
    author : xjiang
    """
    def setUp(self):
        self.step = StepGenerator(self.__class__.__doc__)
        self.drive_data = LoadDriveData.getDriveData(os.path.dirname(__file__)+"/drivedata.csv")
        assert_true(Login().login())
        self.saasopt = SaasOpt()

    def __rmCertFiles(self):
        self.step.genStep('Clear cert and key files')
        files = glob.glob(os.environ['HOME'] + '/Downloads/' + '*.pem')
        files.extend(glob.glob(os.environ['HOME'] + '/Downloads/' + '*.key'))
        for f in files:
            os.remove(f)

    def test_saasopt_custom_ca(self):

        saasopt = self.saasopt
        self.__rmCertFiles()
        time.sleep(10)
        self.step.genStep('Verify user can upload and replace Custom CA')
        e_custom_ca = saasopt.be.radiobutton(ui_name = saasopt.el['radiobutton def_custom_ca'],
                                             ignore_hidden=True, axes="preceding-sibling")
        if not e_custom_ca.value:
            e_custom_ca.set(True)
        self.step.genStep('Upload the 1 CA cert and kye files')
        for i in [0, 1]:
            saasopt.be.button(ui_name = saasopt.el['button def_upload_replace']).click()
            name = self.drive_data['ca_custom_file'][i]
            saasopt.be.uploadfile(ui_name = saasopt.el['uploadfile cert'],
                                  section = saasopt.el['section add_ssl_cert']).set(saasopt.path + name + '.pem')
            saasopt.be.uploadfile(ui_name = saasopt.el['uploadfile key'],
                                  section = saasopt.el['section add_ssl_cert']).set(saasopt.path + name + '.key')
            saasopt.be.inputbox(ui_name = saasopt.el['inputbox passphrase'],
                                section = saasopt.el['section add_ssl_cert']).set(self.drive_data['passphrase'][0])
            saasopt.be.button(ui_name = saasopt.el['button add_cert'],
                              section = saasopt.el['section add_ssl_cert']).click()
            saasopt.waitWaitingDialogInvisiable()
            self.saasopt.be.button(ui_name = self.saasopt.el['button def_apply']).click()
            self.saasopt.waitWaitingDialogInvisiable()
            assert_true(saasopt.be.text(ui_name=saasopt.el['text successful_msg']).is_displayed())
            time.sleep(2)
        self.step.genStep('Verify the Custom CA properties are correct')
        cert = crypto.load_certificate(crypto.FILETYPE_PEM, file(saasopt.path +
                                                                 self.drive_data['ca_custom_file'][1] + '.pem').read())

        self.step.genInfo('Verify issuer from the cert file is equal to the one from REST')
        issuer = saasopt.getCustomCACert()['issuer']
        assert_equal(issuer, dict(cert.get_issuer().get_components())['CN'])

        self.step.genInfo('Verify issue to from the cert file is equal to the one from REST')
        issue_to = saasopt.getCustomCACert()['subject']
        assert_equal(issue_to, dict(cert.get_subject().get_components())['CN'])

        self.step.genInfo('Verify expiration date from the cert file is equal to the one from REST')
        expiration = datetime.strptime(saasopt.getCustomCACert()['valid_to'], '%b %d %X %Y %Z')
        exp_fromfile = datetime.strptime(cert.get_notAfter()[:14], '%Y%m%d%H%M%S')
        assert_equal(expiration, exp_fromfile)

        self.step.genStep('Verify user can download custom CA cert')
        saasopt.be.button(ui_name = saasopt.el['button custom_ca_download'],
                          section = saasopt.el['button def_upload_replace']).click()
        self.step.genInfo('Download the custom CA cert files')
        saasopt.be.checkbox(ui_name = saasopt.el['checkbox download_key'],
                            section = saasopt.el['section cert_info']).set(True)
        saasopt.be.radiobutton(ui_name = saasopt.el['radiobutton encrypt_yes'],
                               ignore_hidden = True, axes="preceding-sibling").set(True)
        saasopt.be.inputbox(ui_name = saasopt.el['inputbox passphrase'],
                            section = saasopt.el['section cert_info']).set(self.drive_data['passphrase'][0])
        saasopt.be.button(ui_name = saasopt.el['button ok'], section = saasopt.el['section cert_info']).click()
        saasopt.be.inputbox(ui_name = saasopt.el['inputbox filename'], ignore_hidden = True,
                            section = saasopt.el['section save_cert']).set(self.drive_data['downloaded_custom_ca_filename'][0] + '.pem')
        saasopt.be.button(ui_name = saasopt.el['button save'], section = saasopt.el['section save_cert']).click()
        assert_true(waitDownloadFinished(os.environ['HOME'] + '/Downloads/' +
                                         self.drive_data['downloaded_custom_ca_filename'][0] + '.pem'), 'Downloading timeout')
        saasopt.be.inputbox(ui_name = saasopt.el['inputbox filename'], ignore_hidden = True,
                            section = saasopt.el['section save_key']).set(self.drive_data['downloaded_custom_ca_filename'][0] + '.key')
        saasopt.be.button(ui_name = saasopt.el['button save'], section = saasopt.el['section save_key']).click()
        assert_true(waitDownloadFinished(os.environ['HOME'] + '/Downloads/' +
                                         self.drive_data['downloaded_custom_ca_filename'][0] + '.key'), 'Downloading timeout')
        cert = crypto.load_certificate(crypto.FILETYPE_PEM, file(os.environ['HOME'] + '/Downloads/' +
                                       self.drive_data['downloaded_custom_ca_filename'][0] + '.pem').read())
        self.step.genInfo('Verify the issuer from downloaded CA cert is equal to the one from REST')
        assert_equal(issuer, dict(cert.get_issuer().get_components())['CN'])

        self.step.genInfo('Verify issue to from the cert file is equal to the one from REST')
        assert_equal(issue_to, dict(cert.get_subject().get_components())['CN'])

        self.step.genInfo('Verify expiration date from the cert file is equal to the one from REST')
        exp_fromfile = datetime.strptime(cert.get_notAfter()[:14], '%Y%m%d%H%M%S')
        assert_equal(expiration, exp_fromfile)
    
        self.step.genStep('Delete the custom CA cert')
        saasopt.be.button(ui_name = saasopt.el['button def_delete']).click()
        saasopt.be.button(ui_name = saasopt.el['button def_apply']).click()
        saasopt.waitWaitingDialogInvisiable()
        assert_true(saasopt.be.text(ui_name=saasopt.el['text successful_msg']).is_displayed())
        self.step.genStep('Verify built in CA is enabled')
        assert_true(saasopt.parseSslSubstituteCertRest()['enable']['config']['builtin_signing'])
        self.step.genStep('Verify the custom CA file has been deleted')
        assert_false(saasopt.getCustomCACert())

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

