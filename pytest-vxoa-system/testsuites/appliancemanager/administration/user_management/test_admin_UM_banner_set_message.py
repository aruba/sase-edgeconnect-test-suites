import pytest
from api.common.apmgm_dependency import *

pytestmark = [
    pytest.mark.appliancemanager,
    pytest.mark.administration,
    pytest.mark.UM,
    pytest.mark.test_admin_UM_banner_set_message
]
class TestAdminBannerSetMessage(unittest.TestCase):
    """
    Verify user can set the banners correctly
    author: rwei
    """
    def setUp(self):
        self.step = StepGenerator(self.__class__.__doc__)
        self.lg = Login()
        assert_true(self.lg.login())
        
    def test_AdminBannerSetMessage(self):
        self.step.genStep("Open 'Administration - Banners' page")
        self.banner = AdminUMBanners()
        msg1 = genRandomChar("alphabet", 8)
        msg2 = genRandomChar("alphabet", 8)
        self.step.genStep("Set messages")
        self.banner.be.textarea(ui_name=self.banner.ens["text banner_login_msg"], num=1).set(msg1)
        self.banner.be.textarea(ui_name=self.banner.ens["text banner_day_msg"], num=1).set(msg2)
        self.step.genStep("Verify buttons are enabled")
        assert_true(self.banner.be.button(ui_name=self.banner.ens["button apply"]).is_enabled())
        assert_true(self.banner.be.button(ui_name=self.banner.ens["button cancel"]).is_enabled())
        self.step.genStep("Click 'Apply' button, and verify successful message")
        self.banner.be.button(ui_name=self.banner.ens["button apply"]).click(1)
        assert_true(self.banner.be.text(ui_name=self.banner.ens["text banner_ok_msg"]).is_displayed())
        assert_true(Logout().logout())
        assert_equal(self.lg.getBanner(), msg1)
        assert_true(self.lg.login())
        nwview = NetworkView()
        time.sleep(3)
        assert_equal(nwview.be.icon(attr=nwview.be.el['common_element']['icon global_msg']).text, msg2)
        
    def tearDown(self):
        try:
            self.banner.menu.select()
            self.banner.be.textarea(ui_name=self.banner.ens["text banner_login_msg"], num=1).set("")
            self.banner.be.textarea(ui_name=self.banner.ens["text banner_day_msg"], num=1).set("")
            self.banner.be.button(ui_name=self.banner.ens["button apply"]).click(1)
            Logout().logout()
        except Exception as e:
            self.step.genWarning("Exception: %s" % e)
        finally:
            Sel().quit()
