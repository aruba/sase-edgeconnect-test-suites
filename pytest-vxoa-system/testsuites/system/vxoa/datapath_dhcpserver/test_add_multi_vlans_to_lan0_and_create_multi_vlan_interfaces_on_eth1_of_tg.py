import pytest
from api.common.apmgm_dependency import *
from api.common.temp_dependency import *
import copy

pytestmark = [
    pytest.mark.systemtest_vxoa_inline_router,
    pytest.mark.datapath_dhcpserver,
    pytest.mark.TestAddMultiVlansTagToLan0AndCreateMultiVlanInterfacesOnEth1OfTg,
    pytest.mark.skip()
]
class TestAddMultiVlansTagToLan0AndCreateMultiVlanInterfacesOnEth1OfTg(SystemVxoaDhcpServerTemp, TestCase):
    """
    vxoa-3404:Add multi vlans tag to lan0 and create multi vlan interfaces on eth1 of tg
    author: ytan
    Comment: This test case is covered by test_verify_dhcp_server_on_multiple_lan_sub_interfaces that creates vlan with ip link
    """
    def init(self):
        self.interfaceNO = 1
        self.interfaceName = "eth1"
        self.lanInterfaceNO = 0
        self.lanInterfaceName = "lan0"
        self.gw = ""
        self.rangeStart = 120
        self.rangeEnd = 140
        self.lease = 60
        self.reboot_required = True
        self.skip_errors = True
        self.lanVlanId1 = 98
        self.lanVlanId2 = 99
        self.deploymentjson_init = None
        self.interfacecontent_init = None

    def test_AddMultiVlansTagToLan0AndCreateMultiVlanInterfacesOnEth1OfTg(self):
        #save init configuration before every changes
        self.defaultRoute = self.getDefaultRoute()
        self.orig_interfacecontent = self.tgs[0]['tgsess'].execute("cat /etc/sysconfig/network-scripts/ifcfg-%s"%self.interfaceName).splitlines()
        json_data =  applianceGet(RestURL.DEPLOYMENT)
        self.orig_deploymentjson = copy.deepcopy(json_data)
        self.step.genInfo(str(json_data))

        sys_info = getSystemInfo(self.spsessions[0])
        self.step.genStep("Configure %s as DHCP server on web deployment page or with CLI commands:" % self.lanInterfaceName)
        self.__setupDHCPServer(json_data=json_data, interfaceNO=self.lanInterfaceNO, lanIp=sys_info["IP Address (%s)"%self.lanInterfaceName].split("/")[0])
        if self.reboot_required:
            self.step.genStep("Reboot appliance.")
            self.spsessions[0].execute("write memory")
            self.spsessions[0].execute("reboot")
            assert_true(session.waitForAppliancesToReboot([self.spsessions[0]]))
            self.spsessions[0].close()

            self.step.genInfo("Sleep 30 seconds.")
            time.sleep(30)
            self.spsessions[0] = ApplianceSession(self.sps[0])

        self.step.genStep("Modify configuration file of %s interface on tga which is connected to %s of appliance:"%(self.interfaceName,self.lanInterfaceName))
        self.step.genInfo(self.orig_interfacecontent)
        self.__enableDHCPInterface(tg=self.tgs[0], interfaceNO=self.interfaceNO, vlanId=self.lanVlanId1)
        self.__enableDHCPInterface(tg=self.tgs[0], interfaceNO=self.interfaceNO, vlanId=self.lanVlanId2)

        self.step.genStep("Restart interface on tga:")

        self.tgs[0]['tgsess'].execute_async("killall dhclient")

        self.__restartInterface(tg=self.tgs[0], interfaceName="%s.%d" % (self.interfaceName, self.lanVlanId1))
        self.step.genStep("Check if %s.%d got an ip address." % (self.interfaceName, self.lanVlanId1))
        assert_true(self.getInterfaceIP(tg=self.tgs[0], interfaceName="%s.%d" % (self.interfaceName, self.lanVlanId1)) != "")

        self.__restartInterface(tg=self.tgs[0], interfaceName="%s.%d" % (self.interfaceName, self.lanVlanId2))
        self.step.genStep("Check if %s.%d got an ip address." % (self.interfaceName, self.lanVlanId2))
        assert_true(self.getInterfaceIP(tg=self.tgs[0], interfaceName="%s.%d" % (self.interfaceName, self.lanVlanId2)) != "")


    def __enableDHCPInterface(self, tg=None, interfaceNO=1, vlanId=0):
        """
        Modify interface to enable dhcp client
        :param tg: tg connection
        :param interfaceNO: 1: eth1, 2: eth2
        :return:
        """
        ifcfg_eth_content = tg['tgsess'].execute("cat /etc/sysconfig/network-scripts/ifcfg-eth%d" % interfaceNO)
        self.step.genInfo("Enable dhcp on interface!")
        self.step.genInfo(ifcfg_eth_content)
        ifcfg_eth_content_new = []
        for line in ifcfg_eth_content.splitlines():
            if "TYPE=" in line.upper() or "DEVICE=" in line.upper() or "HWADDR=" in line.upper() or "ONBOOT" in line.upper():
                if vlanId != 0 and "DEVICE=" in line.upper():
                    ifcfg_eth_content_new.append("%s.%d"%(line.strip(),vlanId))
                else:
                    ifcfg_eth_content_new.append(line)
        ifcfg_eth_content_new.append("BOOTPROTO=dhcp")
        if vlanId != 0:
            ifcfg_eth_content_new.append("VLAN=yes")
            tg['tgsess'].execute("echo '%s' > /etc/sysconfig/network-scripts/ifcfg-eth%d.%d" % ("\r".join(ifcfg_eth_content_new), interfaceNO, vlanId))
        else:
            tg['tgsess'].execute("echo '%s' > /etc/sysconfig/network-scripts/ifcfg-eth%d" % ("\r".join(ifcfg_eth_content_new), interfaceNO))

    def __setupDHCPServer(self, json_data = None, interfaceNO=0, lanIp = ""):
        """
        Configure dhcp server on lan interface
        :param json_data: Json data of deployment
        :param interfaceNO: 0: lan0, 1:lan1
        :param lanIp: lan ip address
        :return:
        """
        rangeStart = [150,180]
        rangeEnd = [160,190]
        gw = [lanIp, '.'.join(re.split(r'\.',lanIp)[0:2]) + ".1.10"]
        lease=[10,10]

        if len(json_data["modeIfs"][interfaceNO]["applianceIPs"]) == 1:
            copy_data = copy.deepcopy(json_data["modeIfs"][0]["applianceIPs"][0])
            json_data["modeIfs"][interfaceNO]["applianceIPs"].append(copy_data)

        for i,vlanId in enumerate([self.lanVlanId1, self.lanVlanId2]):
            json_data["modeIfs"][interfaceNO]["applianceIPs"][i]["vlan"] = str(vlanId)

            if "dhcpd" in list(json_data["modeIfs"][interfaceNO]["applianceIPs"][i].keys()):
                json_data["modeIfs"][interfaceNO]["applianceIPs"][i]["dhcpd"]["type"] = "server"
            else:
                json_data["modeIfs"][interfaceNO]["applianceIPs"][i]["dhcpd"] = {}
                json_data["modeIfs"][interfaceNO]["applianceIPs"][i]["dhcpd"]["type"] = "server"
                json_data["modeIfs"][interfaceNO]["applianceIPs"][i]["dhcpd"]["server"] = {}
                json_data["modeIfs"][interfaceNO]["applianceIPs"][i]["dhcpd"]["server"]["gw"] = []

                json_data["modeIfs"][interfaceNO]["applianceIPs"][i]["dhcpd"]["server"]["dns"] = []
                json_data["modeIfs"][interfaceNO]["applianceIPs"][i]["dhcpd"]["server"]["ntpd"] = []
                json_data["modeIfs"][interfaceNO]["applianceIPs"][i]["dhcpd"]["server"]["netbios"] = []
                json_data["modeIfs"][interfaceNO]["applianceIPs"][i]["dhcpd"]["server"]["netbiosNodeType"] = "B"
                json_data["modeIfs"][interfaceNO]["applianceIPs"][i]["dhcpd"]["server"]["host"] = {}

                json_data["modeIfs"][interfaceNO]["applianceIPs"][i]["dhcpd"]["relay"] = {}
                json_data["modeIfs"][interfaceNO]["applianceIPs"][i]["dhcpd"]["relay"]["dhcpserver"] = []
                json_data["modeIfs"][interfaceNO]["applianceIPs"][i]["dhcpd"]["relay"]["option82"] = False
                json_data["modeIfs"][interfaceNO]["applianceIPs"][i]["dhcpd"]["relay"]["option82_policy"] = "append"

            json_data["modeIfs"][interfaceNO]["applianceIPs"][i]["dhcpd"]["server"]["prefix"] = '.'.join(re.split(r'\.',gw[i])[0:3]) + ".0/24"
            json_data["modeIfs"][interfaceNO]["applianceIPs"][i]["dhcpd"]["server"]["ipStart"] = '.'.join(re.split(r'\.',gw[i])[0:3]) + "." + str(rangeStart[i])
            json_data["modeIfs"][interfaceNO]["applianceIPs"][i]["dhcpd"]["server"]["ipEnd"] = '.'.join(re.split(r'\.',gw[i])[0:3]) + "." + str(rangeEnd[i])

            if len(json_data["modeIfs"][interfaceNO]["applianceIPs"][i]["dhcpd"]["server"]["gw"]) == 0:
                json_data["modeIfs"][interfaceNO]["applianceIPs"][i]["dhcpd"]["server"]["gw"].append("")

            json_data["modeIfs"][interfaceNO]["applianceIPs"][i]["dhcpd"]["server"]["gw"][0] = gw[i]

            json_data["modeIfs"][interfaceNO]["applianceIPs"][i]["dhcpd"]["server"]["maxLease"] = lease[i]
            json_data["modeIfs"][interfaceNO]["applianceIPs"][i]["dhcpd"]["server"]["defaultLease"] = lease[i]

        #Config second ip address
        json_data["modeIfs"][interfaceNO]["applianceIPs"][1]["ip"] = gw[1]

        self.step.genInfo(json_data)
        ret = appliancePost(RestURL.DEPLOYMENT, json_data)
        self.step.genInfo(ret)

    def __restartInterface(self, tg=None, interfaceName="eth1"):
        """
        Restart interface
        :param tg: tg connection
        :param interfaceName: eg. eth1/eth2
        :return:
        """
        res = self.tgs[0]['tgsess'].execute_async("ifup %s"%interfaceName)
        while True:
            res = self.tgs[0]['tgsess'].execute_completed()
            if res: break;
            time.sleep(1)
        self.step.genInfo(res)

    def tearDown(self):
        try:
            self.step.genStep('Restore settings.')
            self.step.genInfo("Restore deployment for appliance.")
            self.step.genInfo(self.orig_deploymentjson)
            ret = appliancePost(RestURL.DEPLOYMENT, self.orig_deploymentjson)
            self.step.genInfo("Restore configuration for tg.")
            response = self.tgs[0]['tgsess'].execute("ip route")
            list(map(lambda x: self.tgs[0]['tgsess'].execute("ip route del %s" % x), [y for y in response.splitlines() if 'default via' in y]))
            time.sleep(5)
            list(map(lambda x: self.tgs[0]['tgsess'].execute("ip route add %s" % x), self.defaultRoute))
            #Remove vlan configuration file maybe cause server to reboot, so let it be now.
            #self.tgs[0]['tgsess'].execute("rm -f /etc/sysconfig/network-scripts/ifcfg-%s.%d" %(self.interfaceName, self.lanVlanId1))
            #self.tgs[0]['tgsess'].execute("rm -f /etc/sysconfig/network-scripts/ifcfg-%s.%d" %(self.interfaceName, self.lanVlanId2))
            list(map(lambda x: x.close(), self.spsessions))
            clearAllTgInfos(self.tgs)
        except Exception as e:
            self.step.genWarning("Exception: %s" % e)