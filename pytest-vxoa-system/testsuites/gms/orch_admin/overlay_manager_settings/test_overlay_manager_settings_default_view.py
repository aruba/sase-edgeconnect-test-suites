import pytest
from api.common.gms_dependency import *

pytestmark = [
    pytest.mark.gms,
    pytest.mark.gms_orch_admin,
    pytest.mark.OverlayManagerSettings,
    pytest.mark.test_overlay_manager_settings_default_view,
    pytest.mark.sanity_test
]
class TestOverlayManagerSettingsDefaultView(unittest.TestCase):
    """
    Verify Overlay Manager Settings default view
    author: zzhou
    """
    def setUp(self):
        self.step = StepGenerator(self.__class__.__doc__)
        assert_true(Login().login())
        self.menu = Menu()      
        self.report = OverlayManagerSettings()
        self.menu.open(self.report.menu_nav[0],self.report.menu_nav[1])

    def test_OverlayManagerSettings_DefaultView(self):
        self.step.genStep("verify the title,checkbox is displayed ")
        assert_equal(self.report.be.icon(attr=self.report.el['icon title'],ignore_hidden=True,attr_partial=False,comment='Title').text, self.report.el['text def_title'])
        
        assert_true(self.report.be.checkbox(ui_name=self.report.el['checkbox enable'],section=self.report.be.icon(attr=self.report.el['icon dialog']).xpath).is_displayed())
        assert_true(self.report.be.checkbox(ui_name=self.report.el['checkbox enable'],section=self.report.be.icon(attr=self.report.el['icon dialog']).xpath).is_enabled())

        assert_true(self.report.be.checkbox(ui_name=self.report.el['checkbox reset_flow'],section=self.report.be.icon(attr=self.report.el['icon dialog']).xpath).is_displayed())
        assert_true(self.report.be.checkbox(ui_name=self.report.el['checkbox reset_flow'],section=self.report.be.icon(attr=self.report.el['icon dialog']).xpath).is_enabled())

        assert_true(self.report.be.inputbox(ui_name=self.report.el['inputbox polling'],section=self.report.be.icon(attr=self.report.el['icon dialog']).xpath).is_displayed())
        assert_true(self.report.be.inputbox(ui_name=self.report.el['inputbox auto_flow'],section=self.report.be.icon(attr=self.report.el['icon dialog']).xpath).is_displayed())

        assert_true(self.report.be.text(ui_name=self.report.el['text over_now'],section=self.report.be.icon(attr=self.report.el['icon is_running'],ignore_hidden = True).xpath).is_displayed())
        
        self.step.genStep("verify the button status")
        assert_true(self.report.be.button(ui_name=self.report.el['button save']).is_displayed())
        assert_false(self.report.be.button(ui_name=self.report.el['button save']).is_enabled())
        
        assert_true(self.report.be.button(ui_name=self.report.el['button close']).is_displayed())
        assert_true(self.report.be.button(ui_name=self.report.el['button close']).is_enabled())
    
    def tearDown(self):
        try:
            self.report.be.button(ui_name=self.report.el['button close']).click(1)
            Logout().logout()
        except Exception as e:
            self.step.genWarning("Exception: %s" % e)
        finally:
            Sel().quit()
