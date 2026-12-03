import pytest
from api.common.gms_dependency import *

pytestmark = [
    pytest.mark.gms,
    pytest.mark.gms_configuration,
    pytest.mark.gms_configuration_templates,
    pytest.mark.tgsslcerts,
    pytest.mark.test_template_groups_sslcerts_default_view,
    pytest.mark.sanity_test
]
class TestTemplateGroupsSslcertsDefaultView(unittest.TestCase):
    """
    Verify the SSL Certificate template in Default Template Group 
    author: xjiang
    """
    def setUp(self):
        self.step = StepGenerator(self.__class__.__doc__)
        assert_true(Login().login())
        self.tg =  TemplateGroups()
        self.els = dict(list(self.tg.be.el["gms_templates"].items()) + list(self.tg.be.el["gms_templates_sslcerts"].items()) + list(self.tg.be.el["gms_main_menu"].items()))
        Menu().open(self.tg.menu_nav[0],self.tg.menu_nav[1])

    def test_TemplateGroupSslcertsDefaultView(self):
        self.step.genStep("Switch to Default Template Group and select SSL Certificates template")
        self.tg.switchTempGroup(self.els["default_temp_group"])
        self.tg.switchTemplate(self.els["link tn_sslcerts"])
        
        self.step.genStep("Verify the titles in %s" % self.els["link tn_sslcerts"])
        sec = self.tg.be.icon(attr=self.els["icon temp_cont"]).xpath
        assert_true(self.tg.be.text(ui_name=self.els["text sslcerts_temp_title"], section=sec).is_displayed())
        
        self.step.genStep("Verify the default option is %s" % self.els["radiobutton merge"])
        assert_true(self.tg.be.radiobutton(ui_name=self.els["radiobutton merge"], ignore_hidden=True, axes='preceding-sibling').value)
        assert_false(self.tg.be.radiobutton(ui_name=self.els["radiobutton replace"], ignore_hidden=True, axes='preceding-sibling').value)

        self.step.genStep("Verify the button %s is enabled" % self.els["button addcert"])
        assert_true(self.tg.be.button(ui_name=self.els["button addcert"]).is_enabled())

        self.step.genStep("Verify table header is displayed correctly")
        exp = list(self.tg.be.dict_filter(self.tg.be.el["gms_templates_sslcerts"], ['table hdr_']).values())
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
