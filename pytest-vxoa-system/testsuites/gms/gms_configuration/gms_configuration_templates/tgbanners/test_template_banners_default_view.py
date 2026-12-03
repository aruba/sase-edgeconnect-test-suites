import pytest
from api.common.gms_dependency import *

pytestmark = [
    pytest.mark.gms,
    pytest.mark.gms_configuration,
    pytest.mark.gms_configuration_templates,
    pytest.mark.tgbanners,
    pytest.mark.test_template_banners_default_view,
    pytest.mark.sanity_test
]
class TestTemplateBannersDefaultView(unittest.TestCase):
    """
    Verify the default view of banner templates.
    author: rwei
    """
    def setUp(self):
        self.step = StepGenerator(self.__class__.__doc__)
        assert_true(Login().login())
        
    def test_TemplateBannersDefaultView(self):
        tg = TemplateGroups()
        menu = Menu()
        menu.open(tg.menu_nav[0],tg.menu_nav[1])
        self.step.genStep("Switch to '%s' template" % tg.be.el["gms_templates"]["link tn_banners"])
        tg.switchTemplate(tg.be.el["gms_templates"]["link tn_banners"])
        
        self.step.genStep("Verify web elements are displayed.")
        elements = tg.be.dict_filter(tg.be.el["gms_templates_banners"],["text msg_"])
        input_section = tg.be.icon(attr=tg.be.el["gms_templates_banners"]["icon input_section"]).loc
        for key,val in list(elements.items()):
            assert_true(tg.be.auto_detect(element_type=key,ui_name=val,section=input_section).is_displayed())

    def tearDown(self):
        try:
            Logout().logout()
        except Exception as e:
            self.step.genWarning("Exception: %s" % e)
        finally:
            Sel().quit()
