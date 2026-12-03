import pytest
from api.common.apmgm_dependency import *

pytestmark = [
    pytest.mark.appliancemanager,
    pytest.mark.vxoa_policies2,
    pytest.mark.saasopt,
    pytest.mark.test_saasopt_validations
]
class TestSaaSOptValidations(unittest.TestCase):
    """
    Verify invalid input and error msg and others on saas optimization.
    author : xjiang
    """
    def setUp(self):
        self.step = StepGenerator(self.__class__.__doc__)
        self.drive_data = LoadDriveData.getDriveData(os.path.dirname(__file__)+"/drivedata.csv")
        assert_true(Login().login())
        self.saasopt = SaasOpt()

    def __verifyStatus(self, btn):
        saasopt = self.saasopt
        assert_equal(not btn, saasopt.be.button(ui_name = saasopt.el['button def_apply']).is_enabled())
        assert_equal(btn, saasopt.be.button(ui_name = saasopt.el['button def_cancel']).is_enabled())

    def test_saasopt_validations(self):
        saasopt = self.saasopt

        self.step.genStep('Verify valid range of %s' % saasopt.el['inputbox def_rtt_calc_int'])
        rtt_calc_int_range = saasopt.getRttCalcIntRange()
        saasopt.be.inputbox(ui_name = saasopt.el['inputbox def_rtt_calc_int']).set(rtt_calc_int_range[0]-1)
        self.step.genInfo('Verify the error msg %s' % saasopt.el['text rtt_err_msg_less'])
        assert_true(saasopt.be.text(ui_name = saasopt.el['text rtt_err_msg_less']).is_displayed())
        self.__verifyStatus(True)
        self.step.genInfo('Verify the error msg %s' % saasopt.el['text rtt_err_msg_greater'])
        saasopt.be.inputbox(ui_name = saasopt.el['inputbox def_rtt_calc_int']).set(rtt_calc_int_range[1] + 1)
        assert_true(saasopt.be.text(ui_name = saasopt.el['text rtt_err_msg_greater']).is_displayed())
        self.__verifyStatus(True)
        saasopt.be.button(ui_name = saasopt.el['button def_cancel']).click()
        saasopt.waitWaitingDialogInvisiable()

        self.step.genStep('Verify when the expired CA uploaded, the Expiration is displayed in red')
        self.step.genInfo('Uploading an expired CA')
        saasopt.be.radiobutton(ui_name = saasopt.el['radiobutton def_custom_ca'],
                               ignore_hidden=True, axes="preceding-sibling").set(True)
        saasopt.be.button(ui_name = saasopt.el['button def_upload_replace']).click()
        name = self.drive_data['expired_ca'][0]
        saasopt.be.uploadfile(ui_name = saasopt.el['uploadfile cert'],
                              section = saasopt.el['section add_ssl_cert']).set(saasopt.path + 'expiredcerts/' + name + '.pem')
        saasopt.be.uploadfile(ui_name = saasopt.el['uploadfile key'],
                              section = saasopt.el['section add_ssl_cert']).set(saasopt.path + 'expiredcerts/' + name + '.key')
        saasopt.be.inputbox(ui_name = saasopt.el['inputbox passphrase'],
                            section = saasopt.el['section add_ssl_cert']).set(self.drive_data['passphrase'][0])
        saasopt.be.button(ui_name = saasopt.el['button add_cert'],
                          section = saasopt.el['section add_ssl_cert']).click()
        saasopt.waitWaitingDialogInvisiable()
        saasopt.be.button(ui_name = saasopt.el['button def_apply']).click()
        saasopt.waitWaitingDialogInvisiable()
        color = "color: red"
        self.step.genInfo('Check the expiration info color')
        assert_true(color in saasopt.be.icon(attr = saasopt.el['icon expiration_label'], num = '2').loc.get_attribute('style'))

    def tearDown(self):
        try:
            self.saasopt.be.radiobutton(ui_name = self.saasopt.el['radiobutton def_builtin_ca'],
                                     ignore_hidden=True, axes="preceding-sibling").set(True)
            self.saasopt.be.button(ui_name = self.saasopt.el['button def_apply']).click()
            self.saasopt.waitWaitingDialogInvisiable()
            Logout().logout()
        except Exception as e:
            self.step.genWarning("Exception: %s" % e)
        finally:
            Sel().quit()

