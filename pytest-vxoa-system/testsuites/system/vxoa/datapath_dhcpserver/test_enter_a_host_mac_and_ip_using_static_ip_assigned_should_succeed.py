import pytest
from api.common.apmgm_dependency import *
from api.common.temp_dependency import *
from testsuites.system.common.system_helpers import DhcpHelpers

pytestmark = [
    pytest.mark.systemtest_vxoa_inline_router_sanity,
    pytest.mark.datapath_sanity_dhcp,
    pytest.mark.datapath_dhcpserver,
    pytest.mark.TestEnterAHostMacAndIpUsingStaticIpAssignedShouldSucceed
]
class TestEnterAHostMacAndIpUsingStaticIpAssignedShouldSucceed(SystemVxoaDhcpServerTemp, DhcpHelpers, TestCase):
    """
    vxoa-3405:Enter a host mac and ip using static IP assigned should succeed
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

    def test_EnterAHostMacAndIpUsingStaticIpAssignedShouldSucceed(self):
        #Store the data
        json_data =  applianceGet(RestURL.DEPLOYMENT)
        self.deploymentjson_init = json_data
        self.interfacecontent_init = self.tgs[0]['tgsess'].execute("cat /etc/sysconfig/network-scripts/ifcfg-%s"%self.interfaceName).splitlines()

        self.step.genInfo("Add route on tgb for keep connection to your computer. ")
        gateway = self.getGateway(tgsession=self.tgs[0]["tgsess"])
        self.step.genInfo("Get gateway ip address:%s" % gateway)
        self.addRouteForTg(tgsession=self.tgs[0]["tgsess"], gateway=gateway)

        #Run first time to get ip
        self.systemVxoaDhcpServerTemp()
        ip1 = self.getInterfaceIP(tg=self.tgs[0], interfaceName=self.interfaceName)

        #Assign the ip address to eth1.
        self.step.genStep('Assign the ip address to eth1.')
        ifcfg_eth_content_new = []
        for line in self.interfacecontent_init:
            if "TYPE=" in line.upper() or "DEVICE=" in line.upper() or "HWADDR=" in line.upper() or "ONBOOT" in line.upper():
                ifcfg_eth_content_new.append(line)
        ifcfg_eth_content_new.append("BOOTPROTO=none")
        ifcfg_eth_content_new.append("NETMASK=255.255.255.0")
        ifcfg_eth_content_new.append("IPADDR=%s" % ip1)
        ifcfg_eth_content_new.append("USERCTL=no")
        ifcfg_eth_content_new.append("PEERDNS=yes")
        ifcfg_eth_content_new.append("IPV6INIT=no")
        self.tgs[0]['tgsess'].execute("echo '%s' > /etc/sysconfig/network-scripts/ifcfg-eth%d" % ("\r".join(ifcfg_eth_content_new), self.interfaceNO))

        self.step.genStep('Restart network with static ip.')
        self.tgs[0]['tgsess'].execute("ifdown %s" % self.interfaceName)
        res = self.tgs[0]["tgsess"].execute_async("ifup %s" % self.interfaceName)
        while True:
            res = self.tgs[0]["tgsess"].execute_completed()
            if res: break;
            time.sleep(1)
        self.step.genInfo(res)

        ip2 = self.getInterfaceIP(tg=self.tgs[0], interfaceName=self.interfaceName)

        #Check change
        assert_equal(ip1, ip2)

        self.orig_deploymentjson = self.deploymentjson_init
        self.orig_interfacecontent = self.interfacecontent_init

