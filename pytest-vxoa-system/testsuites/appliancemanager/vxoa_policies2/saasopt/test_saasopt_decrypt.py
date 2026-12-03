import pytest
from api.common.apmgm_dependency import *

pytestmark = [
    pytest.mark.appliancemanager,
    pytest.mark.vxoa_policies2,
    pytest.mark.saasopt,
    pytest.mark.test_saasopt_decrypt
]
class TestSaaSOptDecrypt(unittest.TestCase):
    """
    Verify user can select "Decrypt - Use CA Certificate" or "Do not Decrypt SSL Traffic" options
    author : xjiang
    """
    def setUp(self):
        self.step = StepGenerator(self.__class__.__doc__)
        assert_true(Login().login())
        self.saasopt = SaasOpt()

    def __verifyStatus(self, btn):
        saasopt = self.saasopt
        self.step.genStep('Verify the buttons enabled : %s' % btn)
        assert_equal(btn, saasopt.be.button(ui_name = saasopt.el['button def_apply']).is_enabled())
        assert_equal(btn, saasopt.be.button(ui_name = saasopt.el['button def_cancel']).is_enabled())

    def test_saasopt_decrypt(self):
        saasopt = self.saasopt
        time.sleep(8)
        self.step.genInfo('Verify user can switch between SSL decrypt options')
        e_dont_decrypt = saasopt.be.radiobutton(ui_name = saasopt.el['radiobutton def_dont_decrypt'],ignore_hidden=True,axes="preceding-sibling")
        e_decrypt = saasopt.be.radiobutton(ui_name = saasopt.el['radiobutton def_decrypt'],ignore_hidden=True,axes="preceding-sibling")
        for i in [1,2]:
            exp_decrypt_opts = [not e_dont_decrypt.value, not e_decrypt.value]
            e = [x for x in [e_dont_decrypt, e_decrypt] if not x.value][0]

            self.step.genStep('Switch to %s and apply' % e.text)
            e.set(True)
            if e == e_decrypt:
                saasopt.be.button(ui_name = saasopt.el['button approve'],section=saasopt.be.icon(attr=saasopt.el['icon ssl_approve']).xpath).click(1)
            self.__verifyStatus(True)
            saasopt.be.button(ui_name = saasopt.el['button def_apply']).click()
            saasopt.waitWaitingDialogInvisiable()
            assert_true(saasopt.be.text(ui_name=saasopt.el['text successful_msg']).is_displayed())
            self.__verifyStatus(False)
            decrypt_opts_applied = [e_dont_decrypt.value, e_decrypt.value]
            self.step.genStep('Verify the options have been switched')
            assert_equal(exp_decrypt_opts, decrypt_opts_applied)
            self.step.genStep('Verify the status with REST API')
            decrypt_opt_rest = saasopt.parseSslSubstituteCertRest()['enable']['config']['cert-substitution']
            decrypt_opts_applied_rest = [not decrypt_opt_rest, decrypt_opt_rest]
            assert_equal(exp_decrypt_opts, decrypt_opts_applied_rest)

    def tearDown(self):
        try:
            self.saasopt.be.radiobutton(ui_name = self.saasopt.el['radiobutton def_dont_decrypt'],ignore_hidden=True, axes="preceding-sibling").set(True)
            self.saasopt.be.button(ui_name = self.saasopt.el['button def_apply']).click()
            self.saasopt.waitWaitingDialogInvisiable()
            Logout().logout()
        except Exception as e:
            self.step.genWarning("Exception: %s" % e)
        finally:
            Sel().quit()

