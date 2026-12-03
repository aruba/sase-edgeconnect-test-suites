import pytest
from api.common.gms_dependency import *

pytestmark = [
    pytest.mark.gms,
    pytest.mark.gms_configuration,
    pytest.mark.gms_configuration_templates,
    pytest.mark.tgsslforsaas,
    pytest.mark.test_template_groups_sslforsaas_verify_decrypt_use
]
class TestTemplateGroupsSslforsaasverifydecryptuse(unittest.TestCase):
    """
    Verify the SSL for SaaS decrypt-use-ca certificate radiobutton function in New template group
    author: zzhou
    """
    def setUp(self):
        self.step = StepGenerator(self.__class__.__doc__)
        assert_true(Login().login())
        self.tg =  TemplateGroups()
        self.els = dict(list(self.tg.be.el["gms_templates"].items()) + list(self.tg.be.el["gms_templates_sslforsaas"].items()))
        Menu().open(self.tg.menu_nav[0],self.tg.menu_nav[1])
        self.panel = self.tg.be.icon(attr=self.tg.el['icon temp_control_panel']).xpath
        self.save_btn = self.tg.be.button(ui_name=self.tg.el['button save'], section=self.panel)

    def test_TemplateGroupSslforsaasverifydecryptuse(self):
        self.step.genStep("create a new template group")
        self.groupname = genRandomChar('alphabet', 8)
        self.step.genStep("Create a new template group %s" % self.groupname)
        self.tg.addTempGroup(self.groupname)
        self.step.genStep("Switch to template %s." % self.els["link tn_sslforsaas"])
        self.tg.switchTemplate(self.els["link tn_sslforsaas"])

        self.step.genStep("choose Decrypt - Use CA Certificate")
        self.tg.be.radiobutton(ui_name=self.els["radiobutton decrypt_ca"], ignore_hidden=True, axes='preceding-sibling').set()
        self.tg.be.button(ui_name=self.els["button approve"], ignore_hidden=True,section=self.els['section ssl_decypt']).click(1)
        self.save_btn.click(1)
        self.tg.waitWaitingDialogInvisiable()
        
        self.step.genInfo("check the status")
        assert_false(self.tg.be.radiobutton(ui_name=self.els["radiobutton no_decrypt"], ignore_hidden=True, axes='preceding-sibling').value)
        assert_true(self.tg.be.radiobutton(ui_name=self.els["radiobutton decrypt_ca"], ignore_hidden=True, axes='preceding-sibling').value) 
        
        self.step.genStep("choose back to Do Not Decrypt SSL Traffic")
        self.tg.be.radiobutton(ui_name=self.els["radiobutton no_decrypt"], ignore_hidden=True, axes='preceding-sibling').set(True)
        self.save_btn.click(1)
        self.tg.waitWaitingDialogInvisiable()
        assert_true(self.tg.be.radiobutton(ui_name=self.els["radiobutton no_decrypt"], ignore_hidden=True, axes='preceding-sibling').value)
        
        self.step.genStep("repeat again to choose Decrypt-use CA certificate, at last cancel")
        self.tg.be.radiobutton(ui_name=self.els["radiobutton decrypt_ca"], ignore_hidden=True, axes='preceding-sibling').set()
        self.tg.be.button(ui_name=self.els["button ssl_cancel"], ignore_hidden=True,section=self.els['section ssl_decypt']).click(2)
        assert_true(self.tg.be.radiobutton(ui_name=self.els["radiobutton no_decrypt"], ignore_hidden=True, axes='preceding-sibling').value)

    def tearDown(self):
        try:
            self.tg.delTempGroup()
            Logout().logout()
        except Exception as e:
            self.step.genWarning("Exception: %s" % e)
        finally:
            Sel().quit()
