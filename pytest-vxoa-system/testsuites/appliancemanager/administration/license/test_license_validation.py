import pytest
from api.common.apmgm_dependency import *

pytestmark = [
    pytest.mark.appliancemanager,
    pytest.mark.administration,
    pytest.mark.license,
    pytest.mark.test_license_validation
]
class TestLicenseValidation(unittest.TestCase):
    """
    Verify the invalid license key is not accepted.
    author: wchen
    """
    def setUp(self):
        self.step = StepGenerator(self.__class__.__doc__)
        assert_true(Login().login())
    
    def test_licenseValidation(self):
        al = AdminLicense()
        self.step.genStep("Verify the invalid license key is not accepted.")
        key = al.be.inputbox(ui_name=al.el['inputbox license_key']).value
        al.be.inputbox(ui_name=al.el['inputbox license_key']).set(genRandomChar(str_type='alphabet',length=40))
        time.sleep(15)
        assert_true(al.be.text(ui_name=al.el['text invalid_key']).is_displayed())
        assert_false(al.be.button(ui_name=al.el['button def_apply']).is_enabled())
        assert_true(al.be.button(ui_name=al.el['button cancel'],section=al.be.icon(attr=al.el['icon icon_button']).xpath,ignore_hidden=True).is_enabled())
        al.be.button(ui_name=al.el['button cancel'],section=al.be.icon(attr=al.el['icon icon_button']).xpath,ignore_hidden=True).click()
        al.waitWaitingDialogInvisiable()
        assert_equal(al.be.inputbox(ui_name=al.el['inputbox license_key']).value, key)
        
    def tearDown(self):
        try:
            Logout().logout()
        except Exception as e:
            self.step.genWarning("Exception: %s" % e)
        finally:
            Sel().quit()
