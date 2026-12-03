import pytest
from api.common.apmgm_dependency import *

pytestmark = [
    pytest.mark.appliancemanager,
    pytest.mark.vxoa_policies2,
    pytest.mark.saasopt,
    pytest.mark.test_saasopt_regenerate
]
class TestSaaSOptRegenerate(unittest.TestCase):
    """
    Verify regenerate function of builtin CA cert
    author : xjiang
    """
    def setUp(self):
        self.step = StepGenerator(self.__class__.__doc__)
        assert_true(Login().login())
        self.saasopt = SaasOpt()

    def test_saasopt_regenerate(self):
        saasopt = self.saasopt
        e_builtin_ca = saasopt.be.radiobutton(ui_name = saasopt.el['radiobutton def_builtin_ca'],
                                              ignore_hidden=True, axes="preceding-sibling")
        if not e_builtin_ca.value:
            e.set(True)
            saasopt.be.button(ui_name = saasopt.el['button def_apply']).click()
            saasopt.waitWaitingDialogInvisiable()

        self.step.genStep('Get the original builtin CA cert key')
        orig_ca = saasopt.getBuiltinCert()
        orig_id = orig_ca['id']
        orig_key = saasopt.sslSubstituteCertExport(orig_id)['pem_key']
        self.step.genInfo('Original Key : %s' % orig_key)
        self.step.genStep('Regenrating')
        saasopt.be.button(ui_name = saasopt.el['button def_regenerate']).click()
        saasopt.waitWaitingDialogInvisiable()
        assert_true(saasopt.be.text(ui_name = saasopt.el['text successful_regen_msg']).is_displayed())
        self.step.genStep('Get the new key')
        new_id = saasopt.getBuiltinCert()['id']
        new_key = saasopt.sslSubstituteCertExport(new_id)['pem_key']
        self.step.genInfo('New key: %s' % new_key)
        self.step.genStep('Verify key file changed after regenerating')
        assert_true(orig_key != new_key)
    def tearDown(self):
        try:
            Logout().logout()
        except Exception as e:
            self.step.genWarning("Exception: %s" % e)
        finally:
            Sel().quit()
