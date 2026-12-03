import pytest
from api.common.apmgm_dependency import *
from OpenSSL import crypto

pytestmark = [
    pytest.mark.appliancemanager,
    pytest.mark.vxoa_policies2,
    pytest.mark.saasopt,
    pytest.mark.test_saasopt_gen_csr
]
class TestSaaSOptGenCSR(unittest.TestCase):
    """
    Verify user can Generate CSR by entering Cert information
    author : xjiang
    """
    def setUp(self):
        self.step = StepGenerator(self.__class__.__doc__)
        self.drive_data = LoadDriveData.getDriveData(os.path.dirname(__file__)+"/drivedata.csv")
        assert_true(Login().login())
        self.saasopt = SaasOpt()

    def __rmCsrFiles(self):
        self.step.genStep('Clear cert and key files')
        files = glob.glob(os.environ['HOME'] + '/Downloads/' +
                          self.drive_data['downloaded_csr_filename'][0] + '.*')
        for f in files:
            os.remove(f)

    def test_saasopt_gen_csr(self):
        saasopt = self.saasopt
        self.__rmCsrFiles()
        self.step.genStep('Click Generate Certificate Signing Request (CSR) button')
        time.sleep(10)
        saasopt.be.button(ui_name = saasopt.el['button def_gen_csr']).click()
        self.step.genStep('Enter Cert Information')
        csr_cn = genRandomChar("alphabet", 8)
        saasopt.be.inputbox(ui_name = saasopt.el['inputbox common_name']).set(csr_cn)
        csr_c = genRandomChar("alphabet", 2).upper()
        saasopt.be.inputbox(ui_name = saasopt.el['inputbox country']).set(csr_c)
        csr_st = genRandomChar("alphabet", 8)
        saasopt.be.inputbox(ui_name = saasopt.el['inputbox state']).set(csr_st)
        csr_l = genRandomChar("alphabet", 8)
        saasopt.be.inputbox(ui_name = saasopt.el['inputbox city']).set(csr_l)
        csr_o = genRandomChar("alphabet", 8)
        saasopt.be.inputbox(ui_name = saasopt.el['inputbox organization']).set(csr_o)
        csr_ou = genRandomChar("alphabet", 8)
        saasopt.be.inputbox(ui_name = saasopt.el['inputbox organization_unit']).set(csr_ou)
        csr_en_opt = random.choice(['yes', 'no'])
        saasopt.be.radiobutton(ui_name = saasopt.el['radiobutton encrypt_%s' % csr_en_opt],
                               ignore_hidden = True, axes="preceding-sibling").set(True)
        if saasopt.be.radiobutton(ui_name = saasopt.el['radiobutton encrypt_yes'],
                                  ignore_hidden = True, axes="preceding-sibling").value:
            saasopt.be.inputbox(ui_name = saasopt.el['inputbox passphrase'],
                                    section = saasopt.el['section cert_info']).set(self.drive_data['passphrase'][0])
        self.step.genStep('Click Generate')
        saasopt.be.button(ui_name = saasopt.el['button generate']).click()
        self.step.genStep('Save the Cert and Key file')
        saasopt.be.inputbox(ui_name = saasopt.el['inputbox filename'], ignore_hidden = True,
                            section = saasopt.el['section save_cert']).set(self.drive_data['downloaded_csr_filename'][0] + '.csr')
        saasopt.be.button(ui_name = saasopt.el['button save'], section = saasopt.el['section save_cert']).click()
        assert_true(waitDownloadFinished(os.environ['HOME'] + '/Downloads/' +
                                         self.drive_data['downloaded_csr_filename'][0] + '.csr'),'Downloading timeout')
        saasopt.be.inputbox(ui_name = saasopt.el['inputbox filename'], ignore_hidden = True,
                            section = saasopt.el['section save_key']).set(self.drive_data['downloaded_csr_filename'][0] + '.key')
        saasopt.be.button(ui_name = saasopt.el['button save'], section = saasopt.el['section save_key']).click()
        assert_true(waitDownloadFinished(os.environ['HOME'] + '/Downloads/' +
                                         self.drive_data['downloaded_csr_filename'][0] + '.key'),'Downloading timeout')
        self.step.genStep('Verify the certificate information')
        csr = crypto.load_certificate_request(crypto.FILETYPE_PEM, file(os.environ['HOME'] + '/Downloads/' +
                                                                 self.drive_data['downloaded_csr_filename'][0] + '.csr').read())
        subject = csr.get_subject()
        components = dict(subject.get_components())
        self.step.genInfo('Extracted certificate information from CSR file %s' % components)
        assert_equal(csr_cn, components['CN'])
        assert_equal(csr_c, components['C'])
        assert_equal(csr_st, components['ST'])
        assert_equal(csr_l, components['L'])
        assert_equal(csr_o, components['O'])
        assert_equal(csr_ou, components['OU'])

    def tearDown(self):
        try:
            Logout().logout()
        except Exception as e:
            self.step.genWarning("Exception: %s" % e)
        finally:
            Sel().quit()
