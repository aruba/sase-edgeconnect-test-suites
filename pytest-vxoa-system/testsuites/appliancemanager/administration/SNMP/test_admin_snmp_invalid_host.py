import lab_credentials
import pytest
from api.common.apmgm_dependency import *
import random

pytestmark = [
    pytest.mark.appliancemanager,
    pytest.mark.administration,
    pytest.mark.SNMP,
    pytest.mark.TestSNMPInvalidHost
]
class TestSNMPInvalidHost(unittest.TestCase):
    """
    Verify invalid values can not be set and proper warning message should be shown
    author: yizhang
    """
    def setUp(self):
        self.step = StepGenerator(self.__class__.__doc__)
        assert_true(Login().login())
        self.snmp = AdminSNMP()
        self.els = self.snmp.be.el["vxoa_admin_snmp"]
        self.trap_tb = self.snmp.tb(table=self.snmp.be.icon(attr=self.els['icon trap_table'],ignore_hidden=True).xpath)
        self.trap_tb.delete()
        self.snmp.be.button(ui_name=self.els["button apply"]).click(1)
        self.snmp.waitWaitingDialogInvisiable()
            
    def __setAndVerify(self):
        self.snmp.be.button(ui_name=self.els["button add"],section=self.snmp.be.icon(attr=self.els['icon addcontain'],ignore_hidden=True).xpath).click()
        self.step.genStep("Input invalid host: %s" % self.invalid_host)
        self.trap_tb.set(value={self.els['table tr_host']:self.invalid_host})
        self.step.genStep("Buttons %s, %s should be diabled, button %s should be enabled" % (self.els["button add"], self.els["button apply"], self.els["button cancel"]))
        assert_false(self.snmp.be.button(ui_name=self.els["button add"]).is_enabled())
        assert_false(self.snmp.be.button(ui_name=self.els["button apply"]).is_enabled())
        assert_true(self.snmp.be.button(ui_name=self.els["button cancel"]).is_enabled())
        self.step.genStep("Verify alert '%s' is displayed" % self.alert)
        assert_true(self.snmp.be.text(ui_name=self.alert).is_displayed())
        self.snmp.be.button(ui_name=self.els["button cancel"]).click()
        
    def test_SNMPInvalidHost(self):
        self.alert = self.els["text alert_invalid_host"]
        self.invalid_host = "%s.%s.%s.%s" % (genRandomChar(None,2), genRandomChar(None,2), genRandomChar(None,2), genRandomChar(None,2))
        self.__setAndVerify()
        
        self.invalid_host = random.randint(0,256)
        self.__setAndVerify()
        
        self.invalid_host = "%s.%s" % (random.randint(0,256), random.randint(0,256))
        self.__setAndVerify()
        
        self.invalid_host = "%s.%s.%s" % (random.randint(1,256), random.randint(0,256), random.randint(0,256))
        self.__setAndVerify()
        
        self.invalid_host = "1.1.1.%s" % random.randint(256,300)
        self.__setAndVerify()
        
        self.invalid_host = "1.1.%s.1" % random.randint(256,300)
        self.__setAndVerify()
        
        self.invalid_host = "1.%s.1.1" % random.randint(256,300)
        self.__setAndVerify()
        
        self.invalid_host = "%s.1.1.1" % random.randint(256,300)
        self.__setAndVerify()
        
        self.invalid_host = (lab_credentials.get('ip_0013') + "/")
        self.__setAndVerify()
        
        self.invalid_host = "1.1/1.1"
        self.__setAndVerify()
        
        self.alert = self.els["text alert_loopback_addr"]
        self.invalid_host = "127.%s.%s.%s" % (random.randint(0,255), random.randint(0,255), random.randint(0,255))
        self.__setAndVerify()
        
    def tearDown(self):
        try:
            Logout().logout()
        except Exception as e:
            self.step.genWarning("Exception: %s" % e)
        finally:
            Sel().quit()
