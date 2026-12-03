import pytest
from api.common.gms_dependency import *
from api.common.temp_dependency import *

pytestmark = [
    pytest.mark.gms,
    pytest.mark.gms_configuration,
    pytest.mark.gms_configuration_networking,
    pytest.mark.pppoetab,
    pytest.mark.test_pppoe_tab_refresh
]
class TestpppoeTabRefresh(ReportRefreshTemp,unittest.TestCase):
    """
    GMS-10578 [GMS-Configuration-PPPoE]Verify the Refresh button work well
    author: llei
    """
    def init(self):
        self.report = Pppoetab()

    def before(self):
        self.app1 = ApMgmGlobals.getAppliance()
        self.app2 = ApMgmGlobals.getOtherAppliance()
        self.exp_msg = self.report.el['text failed_get_data_msg'] % self.app2['name'].upper()

        self.step.genStep("Configure the testing data")
        self.sps = [ApMgmGlobals.getAppliance(), ApMgmGlobals.getOtherAppliance()]
        self.spsessions = [ApplianceSession(x) for x in self.sps]
        list(map(lambda x: setSystemMode(x,'router'), self.spsessions))
        list(map(lambda x: x.close(), self.spsessions))
        time.sleep(60)

        username = genRandomChar(str_type = "alphabet",length=5)
        password = genRandomChar(str_type = "alphabet",length=5)
        self.self_ppp = 'ppp0'
        postdata = {
                      self.self_ppp: {
                        "LCP-INTERVAL": 0,
                        "LCP-FAILURE": 0,
                        "DNS1": "0.0.0.0",
                        "DNS2": "0.0.0.0",
                        "DEFAULTROUTE": False,
                        "PING": 0,
                        "CLAMPMSS": 0,
                        "DEMAND": False,
                        "CONNECT_POLL": 0,
                        "CONNECT_TIMEOUT": 0,
                        "LINUX_PLUGIN": "",
                        "self": self.self_ppp,
                        "ETH": "wan0",
                        "UNIT": 0,
                        "USERNAME": username,
                        "PASSWORD": password,
                        "DNSTYPE": "",
                        "RETRY_ON_FAILURE": False,
                        "FIREWALL": 0,
                        "PPPD_EXTRA": "",
                        "PEERDNS": False,
                        "PPPOE_EXTRA": "",
                        "SERVICENAME": "",
                        "SYNCHRONOUS": False,
                        "ACNAME": ""
                      }
                    }
        appliancePost(RestURL.PPPOE_CONFIG,postdata,'no')
        appliancePost(RestURL.PPPOE_CONFIG,postdata,'yes')

    def test_pppoeTabRefresh(self):
        self.reportRefreshTemp(config_req = False)

    def getUIReport(self):
        self.ui_rep = self.report.tb.data(columns=[self.report.el['table appliance_name'],self.report.el['table pppoe_name'],self.report.el['table ethernet_device']], included=True)

    def tearDown(self):
        try:
            self.step.genStep("Delete the testing data")
            applianceRestDelete(RestURL.PPPOE_DELETE %self.self_ppp,'no')
            applianceRestDelete(RestURL.PPPOE_DELETE %self.self_ppp,'yes')
            Logout().logout()
        except Exception as e:
            self.step.genWarning("Exception: %s" % e)
        finally:
            Sel().quit()
            self.spsessions = [ApplianceSession(x) for x in self.sps]
            list(map(lambda x: setSystemMode(x,'bridge'), self.spsessions))
            list(map(lambda x: x.close(), self.spsessions))
