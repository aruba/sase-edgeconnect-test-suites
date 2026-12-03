import pytest
from api.common.gms_dependency import *

pytestmark = [
    pytest.mark.gms,
    pytest.mark.gms_configuration,
    pytest.mark.gms_configuration_templates,
    pytest.mark.tgsnmp,
    pytest.mark.TestTGSNMPSettingsValidation
]
class TestTGSNMPSettingsValidation(unittest.TestCase):
    """
    Verify the validations for Username Read-Only Community, Default Trap Community, Password fields
    author: yizhang
    """
    def setUp(self):
        self.step = StepGenerator(self.__class__.__doc__)
        assert_true(Login().login())
        self.tg =  TemplateGroups()
        self.els = dict(list(self.tg.be.el["gms_templates"].items()) + list(self.tg.be.el["vxoa_admin_snmp"].items()) + list(self.tg.be.el["gms_main_menu"].items()))
        Menu().open(self.tg.menu_nav[0], self.tg.menu_nav[1])
    
    def __btnStatWithError(self):
        time.sleep(5)
        btn_grp = self.tg.be.icon(attr=self.els['icon tmp_btn_grp']).loc
        assert_false(self.tg.be.button(ui_name=self.els["button add"]).is_enabled())
        assert_false(self.tg.be.button(ui_name=self.els["button save"], section=btn_grp).is_enabled())
        assert_false(self.tg.be.button(ui_name=self.els["button saveas"], section=btn_grp).is_enabled())
        assert_true(self.tg.be.button(ui_name=self.els["button cancel"], section=btn_grp).is_enabled())
    
    @property
    def __roComm(self):
        return self.tg.be.inputbox(ui_name=self.els["inputbox read_only_community"], ignore_hidden=True)
        
    @property
    def __dtComm(self):
        return self.tg.be.inputbox(ui_name=self.els["inputbox default_trap_community"], ignore_hidden=True)
    
    @property
    def __username(self):
        return self.tg.be.inputbox(ui_name=self.els["inputbox username"])
        
    @property
    def __authPsw(self):
        return self.tg.be.inputbox(ui_name=self.els["inputbox auth_psw"])
        
    @property
    def __priPsw(self):
        return self.tg.be.inputbox(ui_name=self.els["inputbox pri_psw"], num=2)
    
    def test_TGSNMPSettingsValidation(self):
        self.step.genStep("Create a new template group and switch to it")
        self.temp = genRandomChar("alphabet", 8)
        self.tg.addTempGroup(self.temp)
        self.tg.switchTempGroup(self.temp)
        self.tg.switchTemplate(self.els["text snmp"])
        self.tg.selectTemplates([self.els["text snmp"]])
        self.snmp_v3_tb = self.tg.tb(table=self.tg.be.icon(attr=self.els['icon v3_table_icon'],ignore_hidden=True).xpath)
        self.trap_rece_tb = self.tg.tb(table=self.tg.be.icon(attr=self.els['icon trap_table_icon'],ignore_hidden=True).xpath)
        
        self.tg.be.button(ui_name=self.els['button add'],section=self.els['text snmp_v3'],ignore_hidden=True).click(1)
        
        self.step.genStep("Input spec_char for username field")
        self.snmp_v3_tb.set(value={self.els['table v3_username']: genRandomChar(str_type = "spec_char",length=3)})
        self.step.genStep("Verify warning '%s' is displayed" % self.els["text validation_username_spec"])
        assert_true(self.tg.be.text(ui_name=self.els["text validation_username_spec"]).is_displayed())
        self.snmp_v3_tb.set(value={self.els['table v3_username']: '\ue003'})
        self.step.genStep("Verify warning '%s' is displayed" % self.els["text validation_username_empty"])
        assert_true(self.tg.be.text(ui_name=self.els["text validation_username_empty"]).is_displayed())
        self.step.genStep("Input one more character")
        self.snmp_v3_tb.set(value={self.els['table v3_username']: genRandomChar('alphabet',8)})
        
        self.step.genStep("Input 7 characters to Authentication Password field")
        self.snmp_v3_tb.set(value={self.els['table v3_auth_password']: genRandomChar('alphabet',7) + '\ue007'})
        self.step.genStep("Verify warning '%s' is displayed" % self.els["text alert_auth_psw"])
        self.__btnStatWithError()
        assert_true(self.tg.be.text(ui_name=self.els["text alert_auth_psw"]).is_displayed())
        
        self.step.genStep("Input one more character")
        self.snmp_v3_tb.set(row=1, value={self.els['table v3_auth_password']: genRandomChar('alphabet',8) + '\ue007'})
        
        self.step.genStep("Verify warning is gone")
        assert_false(self.tg.be.text(ui_name=self.els["text alert_auth_psw"]).is_displayed())
        
        self.step.genStep("Input 7 characters to Private Password field")
        self.snmp_v3_tb.set(row=1, value={self.els['table v3_pri_password']: genRandomChar('alphabet',7) + '\ue007'})
        
        self.step.genStep("Verify warning '%s' is displayed" % self.els["text alert_pri_psw"])
        assert_true(self.tg.be.text(ui_name=self.els["text alert_pri_psw"]).is_displayed())
        self.__btnStatWithError()
        
        self.step.genStep("Input one more character")
        self.snmp_v3_tb.set(row=1, value={self.els['table v3_pri_password']: genRandomChar('alphabet',8) + '\ue007'})
        
        self.step.genStep("Verify warning is gone")
        assert_false(self.tg.be.text(ui_name=self.els["text alert_pri_psw"]).is_displayed())
        self.tg.be.button(ui_name=self.els["button cancel"]).click(3)
        
    def tearDown(self):
        try:
            self.tg.delTempGroup()
            Logout().logout()
        except Exception as e:
            self.step.genWarning("Exception: %s" % e)
        finally:
            Sel().quit()
