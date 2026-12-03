import pytest
from api.common.apmgm_dependency import *

pytestmark = [
    pytest.mark.appliancemanager,
    pytest.mark.administration,
    pytest.mark.UM,
    pytest.mark.test_admin_UM_banner_default_view
]
class TestAdminBannerDefaultView(unittest.TestCase):
    """
    Verify the default view of 'Administration - Banners' page
    author: rwei
    """
    def setUp(self):
        self.step = StepGenerator(self.__class__.__doc__)
        assert_true(Login().login())
        
    def test_AdminBannerDefaultView(self):
        banner = AdminUMBanners()
        self.step.genStep("Verify text and texearea in 'Login Message' and 'Message of the Day'")
        assert_true(banner.be.text(ui_name=banner.ens["text banner_login_msg"], num=1).is_displayed())
        assert_true(banner.be.text(ui_name=banner.ens["text banner_day_msg"], num=1).is_displayed())
        assert_true(banner.be.textarea(ui_name=banner.ens["text banner_login_msg"], num=1).is_displayed())
        assert_true(banner.be.textarea(ui_name=banner.ens["text banner_day_msg"], num=1).is_displayed())
        self.step.genStep("Verify buttons are displayed and disabled")
        assert_true(banner.be.button(ui_name=banner.ens["button apply"]).is_displayed())
        assert_true(banner.be.button(ui_name=banner.ens["button cancel"]).is_displayed())
        assert_false(banner.be.button(ui_name=banner.ens["button apply"]).is_enabled())
        assert_false(banner.be.button(ui_name=banner.ens["button cancel"]).is_enabled())
        self.step.genStep("Verify help contents can be expanded")
        banner.be.text(ui_name=banner.ens["text banner_help"]).click(2)
        assert_true(banner.be.icon(attr=banner.ens["icon banner_help_div"]).is_displayed())
        self.step.genStep("Verify help contents can be collapsed")
        banner.be.text(ui_name=banner.ens["text banner_help"]).click(2)
        assert_false(banner.be.icon(attr=banner.ens["icon banner_help_div"]).is_displayed())
        
    def tearDown(self):
        try:
            Logout().logout()
        except Exception as e:
            self.step.genWarning("Exception: %s" % e)
        finally:
            Sel().quit()
