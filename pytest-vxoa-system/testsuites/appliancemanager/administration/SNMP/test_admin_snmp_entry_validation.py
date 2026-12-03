import pytest
from api.common.apmgm_dependency import *

pytestmark = [
    pytest.mark.appliancemanager,
    pytest.mark.administration,
    pytest.mark.SNMP,
    pytest.mark.TestSNMPEntryValidation
]
class TestSNMPEntryValidation(unittest.TestCase):
    """
    Validation of Trap receivers entry
    author: yizhang
    """
    def setUp(self):
        self.step = StepGenerator(self.__class__.__doc__)
        assert_true(Login().login())
    
    def test_SNMPEntryValidation(self):
        snmp = AdminSNMP()
        els = snmp.be.el["vxoa_admin_snmp"]
        self.step.genStep("Click 'Add' button and verify the new entry")
        snmp.be.checkbox(ui_name=els["checkbox enable_snmp"], ignore_hidden=True).set(True)
        trap_tb = snmp.tb(table=snmp.be.icon(attr=els['icon trap_table'],ignore_hidden=True).xpath)

        trap_tb.delete()
        snmp.be.button(ui_name=els["button add"],section=snmp.be.icon(attr=els['icon addcontain'],ignore_hidden=True).xpath).click()
        trap_tb.set(value={els['table tr_host']:genIpAddr()[0]})
        snmp.be.button(ui_name=els["button apply"]).click(1)
        snmp.waitWaitingDialogInvisiable()
        
        self.step.genStep("Host field should be selected and highlighted")
        trap_tb.select(row= 1, column=els['table tr_version'], click=None)['selected']
        
        self.step.genStep("Community field can be empty")
        trap_tb.set(row = 1,value={els['table tr_community_username']:''})
        snmp.be.button(ui_name=els["button apply"]).click(1)
        snmp.waitWaitingDialogInvisiable()
        assert_false(snmp.parseSNMPRest(applianceGet(RestURL.SNMP))["Trap Receivers"][0][2])
        self.step.genStep("Community field is displayed with Password characters")
        psw_html = trap_tb.select(row=1, column=els['table tr_community_username'])['loc'].get_attribute("innerHTML")
        assert_true('type="password"' in psw_html)
        self.step.genStep("Community field has no restriction on length")
        comm_string = genRandomChar('alphabet', 8)
        trap_tb.set(row = 1,value={els['table tr_community_username']:comm_string})
        snmp.be.button(ui_name=els["button apply"]).click(1)
        snmp.waitWaitingDialogInvisiable()
        assert_equal(comm_string, snmp.parseSNMPRest(applianceGet(RestURL.SNMP))["Trap Receivers"][0][2])
        
        self.step.genStep("Version default value should be '%s'" % els["text ver_v1"])
        assert_equal(els["text ver_v1"], trap_tb.data([els['table tr_version']])[0][0])
        self.step.genStep("Version drop-down list should contain '%s' and '%s','%s'" % (els["text ver_v1"], els["text ver_v2c"],els["text ver_v3"]))
        ver_opts = snmp.be.select(section=trap_tb.select(row=1, column=els['table tr_version'])['xpath']).options
        assert_equal(ver_opts, [els["text ver_v1"], els["text ver_v2c"],els["text ver_v3"]])
        
        self.step.genStep("Enabled should be True")
        assert_true(trap_tb.data(columns=els['table tr_enabled'],included = True))
        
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
