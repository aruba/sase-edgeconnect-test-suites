import pytest
from api.common.gms_dependency import *

pytestmark = [
    pytest.mark.gms,
    pytest.mark.gms_configuration,
    pytest.mark.gms_configuration_templates,
    pytest.mark.tgsystem,
    pytest.mark.test_template_groups_system_validation
]
class TestTemplateGroupsSystemValidation(unittest.TestCase):
    """
    Verify 'Metric for local subnets' Validations -- System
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
        els = tg.be.el['gms_templates_system']
        tgels = tg.be.el['gms_templates']
        self.step.genStep("Switch to '%s' template" % tgels["link tn_system"])
        tg.switchTemplate(tgels["link tn_system"])
        
        self.step.genStep('Verify Metric for local subnets Validations -- System')
        metric_ran = str(random.randint(101,1000))
        invalichar1 =  genRandomChar(str_type = "alphabet",length=6)
        invalichar2 =  genRandomChar(str_type = "spec_char",length=6)
        tg.be.inputbox(ui_name=els["inputbox metric"], section=els['text title']).set(invalichar1)
        tg.be.text(ui_name=els['text inv_metric']).is_displayed()
        
        tg.be.inputbox(ui_name=els["inputbox metric"], section=els['text title']).set(invalichar2)
        tg.be.text(ui_name=els['text inv_metric']).is_displayed()
        
        tg.be.inputbox(ui_name=els["inputbox metric"], section=els['text title']).set(metric_ran)
        tg.be.text(ui_name=els['text inv_metric_100']).is_displayed()
        
    def tearDown(self):
        try:
            Logout().logout()
        except Exception as e:
            self.step.genWarning("Exception: %s" % e)
        finally:
            Sel().quit()
