import pytest
from api.common.gms_dependency import *

pytestmark = [
    pytest.mark.gms,
    pytest.mark.gms_orch_admin,
    pytest.mark.licensemgmt,
    pytest.mark.test_license_mgmt_validation
]
class TestLicenseMgmtValidation(unittest.TestCase):
    """
    Verify License Management validation
    author: zzhou
    """
    def setUp(self):
        self.step = StepGenerator(self.__class__.__doc__)
        assert_true(Login().login())
        self.menu = Menu()      
        self.lm = LicenseMgmt()
        self.menu.open(self.lm.menu_nav[0],self.lm.menu_nav[1])
        
    def test_licenseMgmtValidation(self):
        self.step.genStep("enter wrong license key ")
        self.lm.be.inputbox(ui_name=self.lm.el['input license_key'],section=self.lm.be.icon(attr=self.lm.el['icon title'])).set(genRandomChar('alphabet',6))
        self.lm.be.button(ui_name=self.lm.el['button apply']).click(1)
        
        assert_true(self.lm.be.text(ui_name=self.lm.el['text alert'],section=self.lm.be.icon(attr=self.lm.el['icon alert_page'])).is_displayed())
        assert_true(self.lm.el['text bad_key'] in self.lm.be.icon(attr=self.lm.el['icon alert_content']).text)
      
        self.lm.be.button(ui_name=self.lm.el['button close'],section=self.lm.el['text alert']).click(1)
      
    def tearDown(self):
        try:
            self.lm.be.button(ui_name=self.lm.el['button close']).click(1)
            Logout().logout()
        except Exception as e:
            self.step.genWarning("Exception: %s" % e)
        finally:
            Sel().quit()
