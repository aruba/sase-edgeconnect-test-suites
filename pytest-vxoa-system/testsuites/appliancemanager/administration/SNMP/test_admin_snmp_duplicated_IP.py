import pytest
from api.common.apmgm_dependency import *

pytestmark = [
    pytest.mark.appliancemanager,
    pytest.mark.administration,
    pytest.mark.SNMP,
    pytest.mark.TestSNMPDuplicatedIP
]
class TestSNMPDuplicatedIP(unittest.TestCase):
    """
    Verify that user cannot set two Trap Receivers with same IP
    author: yizhang
    """
    def setUp(self):
        self.step = StepGenerator(self.__class__.__doc__)
        assert_true(Login().login())
    
    def test_SNMPDuplicatedIP(self):
        snmp = AdminSNMP()
        els = snmp.be.el["vxoa_admin_snmp"]
        ips = genIpAddr(2)
        
        self.step.genStep("Create 2 trap receivers entries")
        snmp.be.checkbox(ui_name=els["checkbox enable_snmp"], ignore_hidden=True).set(True)
        trap_tb = snmp.tb(table=snmp.be.icon(attr=els['icon trap_table'],ignore_hidden=True).xpath)
        trap_tb.delete()
        snmp.be.button(ui_name=els["button add"],section=snmp.be.icon(attr=els['icon addcontain'],ignore_hidden=True).xpath).click()
        trap_tb.set(value={els['table tr_host']:ips[0]})
        snmp.be.button(ui_name=els["button add"],section=snmp.be.icon(attr=els['icon addcontain'],ignore_hidden=True).xpath).click()
        trap_tb.set(value={els['table tr_host']:ips[1]})
        snmp.be.button(ui_name=els["button apply"]).click(1)
        snmp.waitWaitingDialogInvisiable()
        table_data = trap_tb.data([els['table tr_host'], els['table tr_version'], els['table tr_enabled']])
            
        self.step.genStep("Update 'Host' field to let the entries have same ip address")
        trap_tb.set(row=ips[1], value={els['table tr_host']:ips[0]})
        
        self.step.genStep("Click Apply button and verify alert '%s' is displayed" % els["text alert_dup_ip"])
        snmp.be.button(ui_name=els["button apply"]).click()
        assert_true(snmp.be.text(ui_name=els["text alert_dup_ip"]).is_displayed())
        
        self.step.genStep("Verify the entries with same ip address are not saved")
        rest_data = selColumns(snmp.parseSNMPRest(applianceGet(RestURL.SNMP))["Trap Receivers"], [0,1,3])
        assert_true(assertRecordsEqual(rest_data, table_data))
        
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
