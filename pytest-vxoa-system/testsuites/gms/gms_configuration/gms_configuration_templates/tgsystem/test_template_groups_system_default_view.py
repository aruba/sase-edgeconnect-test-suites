import pytest
from api.common.gms_dependency import *

pytestmark = [
    pytest.mark.gms,
    pytest.mark.gms_configuration,
    pytest.mark.gms_configuration_templates,
    pytest.mark.tgsystem,
    pytest.mark.test_template_groups_system_default_view,
    pytest.mark.sanity_test
]
class TestTemplateGroupsSystemDefaultView(unittest.TestCase):
    """
    Verify the system template in Default Template Group.
    author: llei
    """
    def setUp(self):
        self.step = StepGenerator(self.__class__.__doc__)
        assert_true(Login().login())
        self.tg = TemplateGroups()
        menu = Menu()
        menu.open(self.tg.menu_nav[0], self.tg.menu_nav[1])
        
    def test_TemplateGroupsSystemDefaultView(self):
        tg = self.tg
        els = tg.be.el['gms_templates_system']
        tgels = tg.be.el['gms_templates']
        self.step.genStep("Switch to '%s' template" % tgels["link tn_system"])
        tg.switchTemplate(tgels["link tn_system"])
        
        self.step.genStep('Verify all default elements are displayed')
        for key,val in list(tg.be.dict_filter(els, ['checkbox', 'inputbox', 'select', 'text title']).items()):
            self.step.genInfo("'%s' is displayed" % val)
            assert_true(tg.be.auto_detect(element_type=key, ui_name=val, section=tg.be.icon(attr=tgels['icon temp_cont']).xpath, ignore_hidden=True, axes='following-sibling').is_displayed())
            #assert_true(tg.be.auto_detect(element_type=key, ui_name=val, section=els['text title'], ignore_hidden=True, axes='following-sibling').is_displayed())

    def tearDown(self):
        try:
            Logout().logout()
        except Exception as e:
            self.step.genWarning("Exception: %s" % e)
        finally:
            Sel().quit()
