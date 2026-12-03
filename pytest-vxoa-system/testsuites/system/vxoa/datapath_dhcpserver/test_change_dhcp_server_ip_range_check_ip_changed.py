import pytest
from api.common.apmgm_dependency import *
from api.common.temp_dependency import *

pytestmark = [
    pytest.mark.systemtest_vxoa_inline_router,
    pytest.mark.datapath_dhcpserver,
    pytest.mark.TestChangeDhcpServerIpRangeCheckIpChanged
]
class TestChangeDhcpServerIpRangeCheckIpChanged(SystemVxoaDhcpServerTemp, TestCase):
    """
    vxoa-3400:Change DHCP server assign ip range and check new ip address generated in new range
    author: ytan
    """
    def init(self):
        self.interfaceNO = 1
        self.interfaceName = "eth1"
        self.lanInterfaceNO = 0
        self.lanInterfaceName = "lan0"
        self.gw = ""
        self.rangeStart = 120
        self.rangeEnd = 140
        self.lease = 100
        self.deploymentjson_init = None
        self.interfacecontent_init = None

    def test_ChangeDhcpServerIpRangeCheckIpChanged(self):
        #Store the data
        json_data =  applianceGet(RestURL.DEPLOYMENT)
        self.deploymentjson_init = json_data
        self.interfacecontent_init = self.tgs[0]['tgsess'].execute("cat /etc/sysconfig/network-scripts/ifcfg-%s"%self.interfaceName).splitlines()

        #Run first time
        self.systemVxoaDhcpServerTemp()
        ip1 = self.getInterfaceIP(tg=self.tgs[0], interfaceName=self.interfaceName)

        #Run second time
        self.rangeStart = 150
        self.rangeEnd = 170
        self.systemVxoaDhcpServerTemp()
        ip2 = self.getInterfaceIP(tg=self.tgs[0], interfaceName=self.interfaceName)

        #Check change
        assert_not_equal(ip1, ip2)

        self.orig_deploymentjson = self.deploymentjson_init
        self.orig_interfacecontent = self.interfacecontent_init

