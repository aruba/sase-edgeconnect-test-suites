import pytest
from api.common.gms_dependency import *

pytestmark = [
    pytest.mark.gms,
    pytest.mark.gms_configuration,
    pytest.mark.gms_configuration_templates,
    pytest.mark.tgsnmp,
    pytest.mark.TestTGSNMPDefaultView,
    pytest.mark.sanity_test
]
class TestTGSNMPDefaultView(unittest.TestCase):
    """
    Verify the SNMP template in Default Template Group 
    author: yizhang
    """
    def setUp(self):
        self.step = StepGenerator(self.__class__.__doc__)
        assert_true(Login().login())
        self.tg =  TemplateGroups()
        self.els = dict(list(self.tg.be.el["gms_templates"].items()) + list(self.tg.be.el["vxoa_admin_snmp"].items()) + list(self.tg.be.el["gms_main_menu"].items()))
        Menu().open(self.tg.menu_nav[0], self.tg.menu_nav[1])
        
        
    def test_TGSNMPDefaultView(self):
        self.step.genStep("Switch to Default Template Group and select SNMP template")
        self.tg.switchTempGroup(self.els["default_temp_group"])
        self.tg.switchTemplate(self.els["text snmp"])
        
        self.step.genStep("Verify the titles in SNMP Template")
        sec = self.tg.be.icon(attr=self.els["icon snmptg_ctn"]).xpath
        assert_true(self.tg.be.text(ui_name=self.els["text snmp"], section=sec).is_displayed())
        assert_true(self.tg.be.text(ui_name=self.els["text snmp_v1_v2"], section=sec).is_displayed())
        assert_true(self.tg.be.text(ui_name=self.els["text snmp_v3"], section=sec).is_displayed())
        assert_true(self.tg.be.text(ui_name=self.els["text trap_receivers"], section=sec).is_displayed())
        
        self.step.genStep("Verify the default settings in SNMP section")
        assert_true(self.tg.be.checkbox(ui_name=self.els["checkbox enable_snmp"], ignore_hidden=True).value)
        assert_true(self.tg.be.checkbox(ui_name=self.els["checkbox enable_snmp_traps"], ignore_hidden=True).value)
        assert_equal(self.tg.be.inputbox(ui_name=self.els["inputbox read_only_community"], ignore_hidden=True).value, self.els["text default_community"])
        assert_true(self.tg.be.checkbox(ui_name=self.els["checkbox enable_snmp_v1_v2"], ignore_hidden=True).value)
        assert_equal(self.tg.be.inputbox(ui_name=self.els["inputbox default_trap_community"], ignore_hidden=True).value, self.els["text default_community"])
        
        self.snmp_v3_tb = self.tg.tb(table=self.tg.be.icon(attr=self.els['icon v3_table_icon'],ignore_hidden=True).xpath)
        self.trap_rece_tb = self.tg.tb(table=self.tg.be.icon(attr=self.els['icon trap_table_icon'],ignore_hidden=True).xpath)
        
        self.step.genStep("Verify the table header in SNMP V3 section")
        assert_true(self.tg.be.button(ui_name=self.els["button add"]).is_enabled())
        act_hdr = [_f for _f in self.snmp_v3_tb.header if _f]
        exp_hdr = [self.els["table v3_enabled"], self.els["table v3_username"], self.els["table v3_auth_type"], self.els["table v3_auth_password"], self.els["table v3_pri_type"],self.els["table v3_pri_password"]]
        assert_equal(act_hdr, exp_hdr)
        
        self.step.genStep("Verify the table header in Trap Receivers section")
        assert_true(self.tg.be.button(ui_name=self.els["button add"]).is_enabled())
        trap_act_hdr = [_f for _f in self.trap_rece_tb.header if _f]
        exp_hdr = [self.els["table tr_host"], self.els["table tr_version"], self.els["table tr_community_username"], self.els["table tr_enabled"]]
        assert_equal(trap_act_hdr, exp_hdr)
        
    def tearDown(self):
        try:
            Logout().logout()
        except Exception as e:
            self.step.genWarning("Exception: %s" % e)
        finally:
            Sel().quit()
