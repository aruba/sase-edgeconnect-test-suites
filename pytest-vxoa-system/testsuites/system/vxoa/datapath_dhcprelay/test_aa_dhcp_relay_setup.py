import lab_credentials
import pytest
from api.common.apmgm_dependency import *
from testsuites.system.common.system_helpers import DhcpHelpers

pytestmark = [
    pytest.mark.systemtest_vxoa_inline_router,
    pytest.mark.datapath_dhcprelay,
    pytest.mark.datapath_dhcprelay_setup,
    pytest.mark.skip()
]
class TestDhcpRelaySetup(DhcpHelpers, TestCase):
    """
    vxoa-3561:Set up: dhcp relay on lan0, tga dhcp server, tgb dhcp client
    author: ytan
    """
    def setUp(self):
        self.step = StepGenerator(self.__class__.__doc__)
        self.drive_data = LoadDriveData.getDriveData(os.path.dirname(__file__)+"/drivedata.csv")
        self.sps = [ApMgmGlobals.getAppliance(), ApMgmGlobals.getOtherAppliance()]
        self.spsessions = [ApplianceSession(x) for x in self.sps]
        self.gmsrest = GmsRest()
        self.tgs = createAllTgInfos()
        self.tb_para = ApMgmGlobals.getTestbed().testbed['parameters']

    def test_DhcpRelaySetup(self):
        self.step.genStep("Configure lan0 of spb as dhcp relay, fill with tga eth1 ip address as dhcp server.")
        json_data = applianceGet(RestURL.DEPLOYMENT, other_app="yes")
        self.step.genInfo(json_data)
        self.__setupDHCPRelay(json_data=json_data, interfaceNO=0, dhcpServer=self.tb_para["TG1_DPIP"])

        self.step.genStep("Make sure there is one tunnel exists and up active.")
        if not self.__verifyTunnelsUpOverOne(self.spsessions):
            resetTunnel(self.spsessions, self.sps)

        self.step.genStep("Configure tgb eth1 with dhcp enable")
        self.__enableDHCPInterface(tg=self.tgs[1], interfaceNO=1)

        self.step.genStep("Add route on tgb for keep connection to your computer. ")
        gateway = self.getGateway(tgsession=self.tgs[1]["tgsess"])
        self.step.genInfo("Get gateway ip address:%s" % gateway)
        self.addRouteForTg(tgsession=self.tgs[1]["tgsess"], gateway=gateway)

        self.step.genStep("Configure tga eth1 as dhcp server for providing ip address space of tgb eth1, start dhcpd service.")
        dhcpConfiguration = self.getDhcpConfigurationFromIp(self.tb_para["TG2_DPIP"],startIp=30, endIp=100, dns=(lab_credentials.get('ip_0385')), ntp=(lab_credentials.get('ip_0527')))
        self.step.genStep("Setup DHCP server on wanem and start dhcpd service.")
        configure_content = (
            "ddns-update-style interim;\n"
            "ignore client-updates;\n"
            "subnet %s netmask %s {\n"
            "range %s %s;\n"
            "option subnet-mask %s;\n"
            "option broadcast-address %s;\n"
            "option routers %s;\n"
            "option domain-name-servers %s;\n"
            "option ntp-servers %s;\n"
            "default-lease-time %s;\n"
            "max-lease-time %s;\n"
            "}\n"
            "subnet %s.0 netmask %s {\n"
            "}\n"
            % (
            dhcpConfiguration['dhcp_subnet'], dhcpConfiguration['dhcp_netmask'], dhcpConfiguration['dhcp_range_from'],
            dhcpConfiguration['dhcp_range_to'],
            dhcpConfiguration['dhcp_subnet_mask'], dhcpConfiguration['dhcp_boardcast'],
            dhcpConfiguration['dhcp_router'], dhcpConfiguration['dhcp_dns'], dhcpConfiguration['dhcp_ntp'],
            dhcpConfiguration['dhcp_default_lease_time'], dhcpConfiguration['dhcp_max_lease_time'],
            '.'.join(re.split(r'\.', self.tb_para["TG1_DPIP"])[0:3]), dhcpConfiguration['dhcp_netmask'])
        )
        self.tgs[0]["tgsess"].execute("mv -f /etc/dhcpd.conf /etc/dhcpd.conf.bak")
        self.tgs[0]["tgsess"].execute("echo '%s' > /etc/dhcpd.conf" % configure_content)
        self.tgs[0]["tgsess"].execute("service dhcpd restart")

        self.step.genStep("Remove default gateway and add one for wan0.")
        gateway = self.getGateway(tgsession = self.tgs[0]["tgsess"])
        self.step.genInfo("Get gateway ip address:%s" % gateway)
        self.addRouteForAppliance(tgsession = self.tgs[0]["tgsess"], spsesssion = self.spsessions[1], gateway = gateway)
        self.spsessions[1].execute("no ip default-gateway")
        self.spsessions[1].execute("ip default-gateway %s wan0" % self.tb_para["WANEM_DPIP2"])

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

        self.step.genInfo(json_data)
        ret = appliancePost(RestURL.DEPLOYMENT, json_data, other_app="yes")
        self.step.genInfo(ret)

    def __verifyTunnelsUpOverOne(self, spsessions, loops=30, interval=15):
        # Verify tunnels are created and up - active
        # The number of "Up - Active" should be equal to the number of tunnels
        self.step.genStep("Verify tunnels are created and up/active.")
        enough_tunnels = False
        for sess in spsessions:
            for i in range(loops):
                response = sess.execute("show tunnel summary")
                count = response.count("Up - Active")
                self.step.genInfo("%s tunnels are created and up/active." % count)
                if count >= 1:
                    return True
                time.sleep(interval)
        return False

    def __enableDHCPInterface(self, tg=None, interfaceNO=1):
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
                ifcfg_eth_content_new.append(line)
        ifcfg_eth_content_new.append("BOOTPROTO=dhcp")
        tg['tgsess'].execute("echo '%s' > /etc/sysconfig/network-scripts/ifcfg-eth%d" % ("\r".join(ifcfg_eth_content_new), interfaceNO))

    def tearDown(self):
        try:
            self.spsessions[1].execute("write memory")
            list(map(lambda x: x.close(), self.spsessions))
            clearAllTgInfos(self.tgs)
        except Exception as e:
            self.step.genWarning("Exception: %s" % e)
