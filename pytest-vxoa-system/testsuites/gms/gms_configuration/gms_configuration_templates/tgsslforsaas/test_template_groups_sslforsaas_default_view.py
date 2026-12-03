import pytest
from api.common.gms_dependency import *

pytestmark = [
    pytest.mark.gms,
    pytest.mark.gms_configuration,
    pytest.mark.gms_configuration_templates,
    pytest.mark.tgsslforsaas,
    pytest.mark.test_template_groups_sslforsaas_default_view,
    pytest.mark.sanity_test
]
class TestTemplateGroupsSslforsaasDefaultView(unittest.TestCase):
    """
    Verify the SSL for SaaS template in Default Template Group 
    author: zzhou
    """
    def setUp(self):
        self.step = StepGenerator(self.__class__.__doc__)
        assert_true(Login().login())
        self.tg =  TemplateGroups()
        self.els = dict(list(self.tg.be.el["gms_templates"].items()) + list(self.tg.be.el["gms_templates_sslforsaas"].items()))
        Menu().open(self.tg.menu_nav[0],self.tg.menu_nav[1])
        
    def test_TemplateGroupSslforsaasDefaultView(self):
        self.step.genStep("Switch to Default Template Group and select SSL for SaaS template")
        self.tg.switchTempGroup(self.els["default_temp_group"])
        self.tg.switchTemplate(self.els["link tn_sslforsaas"])
         
        self.step.genStep("Verify the titles in %s" % self.els["link tn_sslforsaas"])
        sec = self.tg.be.icon(attr=self.els["icon temp_cont"]).xpath
        assert_true(self.tg.be.text(ui_name=self.els["text sslforsaas_title"], section=sec).is_displayed())
        
        self.step.genStep("Verify the default option is %s" % self.els["radiobutton no_decrypt"])
        assert_true(self.tg.be.radiobutton(ui_name=self.els["radiobutton no_decrypt"], ignore_hidden=True, axes='preceding-sibling').value)
        assert_true(self.tg.be.radiobutton(ui_name=self.els["radiobutton builtin_ca"], ignore_hidden=True, axes='preceding-sibling').value) 
        assert_false(self.tg.be.radiobutton(ui_name=self.els["radiobutton decrypt_ca"], ignore_hidden=True, axes='preceding-sibling').value)
        assert_false(self.tg.be.radiobutton(ui_name=self.els["radiobutton custom_ca"], ignore_hidden=True, axes='preceding-sibling').value)
        
        self.step.genStep("verify the button is display and the radiobutton is displayed")
        self.tg.be.radiobutton(ui_name=self.els["radiobutton no_decrypt"], ignore_hidden=True, axes='preceding-sibling').is_displayed()
        self.tg.be.radiobutton(ui_name=self.els["radiobutton builtin_ca"], ignore_hidden=True, axes='preceding-sibling').is_displayed()
        self.tg.be.radiobutton(ui_name=self.els["radiobutton decrypt_ca"], ignore_hidden=True, axes='preceding-sibling').is_displayed()
        self.tg.be.radiobutton(ui_name=self.els["radiobutton custom_ca"], ignore_hidden=True, axes='preceding-sibling').is_displayed()
        self.tg.be.button(ui_name=self.els["button add_cert"],section=sec).is_displayed()
        self.tg.be.button(ui_name=self.els["button download_cert"],section=sec).is_displayed()
        self.tg.be.button(ui_name=self.els["button delete_cert"],section=sec).is_displayed()

        self.step.genStep("Verify the button is disabled")
        assert_false(self.tg.be.button(ui_name=self.els["button add_cert"],section=sec).is_enabled())
        assert_false(self.tg.be.button(ui_name=self.els["button download_cert"],section=sec).is_enabled())
        assert_false(self.tg.be.button(ui_name=self.els["button delete_cert"],section=sec).is_enabled())

    def tearDown(self):
        try:
            Logout().logout()
        except Exception as e:
            self.step.genWarning("Exception: %s" % e)
        finally:
            Sel().quit()
