import pytest
from api.common.apmgm_dependency import *

pytestmark = [
    pytest.mark.appliancemanager,
    pytest.mark.administration,
    pytest.mark.SNMP,
    pytest.mark.TestSNMPAddMaxEntries
]
class TestSNMPAddMaxEntries(unittest.TestCase):
    """
    Verify MAX entries in Trap Receivers table
    author: yizhang
    """
    def setUp(self):
        self.step = StepGenerator(self.__class__.__doc__)
        assert_true(Login().login())
    
    def test_SNMPAddMaxEntries(self):
        snmp = AdminSNMP()
        els = snmp.be.el["vxoa_admin_snmp"]

        self.step.genStep("Verify '%s' button is disabled" % els["button apply"])
        assert_false(snmp.be.button(ui_name=els["button apply"]).is_enabled())
        
        self.step.genStep("Add entries to Trap Receivers table to MAX")
        snmp.be.checkbox(ui_name=els["checkbox enable_snmp"], ignore_hidden=True).set(True)
        trap_tb = snmp.tb(table=snmp.be.icon(attr=els['icon trap_table'],ignore_hidden=True).xpath)
        while len(trap_tb.data()) < 3:
            snmp.be.button(ui_name=els["button add"],section=snmp.be.icon(attr=els['icon addcontain'],ignore_hidden=True).xpath).click()
            trap_tb.set(value={els['table tr_host']:genIpAddr()[0]})
            
        self.step.genStep("Verify Add button is disabled")
        assert_false(snmp.be.button(ui_name=els["button add"],section=snmp.be.icon(attr=els['icon addcontain'],ignore_hidden=True).xpath).is_enabled())
        
    def tearDown(self):
        try:
            Logout().logout()
        except Exception as e:
            self.step.genWarning("Exception: %s" % e)
        finally:
            Sel().quit()
