import lab_credentials
import pytest
from api.common.apmgm_dependency import *
from testsuites.system.common.system_helpers import DhcpHelpers
import copy

pytestmark = [
    pytest.mark.systemtest_vxoa_inline_router,
    pytest.mark.datapath_dhcprelay,
    pytest.mark.TestChangeBetweenLan0DhcpRelayAndLan0DhcpServerWorks,
    pytest.mark.skip()
]
class TestChangeBetweenLan0DhcpRelayAndLan0DhcpServerWorks(DhcpHelpers, TestCase):
    """
    vxoa-3556:Change between lan0 dhcp relay and lan0 dhcp server for connected host works
    author: ytan
    """
    def setUp(self):
        self.step = StepGenerator(self.__class__.__doc__)
        self.drive_data = LoadDriveData.getDriveData(os.path.dirname(__file__)+"/drivedata.csv")
        self.sps = [ApMgmGlobals.getAppliance(), ApMgmGlobals.getOtherAppliance()]
        self.spsessions = [ApplianceSession(x) for x in self.sps]
        self.tgs = createAllTgInfos()
        self.tb_para = ApMgmGlobals.getTestbed().testbed['parameters']
        self.defaultRoute = self.getDefaultRoute(self.tgs[1]["tgsess"])
        self.orig_json = None

    def test_ChangeBetweenLan0DhcpRelayAndLan0DhcpServerWorks(self):
        self.step.genStep("Verify dhcp relay works.")
        json_data = applianceGet(RestURL.DEPLOYMENT, other_app="yes")
        self.orig_json = copy.deepcopy(json_data)
        self.step.genInfo(json_data)
        self.__setupDHCPRelay(json_data=json_data, interfaceNO=0, dhcpServer=self.tb_para["TG1_DPIP"])
        ip1 = self.__restartInterfaceAndGetIPAddress(interfaceName="eth1")
        assert_true(ip1.strip() != "")
        self.step.genInfo("Get ip address for eth1 first time: %s" % ip1)

        self.step.genStep("Change lan0 to dhcp server with different ip range")
        self.__setupDHCPServer(json_data=json_data, interfaceNO=0, lanIp=self.tb_para["TG1_DPIP"])
        ret = appliancePost(RestURL.DEPLOYMENT, json_data, other_app="yes")
        self.step.genInfo(ret)
        self.step.genStep("Verify dhcp server works.")
        ip2 = self.__restartInterfaceAndGetIPAddress(interfaceName="eth1")
        assert_true(ip2.strip() != "")
        self.step.genInfo("Get ip address for eth1 second time: %s" % ip2)

        self.step.genStep("Change lan0 back to dhcp relay.")
        self.__setupDHCPRelay(json_data=json_data, interfaceNO=0, dhcpServer=self.tb_para["TG1_DPIP"])

        self.step.genStep("Verify dhcp relay works.")
        ip3 = self.__restartInterfaceAndGetIPAddress(interfaceName="eth1")
        assert_true(ip3.strip() != "")
        self.step.genInfo("Get ip address for eth1 third time: %s" % ip3)

        assert_true(ip1 != ip2)

    def __restartInterfaceAndGetIPAddress(self, interfaceName="eth1"):
        self.tgs[1]["tgsess"].execute_async("ifdown %s; ifup %s" %(interfaceName, interfaceName))
        res = None
        while True:
            res = self.tgs[1]["tgsess"].execute_completed()
            if res: break;
            time.sleep(1)
        self.step.genInfo(res)

        self.step.genStep("In tgb Check %s has ip address."% interfaceName)
        ip = self.getInterfaceIp(interfaceName=interfaceName, session=self.tgs[1]["tgsess"])
        self.step.genInfo("Get ip address for %s: %s" % (interfaceName, ip))
        return ip

    def __enableDHCPInterface(self, tg=None, interfaceNO=1, vlanId=99):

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
                    ifcfg_eth_content_new.append("%s.%d" % (line.strip(), vlanId))
                else:
                    ifcfg_eth_content_new.append(line)
        ifcfg_eth_content_new.append("BOOTPROTO=dhcp")
        ifcfg_eth_content_new.append("VLAN=yes")
        tg['tgsess'].execute("echo '%s' > /etc/sysconfig/network-scripts/ifcfg-eth%d.%d" % (
        "\r".join(ifcfg_eth_content_new), interfaceNO, vlanId))

    def __setupDHCPServer(self, json_data=None, interfaceNO=0, lanIp=""):
        """
        Configure dhcp server on lan interface
        :param json_data: Json data of deployment
        :param interfaceNO: 0: lan0, 1:lan1
        :param lanIp: lan ip address
        :return:
        """
        rangeStart = 100
        rangeEnd = 120
        lease = 3600

        json_data["modeIfs"][interfaceNO]["applianceIPs"][0]["vlan"] = "0"

        json_data["modeIfs"][interfaceNO]["applianceIPs"][0]["dhcpd"] = {}
        json_data["modeIfs"][interfaceNO]["applianceIPs"][0]["dhcpd"]["type"] = "server"
        json_data["modeIfs"][interfaceNO]["applianceIPs"][0]["dhcpd"]["server"] = {}
        json_data["modeIfs"][interfaceNO]["applianceIPs"][0]["dhcpd"]["server"]["gw"] = []

        json_data["modeIfs"][interfaceNO]["applianceIPs"][0]["dhcpd"]["server"]["dns"] = []
        json_data["modeIfs"][interfaceNO]["applianceIPs"][0]["dhcpd"]["server"]["ntpd"] = []
        json_data["modeIfs"][interfaceNO]["applianceIPs"][0]["dhcpd"]["server"]["netbios"] = []
        json_data["modeIfs"][interfaceNO]["applianceIPs"][0]["dhcpd"]["server"]["netbiosNodeType"] = "B"
        json_data["modeIfs"][interfaceNO]["applianceIPs"][0]["dhcpd"]["server"]["host"] = {}

        json_data["modeIfs"][interfaceNO]["applianceIPs"][0]["dhcpd"]["relay"] = {}
        json_data["modeIfs"][interfaceNO]["applianceIPs"][0]["dhcpd"]["relay"]["dhcpserver"] = []
        json_data["modeIfs"][interfaceNO]["applianceIPs"][0]["dhcpd"]["relay"]["option82"] = False
        json_data["modeIfs"][interfaceNO]["applianceIPs"][0]["dhcpd"]["relay"]["option82_policy"] = "append"

        json_data["modeIfs"][interfaceNO]["applianceIPs"][0]["dhcpd"]["server"]["prefix"] = '.'.join(
            re.split(r'\.', lanIp)[0:3]) + ".0/24"
        json_data["modeIfs"][interfaceNO]["applianceIPs"][0]["dhcpd"]["server"]["ipStart"] = '.'.join(
            re.split(r'\.', lanIp)[0:3]) + "." + str(rangeStart)
        json_data["modeIfs"][interfaceNO]["applianceIPs"][0]["dhcpd"]["server"]["ipEnd"] = '.'.join(
            re.split(r'\.', lanIp)[0:3]) + "." + str(rangeEnd)

        if len(json_data["modeIfs"][interfaceNO]["applianceIPs"][0]["dhcpd"]["server"]["gw"]) == 0:
            json_data["modeIfs"][interfaceNO]["applianceIPs"][0]["dhcpd"]["server"]["gw"].append("")

        json_data["modeIfs"][interfaceNO]["applianceIPs"][0]["dhcpd"]["server"]["gw"][0] = lanIp

        json_data["modeIfs"][interfaceNO]["applianceIPs"][0]["dhcpd"]["server"]["maxLease"] = lease
        json_data["modeIfs"][interfaceNO]["applianceIPs"][0]["dhcpd"]["server"]["defaultLease"] = lease

    def __setupDHCPRelay(self, json_data=None, interfaceNO=0, dhcpServer=(lab_credentials.get('ip_0855'))):
        """
        :param json_data:
        :param interfaceNO:
        :param dhcpServer:
        :return:
        """
        #"relay":{"dhcpserver":["<redacted-ip>"],"option82":false,"option82_policy":"append"}
        json_data["modeIfs"][interfaceNO]["applianceIPs"][0]["dhcpd"] = {}
        json_data["modeIfs"][interfaceNO]["applianceIPs"][0]["dhcpd"]["type"] = "relay"
        #json_data["modeIfs"][interfaceNO]["applianceIPs"][0][u"dhcpd"][u"server"] = {"prefix":"0.0.0.0/24","ipStart":"0.0.0.0","ipEnd":"0.0.0.0","gw":["0.0.0.0"],"dns":[],"ntpd":[],"netbios":[],"netbiosNodeType":"B","maxLease":"0","defaultLease":"0","options":{
        #    },"host":{},"mask":"","startOffset":"","endOffset":"","defGwEnable":False}
        json_data["modeIfs"][interfaceNO]["applianceIPs"][0]["dhcpd"]["server"] = {}
        json_data["modeIfs"][interfaceNO]["applianceIPs"][0]["dhcpd"]["relay"] = {}

        json_data["modeIfs"][interfaceNO]["applianceIPs"][0]["dhcpd"]["relay"]["dhcpserver"] = [dhcpServer]
        json_data["modeIfs"][interfaceNO]["applianceIPs"][0]["dhcpd"]["relay"]["option82"] = False
        json_data["modeIfs"][interfaceNO]["applianceIPs"][0]["dhcpd"]["relay"]["option82_policy"] = "append"

    def tearDown(self):
        try:
            ret = appliancePost(RestURL.DEPLOYMENT, self.orig_json, other_app="yes")
            self.step.genInfo(ret)
            self.step.genInfo("Restore default route on tgb.")
            self.setDefaultRoute(session=self.tgs[1]["tgsess"], defaultRoute=self.defaultRoute)
            list(map(lambda x: x.close(), self.spsessions))
            clearAllTgInfos(self.tgs)
        except Exception as e:
            self.step.genWarning("Exception: %s" % e)
