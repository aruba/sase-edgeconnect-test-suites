import pytest
from api.common.apmgm_dependency import *

pytestmark = [
    pytest.mark.appliancemanager,
    pytest.mark.administration,
    pytest.mark.SNMP,
    pytest.mark.TestSNMPApplyChanges
]
class TestSNMPApplyChanges(unittest.TestCase):
    """
    Verify Applying SNMP section changes
    author: yizhang
    """
    def setUp(self):
        self.step = StepGenerator(self.__class__.__doc__)
        assert_true(Login().login())
    
    def test_SNMPApplyChanges(self):
        snmp = AdminSNMP()
        els = snmp.be.el["vxoa_admin_snmp"]
        set_def_ro_comm = els["text default_community"]
        set_def_dt_comm = els["text default_community"]
        set_en_snmp = not snmp.be.checkbox(ui_name=els["checkbox enable_snmp"], ignore_hidden=True).value
        set_en_snmp_traps = not snmp.be.checkbox(ui_name=els["checkbox enable_snmp_traps"], ignore_hidden=True).value
        set_dt_comm = genRandomChar("alphabet", 8)
        
        self.step.genStep("Check '%s' button status" % els["button apply"])
        assert_false(snmp.be.button(ui_name=els["button apply"]).is_enabled())
        
        self.step.genStep("Change 'Enable SNMP', 'Enable SNMP Traps', 'Default Trap Community' setting and click 'Apply'")
        snmp.be.checkbox(ui_name=els["checkbox enable_snmp"], ignore_hidden=True).set(set_en_snmp)
        snmp.be.checkbox(ui_name=els["checkbox enable_snmp_traps"], ignore_hidden=True).set(set_en_snmp_traps)
        snmp.be.inputbox(ui_name=els["inputbox default_trap_community"], ignore_hidden=True).set(set_dt_comm)
        snmp.be.button(ui_name=els["button apply"]).click(1)
        snmp.waitWaitingDialogInvisiable()
        
        self.step.genStep("Verify apply message '%s' is displayed" % els["text apply_msg"])
        assert_true(snmp.be.text(ui_name=els["text apply_msg"]).is_displayed())
        
        self.step.genStep("Check settings with REST API")
        rest_data = snmp.parseSNMPRest(applianceGet(RestURL.SNMP))
        assert_equal(rest_data[els["checkbox enable_snmp"]], set_en_snmp)
        assert_equal(rest_data[els["checkbox enable_snmp_traps"]], set_en_snmp_traps)
        assert_equal(rest_data[els["inputbox default_trap_community"]], set_dt_comm, "Default Trap Community not equal")
        
        self.step.genStep("Restore settings")
        snmp.be.checkbox(ui_name=els["checkbox enable_snmp"], ignore_hidden=True).set(not set_en_snmp)
        snmp.be.checkbox(ui_name=els["checkbox enable_snmp_traps"], ignore_hidden=True).set(not set_en_snmp_traps)
        snmp.be.inputbox(ui_name=els["inputbox default_trap_community"], ignore_hidden=True).set(set_def_dt_comm)
        snmp.be.button(ui_name=els["button apply"]).click(1)
        snmp.waitWaitingDialogInvisiable()
        
        self.step.genStep("Check settings with REST API")
        rest_data = snmp.parseSNMPRest(applianceGet(RestURL.SNMP))
        assert_equal(rest_data[els["checkbox enable_snmp"]], not set_en_snmp)
        assert_equal(rest_data[els["checkbox enable_snmp_traps"]], not set_en_snmp_traps)
        assert_equal(rest_data[els["inputbox default_trap_community"]], set_def_dt_comm, "Default Trap Community not equal")
        
    def tearDown(self):
        try:
            Logout().logout()
        except Exception as e:
            self.step.genWarning("Exception: %s" % e)
        finally:
            Sel().quit()
