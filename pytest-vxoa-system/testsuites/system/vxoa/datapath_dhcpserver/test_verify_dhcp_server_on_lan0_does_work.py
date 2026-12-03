import pytest
from api.common.apmgm_dependency import *
from api.common.temp_dependency import *
import copy

pytestmark = [
    pytest.mark.systemtest_vxoa_inline_router,
    pytest.mark.datapath_dhcpserver,
    pytest.mark.TestVerifyDhcpServerOnLan0DoesWork
]
class TestVerifyDhcpServerOnLan0DoesWork(SystemVxoaDhcpServerTemp, TestCase):
    """
     vxoa-3430:Verify dhcp server on lan0 does work
    author: ytan
    """
    def init(self):
        self.interfaceNO = 1
        self.interfaceName = "eth1"
        self.lanInterfaceNO = 0
        self.lanInterfaceName = "lan0"
        self.gw = ""
        self.rangeStart = 120
        self.rangeEnd = 130
        self.lease = 300
        self.deploymentjson_init = None
        self.interfacecontent_init = None

    def test_VerifyDhcpServerOnLan0DoesWork(self):
        #Store the data
        json_data =  applianceGet(RestURL.DEPLOYMENT)
        self.deploymentjson_init = copy.deepcopy(json_data)
        self.interfacecontent_init = self.tgs[0]['tgsess'].execute("cat /etc/sysconfig/network-scripts/ifcfg-%s"%self.interfaceName).splitlines()
        self.defaultRoute = self.getDefaultRoute()

        self.step.genStep('Check no dhcp server on lan0 that eth1 on tga failed to get ip address.')
        if "dhcpd" in list(json_data["modeIfs"][self.lanInterfaceNO]["applianceIPs"][0].keys()):
            del json_data["modeIfs"][self.lanInterfaceNO]["applianceIPs"][0]["dhcpd"]
        ret = appliancePost(RestURL.DEPLOYMENT, json_data)
        self.step.genInfo(ret)
        self.__enableDHCPInterface()
        list(map(lambda x: self.tgs[0]['tgsess'].execute("ip route add %s" % x), self.defaultRoute))
        self.tgs[0]['tgsess'].execute("ifdown %s" % self.interfaceName)
        self.tgs[0]["tgsess"].execute_async("ifup %s" % self.interfaceName)
        while True:
            res = self.tgs[0]["tgsess"].execute_completed()
            if res:
                break
            time.sleep(1)
        self.step.genInfo(res)

        ip_content = self.tgs[0]['tgsess'].execute("ifconfig %s" % self.interfaceName)
        self.step.genInfo(ip_content)
        ip = re.findall(r'inet addr:([.0-9]+).*', ip_content)
        assert_equal(ip, [])

        self.step.genStep('Check after set dhcp server on lan0 that eth1 on tga get ip address.')
        sys_info = getSystemInfo(self.spsessions[0])
        self.step.genStep("Configure %s as DHCP server on web deployment page or with CLI commands:" % self.lanInterfaceName)
        self.setupDHCPServer(json_data=json_data, interfaceNO=self.lanInterfaceNO, gw=self.gw,
                             lanIp=sys_info["IP Address (%s)"%self.lanInterfaceName].split("/")[0],
                             rangeStart=self.rangeStart, rangeEnd=self.rangeEnd, lease=self.lease)
        self.tgs[0]['tgsess'].execute("ifdown %s" % self.interfaceName)
        self.tgs[0]["tgsess"].execute_async("ifup %s" % self.interfaceName)
        while True:
            res = self.tgs[0]["tgsess"].execute_completed()
            if res:
                break
            time.sleep(1)
        self.step.genInfo(res)

        ip = self.getInterfaceIP(tg=self.tgs[0], interfaceName=self.interfaceName)
        self.step.genInfo("Get ip address: %s" % ip)

        self.step.genStep('Check disable dhcp server on lan0 that eth1 on tga failed to get ip address.')
        json_data =  applianceGet(RestURL.DEPLOYMENT)
        json_data["modeIfs"][self.lanInterfaceNO]["applianceIPs"][0]["dhcpd"]["type"] = "none"
        ret = appliancePost(RestURL.DEPLOYMENT, json_data)
        self.step.genInfo("%s" % ret)
        list(map(lambda x: self.tgs[0]['tgsess'].execute("ip route add %s" % x), self.defaultRoute))
        self.step.genStep("Verify that DHCP Server process is not started")
        flag = False
        for i in range(30):
            applianceCliToShell(self.spsessions[0])
            ret = self.spsessions[0].execute(" ps -ef | grep dhcpd")
            applianceShellToCli(self.spsessions[0])
            if "/usr/sbin/dhcpd -d -lf /var/opt/tms/dhcpd/dhcpd.leases lan0" in ret:
                time.sleep(1)
            else:
                flag = True
                self.step.genInfo("DHCP Server process is stopped")
                break
        assert_true(flag)
        self.orig_deploymentjson = self.deploymentjson_init
        self.orig_interfacecontent = self.interfacecontent_init

    def __enableDHCPInterface(self):
        """
        Modify interface to enable dhcp client
        """
        ifcfg_eth_content = self.tgs[0]['tgsess'].execute("cat /etc/sysconfig/network-scripts/ifcfg-eth%d" % self.interfaceNO)
        self.step.genInfo("Enable dhcp on interface!")
        self.step.genInfo(ifcfg_eth_content)
        ifcfg_eth_content_new = []
        for line in ifcfg_eth_content.splitlines():
            if "TYPE=" in line.upper() or "DEVICE=" in line.upper() or "HWADDR=" in line.upper() or "ONBOOT" in line.upper():
                ifcfg_eth_content_new.append(line)
        ifcfg_eth_content_new.append("BOOTPROTO=dhcp")
        self.tgs[0]['tgsess'].execute("echo '%s' > /etc/sysconfig/network-scripts/ifcfg-eth%d" % ("\r".join(ifcfg_eth_content_new), self.interfaceNO))

    def __getDefaultRoute(self, session):
        session.execute_async("ip route")
        while True:
            res = session.execute_completed()
            if res: break;
            time.sleep(1)
        self.step.genInfo(res)
        routelist = res.splitlines()
        default_routelist = [x for x in routelist if 'default via' in x]
        return default_routelist

    def __setDefaultRoute(self, session, defaultRoute=[]):
        list(map(lambda x: session.execute("ip route del %s" % x), self.__getDefaultRoute(session)))
        list(map(lambda x: session.execute("ip route add %s" % x), defaultRoute))

    def tearDown(self):
        try:
            self.step.genStep('Restore settings.')
            self.restoreTgNetwork()
            self.step.genInfo("Restore deployment for appliance.")
            self.step.genInfo(self.orig_deploymentjson)
            ret = appliancePost(RestURL.DEPLOYMENT, self.orig_deploymentjson)
            self.step.genInfo("Restore configuration for tg.")
            list(map(lambda x: self.tgs[0]['tgsess'].execute("ip route add %s" % x), self.defaultRoute))
            self.tgs[0]['tgsess'].execute("echo '%s' > /etc/sysconfig/network-scripts/ifcfg-eth%d" % ("\r".join(self.orig_interfacecontent), self.interfaceNO))
            self.tgs[0]['tgsess'].execute("ifdown %s" % self.interfaceName)
            res = self.tgs[0]["tgsess"].execute_async("ifup %s" % self.interfaceName)
            while True:
                res = self.tgs[0]["tgsess"].execute_completed()
                if res:
                    break
                time.sleep(1)
            self.step.genInfo(res)
            time.sleep(5)
            self.step.genInfo("Restore default route on tgb.")
            self.__setDefaultRoute(session=self.tgs[0]["tgsess"], defaultRoute=self.defaultRoute)
            list(map(lambda x: x.close(), self.spsessions))
            clearAllTgInfos(self.tgs)
        except Exception as e:
            self.step.genWarning("Exception: %s" % e)