import pytest
from api.common.gms_dependency import *

pytestmark = [
    pytest.mark.gms,
    pytest.mark.gms_support,
    pytest.mark.tech_support,
    pytest.mark.test_tech_support_default_view,
    pytest.mark.sanity_test
]
class TestTechSupportDefaultView(unittest.TestCase):
    """
    Verify the default view of Tech Support
    author: rwei
    """
    def setUp(self):
        self.step = StepGenerator(self.__class__.__doc__)
        assert_true(Login().login())

    def test_TechSupportDefaultView(self):
        ts = TechSupport()
        el = ts.be.el['gms_tech_support']
        menu = Menu()
        menu.open(ts.menu_nav[0],ts.menu_nav[1])
        self.step.genStep("Verify '%s' is displayed." % el['text select_one_tip'])
        assert_true(ts.be.text(ui_name=el['text select_one_tip']).is_displayed())
        for btn in ['button upload_selection', 'button download_selection']:
            self.step.genStep("Verify '%s' is displayed and disabled" % el[btn])
            assert_true(ts.be.button(ui_name=el[btn]).is_displayed())
            assert_false(ts.be.button(ui_name=el[btn]).is_enabled())
        for btn in ['button update', 'button packet_capture']:
            self.step.genStep("Verify '%s' is displayed and enabled" % el[btn])
            assert_true(ts.be.button(ui_name=el[btn]).is_displayed())
            assert_true(ts.be.button(ui_name=el[btn]).is_enabled())
        for txt in list(ts.be.dict_filter(el,'text view_').values()):
            self.step.genStep("Verify view '%s' is displayed." % txt)
            assert_true(ts.be.text(ui_name=txt, section=el['section view_file']).is_displayed())
        self.step.genStep("Verify active view is 'All'displayed.")
        assert_equal(ts.be.icon(attr=el['icon active_view'], section=el['section view_file']).text, el['text view_all'])
        self.step.genStep("Verify link '%s' is displayed" % el['link advanced'])
        assert_true(ts.be.link(ui_name=el['link advanced']).is_displayed())
        self.step.genStep("Click link '%s', verify other links are displayed" % el['link advanced'])
        ts.be.link(ui_name=el['link advanced']).click(1)
        for link in list(ts.be.dict_filter(el,'link ext_').values()):
            self.step.genStep("Verify link '%s' is displayed." % link)
            assert_true(ts.be.link(ui_name=link).is_displayed())
        self.step.genStep("Click link '%s' again, verify other links are not displayed" % el['link advanced'])
        ts.be.link(ui_name=el['link advanced']).click(1)
        for link in list(ts.be.dict_filter(el,'link ext_').values()):
            self.step.genStep("Verify link '%s' is displayed." % link)
            assert_false(ts.be.link(ui_name=link).is_displayed())
        self.step.genStep("Verify link '%s' is displayed" % el['link create_case'])
        assert_true(ts.be.link(ui_name=el['link create_case']).is_displayed())
    
    def tearDown(self):
        try:
            Logout().logout()
        except Exception as e:
            self.step.genWarning("Exception: %s" % e)
        finally:
            Sel().quit()
