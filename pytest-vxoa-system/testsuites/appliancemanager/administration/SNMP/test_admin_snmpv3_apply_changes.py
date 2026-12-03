import pytest
from api.common.apmgm_dependency import *
import session

pytestmark = [
    pytest.mark.appliancemanager,
    pytest.mark.administration,
    pytest.mark.SNMP,
    pytest.mark.TestSNMPv3ApplyChanges
]
class TestSNMPv3ApplyChanges(unittest.TestCase):
    """
    Verify Applying SNMP V3 (admin) section changes
    author: yizhang
    """
    def setUp(self):
        self.step = StepGenerator(self.__class__.__doc__)
        assert_true(Login().login())
    
    def test_SNMPv3ApplyChanges(self):
        self.snmp = snmp = AdminSNMP()
        self.els = els = snmp.be.el["vxoa_admin_snmp"]
        snmp.be.checkbox(ui_name=els["checkbox enable_snmp"], ignore_hidden=True).set(True)
        self.v3_tb = v3_tb = snmp.tb(table=snmp.be.icon(attr=els['icon v3_table_icon'],ignore_hidden=True).xpath)
        v3_tb.delete()

        set_auth_type = els["text auth_type1"]
        set_pri_type = els["text pri_type1"]
        set_auth_psw = genRandomChar('alphabet',20)
        set_pri_psw = genRandomChar('alphabet',20)

        self.step.genStep("not write name into username and then Set both Password first,verify message displayed")
        snmp.be.button(ui_name=els["button add"],section=snmp.be.icon(attr=els['icon v3_add'],ignore_hidden=True).xpath).click()
        v3_tb.set(value={els['table v3_auth_password']:genRandomChar('alphabet',8)})
        assert_true(snmp.be.text(ui_name=els["text validation_password_len"]).is_displayed())
        
        self.step.genStep("verify password doc should have at least 8 character")
        v3_tb.set(value={els['table v3_username']:genRandomChar('alphabet',8)})
        v3_tb.set(row=1,value={els['table v3_auth_password']:genRandomChar('alphabet',4)})
        assert_true(snmp.be.text(ui_name=els["text validation_password_len"]).is_displayed())
        v3_tb.set(row=1,value={els['table v3_auth_password']:set_auth_psw})
        v3_tb.set(row=1,value={els['table v3_pri_password']:genRandomChar('alphabet',4)})
        assert_true(snmp.be.text(ui_name=els["text validation_password_len"]).is_displayed())
        v3_tb.set(row=1,value={els['table v3_pri_password']:set_pri_psw})
        snmp.be.button(ui_name=els["button apply"]).click(1)
        snmp.waitWaitingDialogInvisiable()
        
        self.step.genStep("Verify Authentication and Privacy passwords are saved.")
        sp = ApMgmGlobals.getAppliance()
        spsession = session.Appliance_Shell(sp)
        rest_data = snmp.parseSNMPRest(applianceGet(RestURL.SNMP))["SNMP V3"]
        assert_equal(set_auth_type, rest_data[0][2], "Authentication Type not equal")
        assert_equal(set_pri_type, rest_data[0][4], "Private Type not equal")
        assert_equal(parseSNMPKey(spsession, set_auth_type, set_auth_psw), rest_data[0][3])
        assert_equal(parseSNMPKey(spsession, set_auth_type, set_pri_psw), rest_data[0][5])
        spsession.close()
        
        self.step.genInfo("Authentication password: %s" % rest_data[0][3])
        orig_priv_pw = rest_data[0][5]
        self.step.genInfo("Privacy password: %s" % orig_priv_pw)

        self.step.genStep("Change the Authentication password.")
        v3_tb.set(row=1,value={els['table v3_auth_password']:genRandomChar('alphabet',20)})
        snmp.be.button(ui_name=els["button apply"]).click(1)
        snmp.waitWaitingDialogInvisiable()
        self.step.genStep("Verify apply message '%s' is displayed" % els["text apply_msg"])
        assert_true(snmp.be.text(ui_name=els["text apply_msg"]).is_displayed())
        rest_data = snmp.parseSNMPRest(applianceGet(RestURL.SNMP))["SNMP V3"]
        self.step.genInfo("SNMP data: %s" % rest_data)
        orig_auth_pw = rest_data[0][3]
        self.step.genInfo("Authentication Password: %s" % orig_auth_pw)

        self.step.genStep("Verify changing Authentication password will not touch Privacy password")
        assert_equal(orig_priv_pw, rest_data[0][5])

        self.step.genStep("Change the Privacy password.")
        v3_tb.set(row=1,value={els['table v3_pri_password']:genRandomChar('alphabet',20)})
        snmp.be.button(ui_name=els["button apply"]).click(1)
        snmp.waitWaitingDialogInvisiable()
        self.step.genStep("Verify apply message '%s' is displayed" % els["text apply_msg"])
        assert_true(snmp.be.text(ui_name=els["text apply_msg"]).is_displayed())
        rest_data = snmp.parseSNMPRest(applianceGet(RestURL.SNMP))["SNMP V3"]
        self.step.genInfo("SNMP data: %s" % rest_data)

        self.step.genStep("Verify changing Privacy password will not touch Authentication password")
        assert_equal(orig_auth_pw, rest_data[0][3])

        self.step.genStep("Clear Authentication password and verify '%s' is displayed" % els["text alert_auth_before_priv"]) 
        v3_tb.set(row=1,value={els['table v3_auth_password']: '\ue017'})
        assert_true(snmp.be.text(ui_name=els["text validation_password_len"]).is_displayed())
        '''
        self.step.genStep("Only set Authentication password")
        v3_tb.set(row=1,value={els['table v3_auth_password']:genRandomChar('alphabet',20)})
        v3_tb.set(row=1,value={els['table v3_pri_password']:u'\\ue017'})
        self.step.genStep("Apply and verify Authentication password was copied to Privacy password")
        snmp.be.button(ui_name=els["button apply"]).click(1)                                                                                        
        snmp.waitWaitingDialogInvisiable()
        rest_data = snmp.parseSNMPRest(applianceGet(RestURL.SNMP))["SNMP V3"]
        assert_equal(rest_data[0][3], rest_data[0][5])
        '''

    def tearDown(self):
        try:
            self.step.genStep("Clear all entries")
            self.v3_tb.delete()
            self.snmp.be.button(ui_name=self.els["button apply"]).click(1)
            self.snmp.waitWaitingDialogInvisiable()
            Logout().logout()
        except Exception as e:
            self.step.genWarning("Exception: %s" % e)
        finally:
            Sel().quit()
