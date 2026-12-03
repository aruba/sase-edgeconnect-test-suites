import pytest
from api.common.gms_dependency import *

pytestmark = [
    pytest.mark.gms,
    pytest.mark.gms_configuration,
    pytest.mark.gms_configuration_templates,
    pytest.mark.tgsaasoptmization,
    pytest.mark.test_template_groups_saasopt_default_view,
    pytest.mark.sanity_test
]
class TestTemplateGroupssaasoptDefaultView(unittest.TestCase):
    """
    Verify the Sass optimization template in Default Template Group --default view
    author: zzhou
    """
    def setUp(self):
        self.step = StepGenerator(self.__class__.__doc__)
        assert_true(Login().login())
        self.tg =  TemplateGroups()
        self.els = dict(list(self.tg.be.el["gms_templates"].items()) + list(self.tg.be.el["gms_templates_saasoptimation"].items()))
        Menu().open(self.tg.menu_nav[0],self.tg.menu_nav[1])

    def test_TemplateGroupsaasoptDefaultView(self):
        self.step.genStep("Switch to Default Template Group and select Sass optimization template")
        self.tg.switchTempGroup(self.els["default_temp_group"])
        self.tg.switchTemplate(self.els["link tn_saas_optimization"])
        
        self.step.genStep("Verify the titles in %s" % self.els["link tn_saas_optimization"])
        sec = self.tg.be.icon(attr=self.els["icon temp_cont"]).xpath
        assert_true(self.tg.be.text(ui_name=self.els["text page_title"], section=sec).is_displayed())
        
        self.step.genStep("Verify the checkbox %s is enabled and displayed" % self.els["checkbox def_enable_saas_opt"])
        assert_true(self.tg.be.checkbox(ui_name=self.els["checkbox def_enable_saas_opt"]).is_displayed())
        assert_true(self.tg.be.checkbox(ui_name=self.els["checkbox def_enable_saas_opt"]).is_enabled())
        
        self.step.genStep("Verify the text %s is displayed" % self.els["text def_rtt_calc_int_hint"])
        assert_true(self.tg.be.text(ui_name=self.els["text def_rtt_calc_int_hint"], section=sec).is_displayed())
        
        self.step.genStep("Verify the inputbox %s is enabled and displayed" % self.els["inputbox def_rtt_calc_int"])
        assert_true(self.tg.be.checkbox(ui_name=self.els["inputbox def_rtt_calc_int"]).is_displayed())
        assert_true(self.tg.be.checkbox(ui_name=self.els["inputbox def_rtt_calc_int"]).is_enabled())
        
        self.step.genStep("Verify table header is displayed correctly")
        exp = list(self.tg.be.dict_filter(self.tg.be.el["gms_templates_saasoptimation"], ['table hdr_']).values())
        exp.sort()
        act = [x for x in self.tg.tb.header if x]
        act.sort()
        self.step.genInfo('Exp: %s, act: %s' % (exp, act))
        assert_equal(exp, act)
        
    def tearDown(self):
        
        try:
            Logout().logout()
        except Exception as e:
            self.step.genWarning("Exception: %s" % e)
        finally:
            Sel().quit()
