import pytest
from api.common.gms_dependency import *

pytestmark = [
    pytest.mark.gms,
    pytest.mark.gms_configuration,
    pytest.mark.gms_configuration_templates,
    pytest.mark.tg_vrrp,
    pytest.mark.test_tgvrrp_validation
]
class TestTGVRRPValidation(unittest.TestCase):
    """
    Validation for VRRP template.
    author: rwei
    """
    def setUp(self):
        self.step = StepGenerator(self.__class__.__doc__)
        assert_true(Login().login())
        self.tg = TemplateGroups()
        menu = Menu()
        menu.open(self.tg.menu_nav[0], self.tg.menu_nav[1])
        
    def test_TGVRRPValidation(self):
        self.tgel = self.tg.be.el['gms_templates_vrrp']
        self.step.genStep("Switch to '%s' template" % self.tg.el['link tn_vrrp'])
        self.tg.switchTemplate(self.tg.el['link tn_vrrp'])
        section = self.tg.be.icon(attr=self.tgel['icon input_section']).xpath
        self.step.genStep("Validation for %s" % self.tgel['inputbox adv_timer'])
        for neg in negValue("number", [1,255], True):
            self.step.genInfo("Invalid value %s" % neg)
            self.tg.be.inputbox(ui_name=self.tgel['inputbox adv_timer'], section=section, axes='following-sibling').set(neg)
            time.sleep(1)
            if isinstance(neg, int) and neg > 255:
                assert_true(self.tg.be.text(ui_name=self.tgel['text advtimer_err_2']).is_displayed())
            else:
                assert_true(self.tg.be.text(ui_name=self.tgel['text advtimer_err_1']).is_displayed())
        self.tg.be.inputbox(ui_name=self.tgel['inputbox adv_timer'], section=section, axes='following-sibling').set('\ue003')
        self.step.genStep("Validation for %s" % self.tgel['inputbox priority'])
        for neg in negValue("number", [1,254], True):
            self.step.genInfo("Invalid value %s" % neg)
            self.tg.be.inputbox(ui_name=self.tgel['inputbox priority'], section=section, axes='following-sibling').set(neg)
            time.sleep(1)
            if isinstance(neg, int) and neg > 254:
                assert_true(self.tg.be.text(ui_name=self.tgel['text priority_err_2'], ignore_hidden=True).is_displayed())
            else:
                assert_true(self.tg.be.text(ui_name=self.tgel['text priority_err_1'], ignore_hidden=True).is_displayed())
        
    def tearDown(self):
        try:
            Logout().logout()
        except Exception as e:
            self.step.genWarning("Exception: %s" % e)
        finally:
            Sel().quit()
