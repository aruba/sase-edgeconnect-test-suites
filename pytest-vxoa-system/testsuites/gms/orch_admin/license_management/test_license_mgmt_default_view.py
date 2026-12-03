import pytest
from api.common.gms_dependency import *

pytestmark = [
    pytest.mark.gms,
    pytest.mark.gms_orch_admin,
    pytest.mark.licensemgmt,
    pytest.mark.test_license_mgmt_default_view,
    pytest.mark.sanity_test
]
class TestLicenseMgmtDefaultView(unittest.TestCase):
    """
    Verify License Management default view
    author: zzhou
    """
    def setUp(self):
        self.step = StepGenerator(self.__class__.__doc__)
        assert_true(Login().login())
        self.menu = Menu()      
        self.lm = LicenseMgmt()
        self.menu.open(self.lm.menu_nav[0],self.lm.menu_nav[1])
        
    def test_licenseMgmtDefaultView(self):
        self.step.genStep("verify the title,text and inputbox is displayed ")
        assert_equal(self.lm.be.icon(attr=self.lm.el['icon title'],ignore_hidden=True,attr_partial=False,comment='Title').text, self.lm.el['text gms_license'])
        
        assert_true(self.lm.be.text(ui_name=self.lm.el['text gms_number'],section=self.lm.be.icon(attr=self.lm.el['icon title'])).is_displayed())
        assert_true(self.lm.be.text(ui_name=self.lm.el['text total_app'],section=self.lm.be.icon(attr=self.lm.el['icon title'])).is_displayed())
        assert_true(self.lm.be.text(ui_name=self.lm.el['test use_app'],section=self.lm.be.icon(attr=self.lm.el['icon title'])).is_displayed())
        assert_true(self.lm.be.text(ui_name=self.lm.el['text avail_app'],section=self.lm.be.icon(attr=self.lm.el['icon title'])).is_displayed())
        assert_true(self.lm.be.text(ui_name=self.lm.el['text ex_date'],section=self.lm.be.icon(attr=self.lm.el['icon title'])).is_displayed())

        assert_true(self.lm.be.inputbox(ui_name=self.lm.el['input license_key'],section=self.lm.be.icon(attr=self.lm.el['icon title'])).is_displayed())
        assert_true(self.lm.be.inputbox(ui_name=self.lm.el['input license_key'],section=self.lm.be.icon(attr=self.lm.el['icon title'])).is_enabled())

        self.step.genStep("verify the button status")
        assert_true(self.lm.be.button(ui_name=self.lm.el['button apply']).is_displayed())
        assert_false(self.lm.be.button(ui_name=self.lm.el['button apply']).is_enabled())
  
        assert_true(self.lm.be.button(ui_name=self.lm.el['button close']).is_displayed())
        assert_true(self.lm.be.button(ui_name=self.lm.el['button close']).is_enabled())
        
    def tearDown(self):
        try:
            self.lm.be.button(ui_name=self.lm.el['button close']).click(1)
            Logout().logout()
        except Exception as e:
            self.step.genWarning("Exception: %s" % e)
        finally:
            Sel().quit()

