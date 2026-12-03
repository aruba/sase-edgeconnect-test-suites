import pytest
from api.common.apmgm_dependency import *

pytestmark = [
    pytest.mark.appliancemanager,
    pytest.mark.administration,
    pytest.mark.SNMP,
    pytest.mark.TestSNMPAddDelEntry
]
class TestSNMPAddDelEntry(unittest.TestCase):
    """
    Add/delete entries in Trap Receivers table
    author: yizhang
    """
    def setUp(self):
        self.step = StepGenerator(self.__class__.__doc__)
        assert_true(Login().login())
    
    def __checkRestAPI(self):
        table_data = self.trap_tb.data([self.els['table tr_host'], self.els['table tr_version'], self.els['table tr_enabled']])                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                                          
        rest_data = selColumns(self.snmp.parseSNMPRest(applianceGet(RestURL.SNMP))["Trap Receivers"],[0,1,3])
        assert_true(assertRecordsEqual(rest_data, table_data))
    
    def test_SNMPAddDelEntry(self):
        self.snmp = AdminSNMP()
        els = self.els = self.snmp.be.el["vxoa_admin_snmp"]
        self.snmp.be.checkbox(ui_name=els["checkbox enable_snmp"], ignore_hidden=True).set(True)
        self.trap_tb = self.snmp.tb(table=self.snmp.be.icon(attr=self.els['icon trap_table'],ignore_hidden=True).xpath)
        ips = genIpAddr(3)
        host1 = ips[0]
        host2 = ips[1]
        host3 = ips[2]
        
        self.step.genStep("Add one entry and click Apply")
        self.trap_tb.delete()
        self.snmp.be.button(ui_name=els["button add"],section=self.snmp.be.icon(attr=els['icon addcontain'],ignore_hidden=True).xpath).click()
        self.trap_tb.set(value={els['table tr_host']:host1})
        self.snmp.be.button(ui_name=els["button apply"]).click(1)
        self.snmp.waitWaitingDialogInvisiable()
        self.step.genStep("Verify '%s' button is disabled" % els["button apply"])
        assert_false(self.snmp.be.button(ui_name=els["button apply"]).is_enabled())
        
        self.step.genStep("Check settings with REST API")
        self.__checkRestAPI()
        
        self.step.genStep("Delete the entry and click Apply")
        self.trap_tb.delete()
        self.snmp.be.button(ui_name=els["button apply"]).click(1)
        self.snmp.waitWaitingDialogInvisiable()
        
        self.step.genStep("Check settings with REST API")
        self.__checkRestAPI()
        
        self.step.genStep("Add 3 entries(maximum) and click Apply")
        self.snmp.be.button(ui_name=els["button add"],section=self.snmp.be.icon(attr=els['icon addcontain'],ignore_hidden=True).xpath).click()
        self.trap_tb.set(value={els['table tr_host']:host3})
        self.snmp.be.button(ui_name=els["button add"],section=self.snmp.be.icon(attr=els['icon addcontain'],ignore_hidden=True).xpath).click()
        self.trap_tb.set(value={els['table tr_host']:host2})
        self.snmp.be.button(ui_name=els["button add"],section=self.snmp.be.icon(attr=els['icon addcontain'],ignore_hidden=True).xpath).click()
        self.trap_tb.set(value={els['table tr_host']:host1})
        self.snmp.be.button(ui_name=els["button apply"]).click(1)
        self.snmp.waitWaitingDialogInvisiable()
        
        self.step.genStep("Check settings with REST API")
        self.__checkRestAPI()
        
        self.step.genStep("Delete an entry and click Apply")
        self.trap_tb.delete(host2)
        self.snmp.be.button(ui_name=els["button apply"]).click(1)
        self.snmp.waitWaitingDialogInvisiable()
        
        self.step.genStep("Check settings with REST API")
        self.__checkRestAPI()
        
        self.step.genStep("Clear all entries and click Apply")
        self.trap_tb.delete()
        self.snmp.be.button(ui_name=els["button apply"]).click(1)
        self.snmp.waitWaitingDialogInvisiable()
        
        self.step.genStep("Check settings with REST API")
        self.__checkRestAPI()
        
    def tearDown(self):
        try:
            Logout().logout()
        except Exception as e:
            self.step.genWarning("Exception: %s" % e)
        finally:
            Sel().quit()
