import pytest
from api.common.apmgm_dependency import *
import copy

pytestmark = [
    pytest.mark.appliancemanager,
    pytest.mark.vxoa_policies2,
    pytest.mark.saasopt,
    pytest.mark.test_saasopt_cancel
]
class TestSaaSOptCancel(unittest.TestCase):
    """
    Verify Cancel functions of SaaS Optimization page
    author : xjiang
    """
    def setUp(self):
        self.step = StepGenerator(self.__class__.__doc__)
        self.drive_data = LoadDriveData.getDriveData(os.path.dirname(__file__)+"/drivedata.csv")
        assert_true(Login().login())
        self.saasopt = SaasOpt()

    def __verifyStatus(self, btn):
        saasopt = self.saasopt
        assert_equal(btn, saasopt.be.button(ui_name = saasopt.el['button def_apply']).is_enabled())
        assert_equal(btn, saasopt.be.button(ui_name = saasopt.el['button def_cancel']).is_enabled())

    def test_saasopt_cancel(self):
        saasopt = self.saasopt
        time.sleep(5)
        self.step.genStep('Verify user can  cancel %s' % saasopt.el['checkbox def_enable_saas_opt'])
        saasopt_status = saasopt.be.checkbox(ui_name = saasopt.el['checkbox def_enable_saas_opt']).value
        self.step.genInfo('Current saas opt status: %s' % saasopt_status)
        saasopt.be.checkbox(ui_name = saasopt.el['checkbox def_enable_saas_opt']).set(not saasopt_status)
        self.__verifyStatus(True)
        saasopt.be.button(ui_name = saasopt.el['button def_cancel']).click(1)
        saasopt.waitWaitingDialogInvisiable()
        self.__verifyStatus(False)
        saasopt_status_cancelled = saasopt.be.checkbox(ui_name = saasopt.el['checkbox def_enable_saas_opt']).value
        assert_equal(saasopt_status, saasopt_status_cancelled)
        assert_equal(saasopt_status_cancelled, saasopt.parseCloudApplicationsConfRest()['enable'])
        
        self.step.genStep('Verify user can  cancel %s' % saasopt.el['inputbox def_rtt_calc_int'])
        rtt_calc_int = saasopt.be.inputbox(ui_name = saasopt.el['inputbox def_rtt_calc_int']).value
        rtt_calc_int_range = saasopt.getRttCalcIntRange()
        saasopt.be.inputbox(ui_name = saasopt.el['inputbox def_rtt_calc_int']).set(random.randint(rtt_calc_int_range[0],rtt_calc_int_range[1]))
        self.__verifyStatus(True)
        saasopt.be.button(ui_name = saasopt.el['button def_cancel']).click(1)
        saasopt.waitWaitingDialogInvisiable()
        self.__verifyStatus(False)
        rtt_calc_int_cancelled =  saasopt.be.inputbox(ui_name = saasopt.el['inputbox def_rtt_calc_int']).value
        assert_equal(rtt_calc_int, rtt_calc_int_cancelled)
        assert_equal(int(rtt_calc_int_cancelled), saasopt.parseCloudApplicationsConfRest()['rtt_interval'])

        self.step.genStep('Verify user can  cancel applications settings')
        if not saasopt.be.checkbox(ui_name = saasopt.el['checkbox def_enable_saas_opt']).value:
            saasopt.be.checkbox(ui_name = saasopt.el['checkbox def_enable_saas_opt']).set(True)
            saasopt.be.button(ui_name = saasopt.el['button def_apply']).click(1)
            saasopt.waitWaitingDialogInvisiable()
        self.step.genInfo('Select 2 apps randomly')
        exp_rows = []
        apps = saasopt.tb.data()
        rows = random.sample(list(range(len(apps))), 2)
        rtts = random.sample(list(range(1,1000, 10)), 2)
        self.step.genInfo('Change 1 app settings and apply')
        saasopt.be.inputbox(ui_name = saasopt.el['inputbox def_search']).set(apps[rows[0]][0])
        saasopt.tb.set(row = apps[rows[0]][0],  value={'Optimize':True, 'Advertise':True, 'RTT Threshold':rtts[0]})
        saasopt.be.button(ui_name = saasopt.el['button def_apply']).click(1)
        saasopt.waitWaitingDialogInvisiable()
        Sel().refresh()
        time.sleep(5)
        exp_rows = saasopt.tb.data()
        self.step.genInfo('Change another app settings and cancel')
        saasopt.be.inputbox(ui_name = saasopt.el['inputbox def_search']).set(apps[rows[1]][0])
        exp_rows_filtered = saasopt.tb.data()
        saasopt.tb.set(row = apps[rows[1]][0],  value={'Optimize':not apps[rows[1]][1], 'Advertise':not apps[rows[1]][2], 'RTT Threshold':rtts[1]})
        self.__verifyStatus(True)
        saasopt.be.button(ui_name = saasopt.el['button def_cancel']).click(1)
        saasopt.waitWaitingDialogInvisiable()
        self.__verifyStatus(False)
        rows_filtered_cancelled = saasopt.tb.data()
        assert_equal(exp_rows_filtered, rows_filtered_cancelled)

        Sel().refresh()
        time.sleep(5)
        rows_cancelled = saasopt.tb.data()
        self.step.genInfo('Applied changes cannot be cancelled and not applied changes can be cancelled')
        assert_equal(exp_rows, rows_cancelled)

        self.step.genInfo('Verify user can cancel SSL decrypt option')
        e_dont_decrypt = saasopt.be.radiobutton(ui_name = saasopt.el['radiobutton def_dont_decrypt'],
                                                ignore_hidden=True, axes="preceding-sibling")
        e_decrypt = saasopt.be.radiobutton(ui_name = saasopt.el['radiobutton def_decrypt'],
                                           ignore_hidden=True, axes="preceding-sibling")

        exp_decrypt_opts = [e_dont_decrypt.value, e_decrypt.value]
        e = [x for x in [e_dont_decrypt, e_decrypt] if not x.value][0]
        e.set(True)
        if e == e_decrypt:
            saasopt.be.button(ui_name = saasopt.el['button approve']).click(1)
        self.__verifyStatus(True)
        saasopt.be.button(ui_name = saasopt.el['button def_cancel']).click(1)
        saasopt.waitWaitingDialogInvisiable()
        self.__verifyStatus(False)
        decrypt_opts_cancelled = [e_dont_decrypt.value, e_decrypt.value]
        assert_equal(exp_decrypt_opts, decrypt_opts_cancelled)

        self.step.genInfo('Verify user can cancel CA cert choice change')
        e_builtin_ca = saasopt.be.radiobutton(ui_name = saasopt.el['radiobutton def_builtin_ca'],
                                              ignore_hidden=True, axes="preceding-sibling")
        e_custom_ca = saasopt.be.radiobutton(ui_name = saasopt.el['radiobutton def_custom_ca'],
                                             ignore_hidden=True, axes="preceding-sibling")

        exp_ca_opts = [e_builtin_ca.value, e_custom_ca.value]
        e = [x for x in [e_builtin_ca, e_custom_ca] if not x.value][0]
        e.set(True)
        self.__verifyStatus(True)
        saasopt.be.button(ui_name = saasopt.el['button def_cancel']).click(1)
        saasopt.waitWaitingDialogInvisiable()
        self.__verifyStatus(False)
        ca_opts_cancelled = [e_builtin_ca.value, e_custom_ca.value]
        assert_equal(exp_ca_opts, ca_opts_cancelled)

        self.step.genStep('Verify user can cancel custom CA deletion')
        if not e_custom_ca.value:
            e_custom_ca.set(True)

        sslsubcerts_rest = saasopt.parseSslSubstituteCertRest()
        if len(sslsubcerts_rest['sslcert']['signing']) == 1:
            self.step.genStep('Need to upload CA cert file')
            saasopt.be.button(ui_name = saasopt.el['button def_upload_replace']).click(1)
            name = self.drive_data['ca_custom_file'][0]
            saasopt.be.uploadfile(ui_name = saasopt.el['uploadfile cert'],
                                  section = saasopt.el['section add_ssl_cert']).set(saasopt.path + name + '.pem')
            saasopt.be.uploadfile(ui_name = saasopt.el['uploadfile key'],
                                  section = saasopt.el['section add_ssl_cert']).set(saasopt.path + name + '.key')
            saasopt.be.inputbox(ui_name = saasopt.el['inputbox passphrase'],
                                section = saasopt.el['section add_ssl_cert']).set(self.drive_data['passphrase'][0])
            saasopt.be.button(ui_name = saasopt.el['button add_cert'],
                              section = saasopt.el['section add_ssl_cert']).click(1)
        saasopt.be.button(ui_name = saasopt.el['button def_apply']).click(1)
        saasopt.waitWaitingDialogInvisiable()

        self.step.genStep('Delete custom CA cert')
        time.sleep(3)
        saasopt.be.button(ui_name = saasopt.el['button def_delete']).click(1)
        self.__verifyStatus(True)
        self.step.genStep('Verify builtin CA option is enabled')
        assert_true(e_builtin_ca.value)
        assert_true(saasopt.be.button(ui_name = saasopt.el['button builtin_ca_download'],
                                      section = saasopt.el['radiobutton def_builtin_ca']).is_enabled())
        assert_true(saasopt.be.button(ui_name = saasopt.el['button def_regenerate']).is_enabled())
        self.step.genStep('Verify custom CA buttons are disabled')
        assert_false(e_custom_ca.value)
        assert_false(saasopt.be.button(ui_name = saasopt.el['button def_upload_replace']).is_enabled())
        assert_false(saasopt.be.button(ui_name = saasopt.el['button custom_ca_download'],
                                       section = saasopt.el['button def_upload_replace']).is_enabled())
        assert_false(saasopt.be.button(ui_name = saasopt.el['button def_delete']).is_enabled())
        self.step.genStep('Cancel the delete')
        saasopt.be.button(ui_name = saasopt.el['button def_cancel']).click(1)
        saasopt.waitWaitingDialogInvisiable()
        self.__verifyStatus(False)

        self.step.genStep('Verify builtin CA option is disabled')
        assert_false(e_builtin_ca.value)
        assert_false(saasopt.be.button(ui_name = saasopt.el['button custom_ca_download'],
                                      section = saasopt.el['radiobutton def_builtin_ca']).is_enabled())
        assert_false(saasopt.be.button(ui_name = saasopt.el['button def_regenerate']).is_enabled())
        self.step.genStep('Verify custom CA buttons are enabled')
        assert_true(e_custom_ca.value)
        assert_true(saasopt.be.button(ui_name = saasopt.el['button def_upload_replace']).is_enabled())
        assert_true(saasopt.be.button(ui_name = saasopt.el['button custom_ca_download'],
                                       section = saasopt.el['button def_upload_replace']).is_enabled())
        assert_true(saasopt.be.button(ui_name = saasopt.el['button def_delete']).is_enabled())
        
    def tearDown(self):
        try:
            self.saasopt.be.checkbox(ui_name = self.saasopt.el['checkbox def_enable_saas_opt']).set(False)
            self.saasopt.be.radiobutton(ui_name = self.saasopt.el['radiobutton def_dont_decrypt'],
                                        ignore_hidden=True, axes="preceding-sibling").set(True)
            self.saasopt.be.radiobutton(ui_name = self.saasopt.el['radiobutton def_builtin_ca'],
                                        ignore_hidden=True, axes="preceding-sibling").set(True)
            self.saasopt.be.button(ui_name = self.saasopt.el['button def_apply']).click()
            self.saasopt.waitWaitingDialogInvisiable()
            Logout().logout()
        except Exception as e:
            self.step.genWarning("Exception: %s" % e)
        finally:
            Sel().quit()

