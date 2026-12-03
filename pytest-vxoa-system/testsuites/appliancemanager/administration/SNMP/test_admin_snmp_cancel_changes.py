import pytest
from api.common.apmgm_dependency import *

pytestmark = [
    pytest.mark.appliancemanager,
    pytest.mark.administration,
    pytest.mark.SNMP,
    pytest.mark.TestSNMPCancelChanges
]
class TestSNMPCancelChanges(unittest.TestCase):
    """
    Verify the functionality of 'Cancel' button
    author: yizhang
    """
    def setUp(self):
        self.step = StepGenerator(self.__class__.__doc__)
        assert_true(Login().login())
    
    def test_SNMPCancelChanges(self):
        snmp = AdminSNMP()
        els = snmp.be.el["vxoa_admin_snmp"]

        self.step.genStep("Modify 'SNMP' section settings")
        orig_enable_snmp = snmp.be.checkbox(ui_name=els["checkbox enable_snmp"], ignore_hidden=True).value
        set_enable_snmp = not orig_enable_snmp
        orig_enable_snmp_traps = snmp.be.checkbox(ui_name=els["checkbox enable_snmp_traps"], ignore_hidden=True).value
        set_enable_snmp_traps = not orig_enable_snmp_traps
        orig_dt_comm = snmp.be.inputbox(ui_name=els["inputbox default_trap_community"], ignore_hidden=True).value
        set_dt_comm = genRandomChar(None, len(orig_dt_comm)+1)
        
        snmp.be.checkbox(ui_name=els["checkbox enable_snmp"], ignore_hidden=True).set(set_enable_snmp)
        snmp.be.checkbox(ui_name=els["checkbox enable_snmp_traps"], ignore_hidden=True).set(set_enable_snmp_traps)
        snmp.be.inputbox(ui_name=els["inputbox default_trap_community"], ignore_hidden=True).set(set_dt_comm)
        
        self.step.genStep("Click Cancel and verify settings are restored")
        snmp.be.button(ui_name=els["button cancel"]).click()
        assert_equal(snmp.be.checkbox(ui_name=els["checkbox enable_snmp"], ignore_hidden=True).value, orig_enable_snmp, "Enable SNMP not equal")
        assert_equal(snmp.be.checkbox(ui_name=els["checkbox enable_snmp_traps"], ignore_hidden=True).value, orig_enable_snmp_traps, "Enable SNMP Traps not equal")
        assert_equal(len(snmp.be.inputbox(ui_name=els["inputbox default_trap_community"], ignore_hidden=True).value), len(orig_dt_comm), "Length of Default Trap Community not equal")
        
        self.step.genStep("Apply and Cancel buttons should be disabled")
        assert_false(snmp.be.button(ui_name=els["button apply"]).is_enabled())
        assert_false(snmp.be.button(ui_name=els["button cancel"]).is_enabled())
        
        self.step.genStep("Modify 'SNMP V3' section settings")
        snmp.be.checkbox(ui_name=els["checkbox enable_snmp"], ignore_hidden=True).set(True)
        trap_tb = snmp.tb(table=snmp.be.icon(attr=els['icon trap_table'],ignore_hidden=True).xpath)
        v3_tb = snmp.tb(table=snmp.be.icon(attr=els['icon v3_table_icon'],ignore_hidden=True).xpath)
        orig_v3_table = v3_tb.data()
        snmp.be.button(ui_name=els["button add"],section=snmp.be.icon(attr=els['icon v3_add'],ignore_hidden=True).xpath).click()
        
        self.step.genStep("Click Cancel and verify settings are restored")
        snmp.be.button(ui_name=els["button cancel"]).click()
        assert_equal(v3_tb.data(), orig_v3_table)
        
        self.step.genStep("Apply and Cancel buttons should be disabled")
        assert_false(snmp.be.button(ui_name=els["button apply"]).is_enabled())
        assert_false(snmp.be.button(ui_name=els["button cancel"]).is_enabled())
        
        self.step.genStep("Modify 'SNMP V3' section table: add a new entry")
        v3_tb.delete()
        snmp.be.button(ui_name=els["button add"],section=snmp.be.icon(attr=els['icon v3_add'],ignore_hidden=True).xpath).click()
        v3_tb.set(value={els['table v3_username']:genRandomChar('alphabet',8)})
        snmp.be.button(ui_name=els["button apply"]).click(1)
        snmp.waitWaitingDialogInvisiable()
        second_table = v3_tb.data()
        v3_tb.set(row=1, value=[True, genRandomChar('alphabet', 8),'SHA1',genRandomChar(None, 8),'AES-128', genRandomChar(None, 8)])
        self.step.genStep("Click Cancel and verify settings are restored")
        snmp.be.button(ui_name=els["button cancel"]).click()
        assert_equal(v3_tb.data(), second_table)
        
        self.step.genStep("Apply and Cancel buttons should be disabled")
        assert_false(snmp.be.button(ui_name=els["button apply"]).is_enabled())
        assert_false(snmp.be.button(ui_name=els["button cancel"]).is_enabled())

        self.step.genStep("Clear all entries")
        v3_tb.delete()
        snmp.be.button(ui_name=els["button apply"]).click(1)
        snmp.waitWaitingDialogInvisiable()
        
        self.step.genStep("Modify Trap Receivers table: add a new entry")
        orig_table = trap_tb.data()
        snmp.be.button(ui_name=els["button add"],section=snmp.be.icon(attr=els['icon addcontain'],ignore_hidden=True).xpath).click()
        
        self.step.genStep("Click Cancel and verify settings are restored")
        snmp.be.button(ui_name=els["button cancel"]).click()
        assert_equal(trap_tb.data(), orig_table)
        
        self.step.genStep("Apply and Cancel buttons should be disabled")
        assert_false(snmp.be.button(ui_name=els["button apply"]).is_enabled())
        assert_false(snmp.be.button(ui_name=els["button cancel"]).is_enabled())
        
        self.step.genStep("Modify Trap Receivers table: update an existing entry")
        trap_tb.delete()
        snmp.be.button(ui_name=els["button add"],section=snmp.be.icon(attr=els['icon addcontain'],ignore_hidden=True).xpath).click()
        trap_tb.set(value={els['table tr_host']:genIpAddr()[0]})
        snmp.be.button(ui_name=els["button apply"]).click(1)
        snmp.waitWaitingDialogInvisiable()
        orig_table = trap_tb.data()
        trap_tb.set(row=1, value=[genIpAddr()[0], 'v2c', genRandomChar(None, 8), False])
        
        self.step.genStep("Click Cancel and verify settings are restored")
        snmp.be.button(ui_name=els["button cancel"]).click()
        assert_equal(trap_tb.data(), orig_table)
        
        self.step.genStep("Apply and Cancel buttons should be disabled")
        assert_false(snmp.be.button(ui_name=els["button apply"]).is_enabled())
        assert_false(snmp.be.button(ui_name=els["button cancel"]).is_enabled())
        
        self.step.genStep("Clear all entries")
        trap_tb.delete()
        snmp.be.button(ui_name=els["button apply"]).click(1)
        snmp.waitWaitingDialogInvisiable()
       
    def tearDown(self):
        try:
            Logout().logout()
        except Exception as e:
            self.step.genWarning("Exception: %s" % e)
        finally:
            Sel().quit()
