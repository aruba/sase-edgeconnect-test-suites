import pytest
from api.common.gms_dependency import *

pytestmark = [
    pytest.mark.gms,
    pytest.mark.gms_configuration,
    pytest.mark.gms_configuration_templates,
    pytest.mark.tg_cloud_portal_registration,
    pytest.mark.test_template_groups_cloud_portal_registration_default_view,
    pytest.mark.sanity_test
]
class TestTemplateGroupsCloudPortalRegistrationDefaultView(unittest.TestCase):
    """
    Verify the default view of cloud portal registration in Default Template Group.
    author: llei
    """
    def setUp(self):
        self.step = StepGenerator(self.__class__.__doc__)
        assert_true(Login().login())
        self.tg = TemplateGroups()
        menu = Menu()
        menu.open(self.tg.menu_nav[0], self.tg.menu_nav[1])
        
    def test_TemplateGroupsCloudPortalRegistrationDefaultView(self):
        tg = self.tg
        els = tg.be.el['gms_templates_cloud_portal_registration']
        tgels = tg.be.el['gms_templates']
        self.step.genStep("Switch to '%s' template" % tgels["link tn_cloud_portal_registration"])
        tg.switchTemplate(tgels["link tn_cloud_portal_registration"])
        
        self.step.genStep('Verify all default elements are displayed')
        for key,val in list(tg.be.dict_filter(els, ['inputbox', 'text title']).items()):
            self.step.genInfo("'%s' is displayed" % val)
            assert_true(tg.be.auto_detect(element_type=key, ui_name=val, section=tg.be.icon(attr=tgels['icon temp_cont']).xpath).is_displayed()) 
        
    def tearDown(self):
        try:
            Logout().logout()
        except Exception as e:
            self.step.genWarning("Exception: %s" % e)
        finally:
            Sel().quit()
