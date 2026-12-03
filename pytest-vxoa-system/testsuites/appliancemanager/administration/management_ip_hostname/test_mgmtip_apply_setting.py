import pytest
from api.common.apmgm_dependency import *

pytestmark = [
    pytest.mark.appliancemanager,
    pytest.mark.administration,
    pytest.mark.management_ip_hostname,
    pytest.mark.test_mgmtip_apply_setting
]
class TestMgmtipApplySetting(unittest.TestCase):
    """
    Save a new setting and use the REST API to verify setting is effective
    author: zzhou
    """    
    def setUp(self):
        self.step = StepGenerator(self.__class__.__doc__)
        assert_true(Login().login())
        self.mgmtip = AdminMgmtip()
        self.rest_data = []
        self.spsession = ApplianceSession(ApMgmGlobals.getAppliance())
    
    def test_mgmtipApplySetting(self):
        self.step.genStep("Check settings with REST API")
        self.rest_data = self.mgmtip.parseMgmtipRest()
        self.step.genStep("show the results: %s" % self.rest_data)

        assert_equal(self.mgmtip.be.inputbox(ui_name=self.mgmtip.el['inputbox appliance_hostname']).value, self.rest_data[0], "Hostname is not equal")
        assert_equal(self.mgmtip.tb.data(),self.rest_data[1:])
        
        self.step.genStep("Config a new setting and save it")
        self.step.genInfo("Set a new hostname")
        new_hostname = genRandomChar('alphabet', 10)
        self.mgmtip.be.inputbox(ui_name=self.mgmtip.el['inputbox appliance_hostname']).set(new_hostname)
        self.step.genInfo("Set a new static IP")
        self.mgmtip.tb.set(row=1,value={self.mgmtip.el['table dhcp']:False})
        self.mgmtip.tb.set(row=1,value={self.mgmtip.el['table hdr_ipaddr']: self.rest_data[1][2]})
        self.mgmtip.tb.set(row=1,value={self.mgmtip.el['table hdr_nextip']: self.rest_data[1][3]})
        time.sleep(1)
        self.mgmtip.be.button(ui_name=self.mgmtip.el['button def_apply']).click(1)
        self.mgmtip.be.button(ui_name=self.mgmtip.el['button change_addr'],section=self.mgmtip.el['section ch_manage']).click(1)
        self.mgmtip.waitWaitingDialogInvisiable()
        time.sleep(50)
        Sel().refresh()
        assert_false(self.mgmtip.be.button(ui_name=self.mgmtip.el['button def_apply']).is_enabled())
        
        self.step.genStep("Restore the orginal hostname and set ip to DHCP")
        self.mgmtip.be.inputbox(ui_name=self.mgmtip.el['inputbox appliance_hostname']).set(self.rest_data[0])
        self.mgmtip.tb.set(row=1,value={self.mgmtip.el['table dhcp']:True})
        self.mgmtip.be.button(ui_name=self.mgmtip.el['button def_apply']).click(1)
        self.mgmtip.be.button(ui_name=self.mgmtip.el['button change_addr']).click()
        self.mgmtip.waitWaitingDialogInvisiable()
        time.sleep(10)
        
    def tearDown(self):
        try:
            Logout().logout()
        except Exception as e:
            self.step.genWarning("Exception: %s" % e)
        finally:
            self.step.genStep("Restore the default setting")
            self.spsession.execute("interface mgmt0 dhcp")
            self.spsession.execute("hostname %s" % ApMgmGlobals.getAppliance()['name'].upper())
            self.spsession.execute("write memory")
            self.spsession.close()
            Sel().quit()
