import pytest
from api.common.apmgm_dependency import *

pytestmark = [
    pytest.mark.appliancemanager,
    pytest.mark.administration,
    pytest.mark.SNMP,
    pytest.mark.TestSNMPUpdateEntry
]
class TestSNMPUpdateEntry(unittest.TestCase):
    """
    Update entry in Trap Receivers table
    author: yizhang
    """
    def setUp(self):
        self.step = StepGenerator(self.__class__.__doc__)
        assert_true(Login().login())
        self.snmp = AdminSNMP()
        self.els = self.snmp.be.el["vxoa_admin_snmp"]
        self.step.genStep("Verify '%s' button status is disabled" % self.els["button apply"])
        assert_false(self.snmp.be.button(ui_name=self.els["button apply"]).is_enabled())
        self.snmp.be.checkbox(ui_name=self.els["checkbox enable_snmp"], ignore_hidden=True).set(True)
        self.trap_tb = self.snmp.tb(table=self.snmp.be.icon(attr=self.els['icon trap_table'],ignore_hidden=True).xpath)
        self.trap_tb.delete()
        self.snmp.be.button(ui_name=self.els["button add"],section=self.snmp.be.icon(attr=self.els['icon addcontain'],ignore_hidden=True).xpath).click()
        self.trap_tb.set(value={self.els['table tr_host']:genIpAddr()[0]})
        self.snmp.be.button(ui_name=self.els["button apply"]).click(1)
        self.snmp.waitWaitingDialogInvisiable()
        table = self.trap_tb.data([self.els['table tr_host'], self.els['table tr_version'], self.els['table tr_enabled']])                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                          
        rest = selColumns(self.snmp.parseSNMPRest(applianceGet(RestURL.SNMP))["Trap Receivers"],[0,1,3])
        assert_equal(table, rest)
        
    def test_SNMPUpdateEntry(self):
        self.step.genStep("Select one entry in Trap receiver table, change every field in the entry and then click Apply")
        set_entry = [genIpAddr()[0], self.els["text ver_v2c"],genRandomChar('alphabet', 8), False]
        self.trap_tb.set(row=1, value=set_entry)
        self.snmp.be.button(ui_name=self.els["button apply"]).click(1)
        self.snmp.waitWaitingDialogInvisiable()
        
        self.step.genStep("Check the entry with REST API")
        rest = self.snmp.parseSNMPRest(applianceGet(RestURL.SNMP))["Trap Receivers"]
        assert_equal(set_entry, rest[0])
        
    def tearDown(self):
        try:
            self.step.genStep("Clear all entries")
            self.trap_tb.delete()
            self.snmp.be.button(ui_name=self.els["button apply"]).click(1)
            self.snmp.waitWaitingDialogInvisiable()
            table = self.trap_tb.data([self.els['table tr_host'], self.els['table tr_version'], self.els['table tr_enabled']]) 
            rest = selColumns(self.snmp.parseSNMPRest(applianceGet(RestURL.SNMP))["Trap Receivers"],[0,1,3])
            assert_equal(table, rest)
            Logout().logout()
        except Exception as e:
            self.step.genWarning("Exception: %s" % e)
        finally:
            Sel().quit()
