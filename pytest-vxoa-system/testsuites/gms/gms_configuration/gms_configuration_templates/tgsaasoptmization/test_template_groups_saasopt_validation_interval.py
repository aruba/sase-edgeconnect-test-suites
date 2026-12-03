import pytest
from api.common.gms_dependency import *

pytestmark = [
    pytest.mark.gms,
    pytest.mark.gms_configuration,
    pytest.mark.gms_configuration_templates,
    pytest.mark.tgsaasoptmization,
    pytest.mark.test_template_groups_saasopt_validation_interval
]
class TestTemplateGroupssaasoptValidationinterval(unittest.TestCase):
    """
    Verify 'RTT Calculation Interval' Validations -- saas-optimization
    author: zzhou
    """
    def setUp(self):
        self.step = StepGenerator(self.__class__.__doc__)
        assert_true(Login().login())
        
    def test_templateGroupssaasoptValidationinterval(self):
        self.tg = TemplateGroups()
        Menu().open(self.tg.menu_nav[0],self.tg.menu_nav[1])
        tg = self.tg
        self.els = els = dict(list(tg.be.el["gms_templates"].items()) + list(tg.be.el["gms_templates_saasoptimation"].items()))
        sec = self.tg.be.icon(attr=self.els["icon temp_cont"]).xpath

        tg.switchTemplate(els["link tn_saas_optimization"])
        
        self.step.genStep("check the inputbox -interval can get right information ")
        neg_values = random.randint(1441,70000)
        less_values = random.randint(-1,0)
        
        self.tg.be.inputbox(ui_name=self.els['inputbox def_rtt_calc_int'],section=sec).set(neg_values)
        time.sleep(0.5)
        assert_equal(self.tg.be.icon(attr=self.els['icon validmsg'],section=sec).text, self.els['text validation_more'])
        self.tg.be.inputbox(ui_name=self.els['inputbox def_rtt_calc_int'],section=sec).set(less_values)
        time.sleep(0.5)
        assert_equal(self.tg.be.icon(attr=self.els['icon validmsg'],section=sec).text, self.els['text validation_less'])

    def tearDown(self):
        try:
            Logout().logout()
        except Exception as e:
            self.step.genWarning("Exception: %s" % e)
        finally:
            Sel().quit()
