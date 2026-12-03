import pytest
from api.common.gms_dependency import *

pytestmark = [
    pytest.mark.gms,
    pytest.mark.gms_configuration,
    pytest.mark.gms_configuration_templates,
    pytest.mark.tg_cloud_portal_registration,
    pytest.mark.test_template_groups_cloud_portal_registration_validation
]
class TestTemplateGroupsCloudPortalRegistrationValidation(unittest.TestCase):
    """
    Verify 'cloud portal registration' Validations
    author: llei
    """
    def setUp(self):
        self.step = StepGenerator(self.__class__.__doc__)
        assert_true(Login().login())
        self.tg = TemplateGroups()
        menu = Menu()
        menu.open(self.tg.menu_nav[0], self.tg.menu_nav[1])
        
    def test_templateGroupsSystemValidation(self):
        tg = self.tg
        els = tg.be.el['gms_templates_cloud_portal_registration']
        tgels = tg.be.el['gms_templates']
        self.step.genStep("Switch to '%s' template" % tgels["link tn_cloud_portal_registration"])
        tg.switchTemplate(tgels["link tn_cloud_portal_registration"])
        
        self.step.genStep('Verify Port Validations -- cloud portal registration')
        invalichar1 =  genRandomChar(str_type = "spec_char",length=6)
        tg.be.inputbox(ui_name=els["inputbox port"], section=els['text title'],axes='following-sibling').set(invalichar1)
        tg.be.text(ui_name=els['text inv_port_msg']).is_displayed()
        invalichar2 =  genRandomChar(str_type = "alphabet",length=6)
        tg.be.inputbox(ui_name=els["inputbox port"], section=els['text title'],axes='following-sibling').set(invalichar2)
        tg.be.text(ui_name=els['text inv_port_msg']).is_displayed()
        
    def tearDown(self):
        try:
            Logout().logout()
        except Exception as e:
            self.step.genWarning("Exception: %s" % e)
        finally:
            Sel().quit()
