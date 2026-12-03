import pytest
from api.common.apmgm_dependency import *
from api.common.temp_dependency import *

pytestmark = [
    pytest.mark.systemtest_vxoa_inline_router,
    pytest.mark.datapath_dhcpserver,
    pytest.mark.TestVerifyStaticIpAssignmentsWorks,
    pytest.mark.skip()
]
class TestVerifyStaticIpAssignmentsWorks(SystemVxoaDhcpServerTemp, TestCase):
    """
    vxoa-3431:Verify Static IP assignments works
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
        self.host = ["tga-eth1"]
        self.staticIp = ['.'.join(re.split(r'\.',self.tb_para["TG1_DPIP"])[0:3]) + ".150"]
        self.staticMac = [self.__getMacAddress(self.interfaceName)]
        self.deploymentjson_init = None
        self.interfacecontent_init = None

    def test_VerifyStaticIpAssignmentsWorks(self):
        #Store the data
        json_data =  applianceGet(RestURL.DEPLOYMENT)
        self.deploymentjson_init = json_data
        self.interfacecontent_init = self.tgs[0]['tgsess'].execute("cat /etc/sysconfig/network-scripts/ifcfg-%s"%self.interfaceName).splitlines()

        #Run first time
        self.systemVxoaDhcpServerTemp()
        ip1 = self.getInterfaceIP(tg=self.tgs[0], interfaceName=self.interfaceName)
        assert_equal(ip1, self.staticIp[0])

        #Run second time
        self.staticIp = ['.'.join(re.split(r'\.',self.tb_para["TG1_DPIP"])[0:3]) + ".160"]
        self.systemVxoaDhcpServerTemp()
        ip2 = self.getInterfaceIP(tg=self.tgs[0], interfaceName=self.interfaceName)
        assert_equal(ip2, self.staticIp[0])

        self.orig_deploymentjson = self.deploymentjson_init
        self.orig_interfacecontent = self.interfacecontent_init

    def __getMacAddress(self, InterfaceName="eth1"):
        response = self.tgs[0]['tgsess'].execute("ifconfig %s" % InterfaceName)
        mac = re.findall(r'HWaddr (.*)', response)[0]
        return mac.strip()
