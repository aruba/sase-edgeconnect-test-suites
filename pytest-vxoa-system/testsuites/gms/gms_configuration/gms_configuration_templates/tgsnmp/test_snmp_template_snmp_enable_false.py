import pytest
from api.common.gms_dependency import *

pytestmark = [
    pytest.mark.gms,
    pytest.mark.gms_configuration,
    pytest.mark.gms_configuration_templates,
    pytest.mark.tgsnmp,
    pytest.mark.TestTGSNMPEnableFalse,
    pytest.mark.sanity_test
]
class TestTGSNMPEnableFalse(unittest.TestCase):
    """
    Verify the message has been display when SNMP_enable has been set to false
    author: llei
    """
    def setUp(self):
        self.step = StepGenerator(self.__class__.__doc__)
        assert_true(Login().login())
        self.tg =  TemplateGroups()
        self.els = dict(list(self.tg.be.el["gms_templates"].items()) + list(self.tg.be.el["vxoa_admin_snmp"].items()) + list(self.tg.be.el["gms_main_menu"].items()) + list(self.tg.be.el["gms_tree"].items()))
        Menu().open(self.tg.menu_nav[0], self.tg.menu_nav[1])
    
    def test_TGSNMPEnableFalse(self):
        self.temp = genRandomChar("alphabet", 8)
        self.is_def_tg_applied = False
        self.step.genStep("Create a new template group '%s'" % self.temp)
        self.tg.addTempGroup(self.temp)
        self.step.genStep("Set SNMP_enable to false")
        self.tg.switchTempGroup(self.temp)
        self.tg.switchTemplate(self.els["text snmp"])
        time.sleep(2)
        
        self.tg.be.checkbox(ui_name=self.els["checkbox enable_snmp"], ignore_hidden=True).set(False)
        self.step.genStep("Verify alert '%s' is displayed" % self.els['text message_snmp_enabled_false'])
        assert_true(self.tg.be.text(ui_name=self.els['text message_snmp_enabled_false']).is_displayed())
        assert_false(self.tg.be.text(ui_name=self.els['text trap_receivers']).is_displayed())
        assert_false(self.tg.be.text(ui_name=self.els['text snmp_v1_v2']).is_displayed())
        assert_false(self.tg.be.text(ui_name=self.els['text snmp_v3']).is_displayed())
        
    def tearDown(self):
        try:
            self.tg.delTempGroup()
            Logout().logout()
        except Exception as e:
            self.step.genWarning("Exception: %s" % e)
        finally:
            Sel().quit()
