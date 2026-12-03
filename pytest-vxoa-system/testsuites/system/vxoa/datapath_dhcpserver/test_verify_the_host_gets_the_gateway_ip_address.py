import pytest
from api.common.apmgm_dependency import *
from api.common.temp_dependency import *

pytestmark = [
    pytest.mark.systemtest_vxoa_inline_router,
    pytest.mark.datapath_dhcpserver,
    pytest.mark.TestVerifTheHostGetsTheGatewayIpAddress
]
class TestVerifTheHostGetsTheGatewayIpAddress(SystemVxoaDhcpServerTemp, TestCase):
    """
    vxoa-3407:Verify the host gets the gateway ip address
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
        self.tb_para = ApMgmGlobals.getTestbed().testbed['parameters']

    def test_VerifTheHostGetsTheGatewayIpAddress(self):
        #Store the data
        json_data =  applianceGet(RestURL.DEPLOYMENT)
        self.deploymentjson_init = json_data
        self.interfacecontent_init = self.tgs[0]['tgsess'].execute("cat /etc/sysconfig/network-scripts/ifcfg-%s"%self.interfaceName).splitlines()

        #Check route to get gateway ip address
        self.systemVxoaDhcpServerTemp()

        ip1 = self.getInterfaceIP(tg=self.tgs[0], interfaceName=self.interfaceName)
        gateway1 = self.getGatewayAddress(ip1)
        self.step.genStep("First time the gateway address is: %s" % gateway1)

        #Run second time
        self.gw = '.'.join(re.split(r'\.',ip1)[0:3]) + ".100"
        self.systemVxoaDhcpServerTemp()
        gateway2 = self.getGatewayAddress(ip1)
        self.step.genStep("Second time the gateway address is: %s" % gateway2)

        #Check as expected and changed
        assert_equal(gateway1, json_data["modeIfs"][0]["applianceIPs"][0]['ip'])
        assert_equal(gateway2, self.gw)

        assert_not_equal(gateway1, gateway2)

        self.orig_deploymentjson = self.deploymentjson_init
        self.orig_interfacecontent = self.interfacecontent_init

    def getGatewayAddress(self, ip):
        gw = self.tgs[0]['tgsess'].execute("ip route | grep 'default via %s'" % '.'.join(re.split(r'\.',ip)[0:3])).split()[2]
        return gw
