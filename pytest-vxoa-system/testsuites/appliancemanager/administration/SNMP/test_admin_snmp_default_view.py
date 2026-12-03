import pytest
from api.common.apmgm_dependency import *

pytestmark = [
    pytest.mark.appliancemanager,
    pytest.mark.administration,
    pytest.mark.SNMP,
    pytest.mark.TestSNMPDefaultView
]
class TestSNMPDefaultView(unittest.TestCase):
    """
    Verify default view of Administration - SNMP page
    author: yizhang
    """
    def setUp(self):
        self.step = StepGenerator(self.__class__.__doc__)
        assert_true(Login().login())
    
    def test_SNMPDefaultView(self):
        snmp = AdminSNMP()
        els = snmp.be.el["vxoa_admin_snmp"]
        self.step.genStep("Verify page title '%s' is displayed" % els["text title"])
        assert_true(snmp.be.text(ui_name=els["text title"], section=snmp.be.icon(attr=els['icon snmp_section']).xpath).is_displayed())
        
        self.step.genStep("Verify the help content")
        snmp.be.text(ui_name=snmp.be.el['common_element']['text help']).click(2)
        assert_true(snmp.be.icon(attr=snmp.be.el['common_element']['icon help_content']).is_displayed())
        snmp.be.text(ui_name=snmp.be.el['common_element']['text help']).click(2)
        assert_false(snmp.be.icon(attr=snmp.be.el['common_element']['icon help_content']).is_displayed())
        
        self.step.genStep("Verify '%s' and '%s' buttons are disabled" % (els["button apply"], els["button cancel"]))
        assert_false(snmp.be.button(ui_name=els["button apply"]).is_enabled())
        assert_false(snmp.be.button(ui_name=els["button cancel"]).is_enabled())
        
        orig_enable_snmp = snmp.be.checkbox(ui_name=els["checkbox enable_snmp"], ignore_hidden=True).value
        if orig_enable_snmp:
            self.step.genStep("Verify SNMP configuration section")
            self.step.genInfo("Checkbox '%s' should be selected" % els["checkbox enable_snmp"])
            assert_true(snmp.be.checkbox(ui_name=els["checkbox enable_snmp"], ignore_hidden=True).value)
            enable_traps = snmp.be.checkbox(ui_name=els["checkbox enable_snmp_traps"], ignore_hidden=True)
            default_com = snmp.be.inputbox(ui_name=els["inputbox default_trap_community"],ignore_hidden=True)
            enable_v1 = snmp.be.checkbox(ui_name=els["checkbox enable_snmp_v1_v2"], ignore_hidden=True)
            assert_true(enable_traps.is_displayed() and enable_traps.is_enabled())
            assert_true(default_com.is_displayed() and default_com.is_enabled())
            assert_true(enable_v1.is_displayed() and enable_v1.is_enabled())
            if enable_v1.value == False:
                assert_true(snmp.be.inputbox(ui_name=els["inputbox read_only_community"], ignore_hidden=True).is_displayed())
                assert_false(snmp.be.inputbox(ui_name=els["inputbox read_only_community"], ignore_hidden=True).is_enabled())
            for i in ["read_only_", "default_trap_"]:
                self.step.genStep("Clear input field '%s', verify alert is displayed" % els["inputbox " + i + "community"])
                snmp.be.checkbox(ui_name=els["checkbox enable_snmp_v1_v2"], ignore_hidden=True).set(True)
                snmp.be.inputbox(ui_name=els["inputbox " + i + "community"], ignore_hidden=True).set('\ue003')
                assert_false(snmp.be.button(ui_name=els["button add"]).is_enabled())
                assert_false(snmp.be.button(ui_name=els["button apply"]).is_enabled())
                assert_true(snmp.be.button(ui_name=els["button cancel"]).is_enabled())
                assert_true(snmp.be.text(ui_name=els["text alert_" + i + "community"]).is_displayed())
                snmp.be.inputbox(ui_name=els["inputbox " + i + "community"], ignore_hidden=True).set(els["text default_community"])
            trap_tb = snmp.tb(table=snmp.be.icon(attr=els['icon trap_table'],ignore_hidden=True).xpath)
            v3_tb = snmp.tb(table=snmp.be.icon(attr=els['icon v3_table_icon'],ignore_hidden=True).xpath)
        
            self.step.genStep("Verify Trap Receivers table")
            exp_hd = [els["table tr_host"], els["table tr_version"], els["table tr_community_username"], els["table tr_enabled"]]
            act_hd = [_f for _f in trap_tb.header if _f]
            self.step.genInfo("Table header should be %s" % exp_hd)
            assert_equal(exp_hd, act_hd)
            self.step.genInfo("'%s' button should be disabled when 3 entries are in the table" % els["button add"])
            while len(trap_tb.data()) < 3:
                snmp.be.button(ui_name=els["button add"],section=snmp.be.icon(attr=els['icon addcontain'],ignore_hidden=True).xpath).click()
                trap_tb.set(value={els['table tr_host']:genIpAddr()[0]})
            assert_false(snmp.be.button(ui_name=els["button add"],section=snmp.be.icon(attr=els['icon addcontain'],ignore_hidden=True).xpath).is_enabled())
            
            self.step.genStep("verify snmp v3 table")
            exp_v3_hd = [els["table tr_enabled"], els["table v3_username"], els["table v3_auth_type"], els["table v3_auth_password"],els["table v3_pri_type"],els["table v3_pri_password"]]
            act_v3_hd = [_f for _f in v3_tb.header if _f]
            self.step.genInfo("Table header should be %s" % exp_v3_hd)
            assert_equal(exp_v3_hd, act_v3_hd)
        else:
            self.step.genStep("Verify SNMP configuration section")
            self.step.genInfo("Checkbox '%s' should benot selected" % els["checkbox enable_snmp"])
            assert_false(snmp.be.checkbox(ui_name=els["checkbox enable_snmp"], ignore_hidden=True).value)
            assert_true(snmp.be.checkbox(ui_name=els["checkbox enable_snmp_traps"], ignore_hidden=True).is_displayed())
            assert_true(snmp.be.text(ui_name=els["text message_snmp_enabled_false"],ignore_hidden=True).is_displayed())
            assert_true(snmp.be.inputbox(ui_name=els["inputbox default_trap_community"],ignore_hidden=True).is_displayed())
            snmp.be.inputbox(ui_name=els["inputbox default_trap_community"], ignore_hidden=True).set('\ue003')
            assert_false(snmp.be.button(ui_name=els["button apply"]).is_enabled())
            assert_true(snmp.be.button(ui_name=els["button cancel"]).is_enabled())
            snmp.be.button(ui_name=els["button cancel"]).click(1)

    def tearDown(self):
        try:
            Logout().logout()
        except Exception as e:
            self.step.genWarning("Exception: %s" % e)
        finally:
            Sel().quit()
