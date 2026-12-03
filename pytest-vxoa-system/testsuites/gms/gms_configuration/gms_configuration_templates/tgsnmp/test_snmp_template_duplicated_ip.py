import pytest
from api.common.gms_dependency import *

pytestmark = [
    pytest.mark.gms,
    pytest.mark.gms_configuration,
    pytest.mark.gms_configuration_templates,
    pytest.mark.tgsnmp,
    pytest.mark.TestTGSNMPDuplicatedIP
]
class TestTGSNMPDuplicatedIP(unittest.TestCase):
    """
    Verify that user cannot set two Trap Receivers with same IP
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
        self.step.genStep("Verify buttons Save, Save As, Add are disabled, button Cancel is enabled")
        btn_grp = self.tg.be.icon(attr=self.els['icon tmp_btn_grp']).loc
        assert_false(self.tg.be.button(ui_name=self.els["button save"], section=btn_grp).is_enabled())
        assert_false(self.tg.be.button(ui_name=self.els["button saveas"], section=btn_grp).is_enabled())
        assert_false(self.tg.be.button(ui_name=self.els["button add"]).is_enabled())
        assert_true(self.tg.be.button(ui_name=self.els["button cancel"], section=btn_grp).is_enabled())
    
    def test_TGSNMPDuplicatedIP(self):
        self.step.genStep("Create a new template group and switch to it")
        self.temp = genRandomChar("alphabet", 8)
        self.tg.addTempGroup(self.temp)
        self.tg.switchTempGroup(self.temp)
        self.tg.switchTemplate(self.els["text snmp"])
        self.tg.be.button(ui_name=self.els["button save"], section=self.tg.be.icon(attr=self.els['icon tmp_btn_grp']).loc).click(3)
        
        self.trap_rece_tb = self.tg.tb(table=self.tg.be.icon(attr=self.els['icon trap_table_icon'],ignore_hidden=True).xpath)
        
        self.step.genStep("Create 2 trap receivers entries with same Host")
        host_values = genIpAddr(2)
        self.tg.be.icon(attr=self.els['icon add_section'],ignore_hidden=True).click(1)
        self.trap_rece_tb.set(value={self.els['table tr_host']:host_values[0]})
        self.tg.be.icon(attr=self.els['icon add_section'],ignore_hidden=True).click(1)
        self.trap_rece_tb.set(value={self.els['table tr_host']:host_values[0]})
        
        self.step.genStep("Verify alert message '%s' is displayed" % self.els["text alert_dup_ip"])
        self.__btnStatWithError()
        assert_true(self.tg.be.text(ui_name=self.els["text alert_dup_ip"]).is_displayed())
        
        self.step.genStep("Click on Cancel to restore")
        self.tg.be.button(ui_name=self.els["button cancel"]).click(3)
        
        self.step.genStep("Create 2 trap receivers entries and Save")
        self.tg.be.icon(attr=self.els['icon add_section'],ignore_hidden=True).click(1)
        self.trap_rece_tb.set(value={self.els['table tr_host']:host_values[0]})
        self.tg.be.icon(attr=self.els['icon add_section'],ignore_hidden=True).click(1)
        self.trap_rece_tb.set(value={self.els['table tr_host']:host_values[1]})
        self.tg.be.button(ui_name=self.els["button save"]).click(1)
        self.tg.waitWaitingDialogInvisiable()
        
        self.step.genStep("Update 'Host' field to let the entries have same ip address")
        self.trap_rece_tb.set(row=host_values[0], value={self.els['table tr_host']:host_values[1]})
        
        self.step.genStep("Verify alert message '%s' is displayed" % self.els["text alert_dup_ip"])
        self.__btnStatWithError()
        assert_true(self.tg.be.text(ui_name=self.els["text alert_dup_ip"]).is_displayed())
        
    def tearDown(self):
        try:
            self.tg.delTempGroup()
            Logout().logout()
        except Exception as e:
            self.step.genWarning("Exception: %s" % e)
        finally:
            Sel().quit()
