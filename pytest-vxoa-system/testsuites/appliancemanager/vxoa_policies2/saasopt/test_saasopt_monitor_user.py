import pytest
from api.common.apmgm_dependency import *

pytestmark = [
    pytest.mark.appliancemanager,
    pytest.mark.vxoa_policies2,
    pytest.mark.saasopt,
    pytest.mark.test_saasopt_monitor_user
]
class TestSaaSOptMonitorUser(unittest.TestCase):
    """
     Verify monitor user can not change any setting
    author : xjiang
    """
    def setUp(self):
        self.step = StepGenerator(self.__class__.__doc__)
        self.drive_data = LoadDriveData.getDriveData(os.path.dirname(__file__)+"/drivedata.csv")
        assert_true(Login().login(self.drive_data["monitor_user"][0], self.drive_data["monitor_user"][1]))
        self.saasopt = SaasOpt()
        
    def __verifyMonUser(self):
        saasopt = self.saasopt
        saasopt.be.button(ui_name = saasopt.el['button def_apply']).click()
        saasopt.waitWaitingDialogInvisiable()
        assert_true(saasopt.be.text(ui_name = saasopt.el['text monuser_err_msg']).is_displayed())
        saasopt.be.button(ui_name = saasopt.el['button refresh']).click(1)
        saasopt.waitWaitingDialogInvisiable()

    def test_saasopt_monitor_user(self):
        saasopt = self.saasopt
        self.step.genStep('Verify monitor user can not enable/disable SaaS Optimization')
        e_saasopt = saasopt.be.checkbox(ui_name = saasopt.el['checkbox def_enable_saas_opt'])
        saasopt_status_before = e_saasopt.value
        e_saasopt.set(not saasopt_status_before)
        self.__verifyMonUser()
        saasopt_status_after = e_saasopt.value
        assert_equal(saasopt_status_before, saasopt_status_after)

        self.step.genStep('Verify monitor user can not change RTT calculate interval')
        e_rtt_calc_int = saasopt.be.inputbox(ui_name = saasopt.el['inputbox def_rtt_calc_int'])
        rtt_calc_int_before = e_rtt_calc_int.value
        e_rtt_calc_int.set(int(rtt_calc_int_before) + 10 )
        self.__verifyMonUser()
        rtt_calc_int_after = e_rtt_calc_int.value
        assert_equal(rtt_calc_int_before, rtt_calc_int_after)

        self.step.genStep('Verify monitor user can not change Decrypt option')
        e_dont_decrypt = saasopt.be.radiobutton(ui_name = saasopt.el['radiobutton def_dont_decrypt'],
                                                ignore_hidden=True, axes="preceding-sibling")
        e_decrypt = saasopt.be.radiobutton(ui_name = saasopt.el['radiobutton def_decrypt'],
                                           ignore_hidden=True, axes="preceding-sibling")

        decrypt_opts = [e_dont_decrypt.value, e_decrypt.value]
        e = [x for x in [e_dont_decrypt, e_decrypt] if not x.value][0]
        e.set(True)
        if e == e_decrypt:
            saasopt.be.button(ui_name = saasopt.el['button approve']).click(1)
        self.__verifyMonUser()
        assert_false(e.value)

        self.step.genStep('Verify monitor user can not change Substitute CA option')
        e_builtin_ca = saasopt.be.radiobutton(ui_name = saasopt.el['radiobutton def_builtin_ca'],
                                              ignore_hidden=True, axes="preceding-sibling")
        e_custom_ca = saasopt.be.radiobutton(ui_name = saasopt.el['radiobutton def_custom_ca'],
                                             ignore_hidden=True, axes="preceding-sibling")
        builtin_ca_before = e_builtin_ca.value
        if not builtin_ca_before:
            e_builtin_ca.set(True)
        else:
            e_custom_ca.set(True)
            sslsubcerts_rest = saasopt.parseSslSubstituteCertRest()
            if len(sslsubcerts_rest['sslcert']['signing']) == 1:
                self.step.genStep('Need to upload CA cert file')
                saasopt.be.button(ui_name = saasopt.el['button def_upload_replace']).click()
                name = self.drive_data['ca_custom_file'][0]
                saasopt.be.uploadfile(ui_name = saasopt.el['uploadfile cert'],
                                      section = saasopt.el['section add_ssl_cert']).set(saasopt.path + name + '.pem')
                saasopt.be.uploadfile(ui_name = saasopt.el['uploadfile key'],
                                      section = saasopt.el['section add_ssl_cert']).set(saasopt.path + name + '.key')
                saasopt.be.inputbox(ui_name = saasopt.el['inputbox passphrase'],
                                    section = saasopt.el['section add_ssl_cert']).set(self.drive_data['passphrase'][0])
                saasopt.be.button(ui_name = saasopt.el['button add_cert'],
                                  section = saasopt.el['section add_ssl_cert']).click()
                saasopt.waitWaitingDialogInvisiable()
        self.__verifyMonUser()
        builtin_ca_after = e_builtin_ca.value
        assert_equal(builtin_ca_before, builtin_ca_after)

        self.step.genStep('Verify monitor user can not Download CA cert')
        e_builtin_ca_download = saasopt.be.button(ui_name = saasopt.el['button builtin_ca_download'],
                                                  section=saasopt.el['radiobutton def_builtin_ca'])
        e_custom_ca_download = saasopt.be.button(ui_name = saasopt.el['button custom_ca_download'],
                                                  section=saasopt.el['button def_upload_replace'])
        e = [x for x in [e_builtin_ca_download, e_custom_ca_download] if x.is_enabled()][0]
        e.click()
        saasopt.be.checkbox(ui_name = saasopt.el['checkbox download_key'],
                                section = saasopt.el['section cert_info']).set(False)
        saasopt.be.button(ui_name = saasopt.el['button ok'], section = saasopt.el['section cert_info']).click(2)
        assert_true(saasopt.be.text(ui_name = saasopt.el['text monuser_err_msg']).is_displayed())
        saasopt.be.button(ui_name = saasopt.el['button close'],
                          section = saasopt.el['section cert_info'],
                          ignore_hidden = True).click(2)

        self.step.genStep('Verify monitor user can not generate CSR')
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
        self.step.genInfo('Click Generate')
        saasopt.be.button(ui_name = saasopt.el['button generate']).click()
        assert_true(saasopt.be.text(ui_name = saasopt.el['text monuser_err_msg']).is_displayed())
        saasopt.be.button(ui_name = saasopt.el['button close'],
                          section = saasopt.el['section cert_info'],
                          ignore_hidden = True).click(2)

    def tearDown(self):
        try:
            Logout().logout()
        except Exception as e:
            self.step.genWarning("Exception: %s" % e)
        finally:
            Sel().quit()

