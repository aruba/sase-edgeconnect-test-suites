import pytest
from api.common.apmgm_dependency import *
from api.common.temp_dependency import *

pytestmark = [
    pytest.mark.vxoa_networking2,
    pytest.mark.pppoe,
    pytest.mark.test_pppoe_refresh
]
class TestPppoeRefresh(VxoaTableRefreshTemp, unittest.TestCase):
    """
    VXOA-28195 [VXOA-Configuration-PPPoE]Verify the Refresh button work well
    author: llei
    """
    def init(self):
        self.page = ConfPppoe()

    def test_PppoeRefresh(self):
        self.vxoaTableRefreshTemp()

    def postData(self):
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
        appliancePost(RestURL.PPPOE_CONFIG,postdata)

    def getRest(self):
        self.tb_rst = self.page.parseRest(applianceGet(RestURL.PPPOE_CONFIG),self.self_ppp)

    def getUIData(self):
        self.step.genStep('Get UI data.')
        self.ui_rep = self.table.data(columns = [self.page.el['table def_pppoe'],self.page.el['table def_ethernet_device']])
