import pytest
from api.common.gms_dependency import *

pytestmark = [
    pytest.mark.gms,
    pytest.mark.gms_configuration,
    pytest.mark.gms_configuration_templates,
    pytest.mark.tg_vrrp,
    pytest.mark.test_tgvrrp_default_view,
    pytest.mark.sanity_test
]
class TestTGVRRPDefaultView(unittest.TestCase):
    """
    Verify the default view of VRRP templates.
    author: rwei
    """
    def setUp(self):
        self.step = StepGenerator(self.__class__.__doc__)
        assert_true(Login().login())
        self.tg = TemplateGroups()
        menu = Menu()
        menu.open(self.tg.menu_nav[0], self.tg.menu_nav[1])
        
    def test_TGVRRPDefaultView(self):
        els = self.tg.be.el['gms_templates_vrrp']
        self.step.genStep("Switch to '%s' template" % self.tg.el['link tn_vrrp'])
        self.tg.switchTemplate(self.tg.el['link tn_vrrp'])
        
        self.step.genStep('Verify all default elements are displayed')
        section = self.tg.be.icon(attr=self.tg.el['icon temp_cont']).xpath
        for key,val in list(self.tg.be.dict_filter(els, ['checkbox', 'inputbox', 'select', 'text title']).items()):
            self.step.genInfo("'%s' is displayed" % val)
            assert_true(self.tg.be.auto_detect(element_type=key, ui_name=val, section=section).is_displayed())
        
    def tearDown(self):
        try:
            Logout().logout()
        except Exception as e:
            self.step.genWarning("Exception: %s" % e)
        finally:
            Sel().quit()
