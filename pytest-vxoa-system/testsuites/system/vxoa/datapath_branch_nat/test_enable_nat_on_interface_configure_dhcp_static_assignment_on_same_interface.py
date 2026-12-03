import lab_credentials
import pytest
# coding=utf-8
from api.common.apmgm_dependency import *
from api.common.temp_dependency import *
import ipaddress

pytestmark = [
    pytest.mark.systemtest_vxoa_branch_nat,
    pytest.mark.datapath_branch_nat,
    pytest.mark.test_enable_nat_on_interface_configure_dhcp_static_assignment_on_same_interface,
    pytest.mark.datapath_branch_nat_mini
]
class TestEnableNATOnInterfaceConfigureDHCPStaticAssignmentOnSameInterface(SystemVxoaBranchNatTemp, TestCase):
    """
    VXOA-53385:Enable NAT on lan interface and configure static DHCP assignment on the same LAN interface
    author: Roxanne
    """
    def init(self):
        self.src_subnet = self.tgb['datapath_ip'] + '/32'
        self.dst_subnet = self.tga['datapath_ip']+'/32'
        self.trans_src = (lab_credentials.get('ip_2396') + "/32")
        self.trans_dst = ""

    def test_enable_nat_on_interface_configure_dhcp_static_assignment_on_same_interface(self):
        self.createTunnels()
        self.configSubnetSharing()
        self.addStaticRoute()

        self.setupDHCPServerOnLanInterfaces()
        self.enableDHCPInterfaceOnTG(tg=self.tgb, interfaceNO=1)
        self.verifyIPAllocationOnTG(tg=self.tgb, interfaceNO=1, ipaddr=self.tgb['datapath_ip'])

        self.configNATRule(self.sps[0])
        self.checkRuleCreatedByTunbug(self.spsessions[0])
        self.sendTraffic()
        self.checkNatTranslationByTunbug()
        self.verifyFlow()

    def setupDHCPServerOnLanInterfaces(self):
        self.step.genStep("Configure DHCP Server on Lan Interfaces")
        mac = self.getInterfaceMacAddress(tg=self.tgb)
        json_data = applianceGet(RestURL.DEPLOYMENT, self.sps[0])
        json_data["modeIfs"][0]["applianceIPs"][0]["dhcpd"] = {}
        json_data["modeIfs"][0]["applianceIPs"][0]["dhcpd"]["type"] = "server"
        json_data["modeIfs"][0]["applianceIPs"][0]["dhcpd"]["server"] = {}
        json_data["modeIfs"][0]["applianceIPs"][0]["dhcpd"]["relay"] = {}

        json_data["modeIfs"][0]["applianceIPs"][0]["dhcpd"]["server"]["prefix"] = re.findall(r'.*\.', self.tgb['datapath_ip'])[0] + '0' + '/24'
        json_data["modeIfs"][0]["applianceIPs"][0]["dhcpd"]["server"]["ipStart"] = (lab_credentials.get('ip_1600'))
        json_data["modeIfs"][0]["applianceIPs"][0]["dhcpd"]["server"]["ipEnd"] = (lab_credentials.get('ip_1601'))
        json_data["modeIfs"][0]["applianceIPs"][0]["dhcpd"]["server"]["host"] = {"tgb":{"mac": mac.strip().upper(), "ip": self.tgb['datapath_ip']}}

        self.step.genInfo(json_data)
        appliancePostBySp(RestURL.DEPLOYMENT, json_data, self.sps[0])

    def restoreDHCP(self):
        self.step.genStep("Set dhcp server on appliance to none.")
        json_data = applianceGet(RestURL.DEPLOYMENT, self.sps[0])
        self.step.genInfo(json_data)
        json_data["modeIfs"][0]["applianceIPs"][0]["dhcpd"]["type"] = "none"
        json_data["modeIfs"][0]["applianceIPs"][0]["dhcpd"]["server"] = {}
        appliancePostBySp(RestURL.DEPLOYMENT, json_data, self.sps[0])

    def getInterfaceMacAddress(self, tg):
        response = tg['tgsess'].execute("ifconfig eth1")
        mac = re.findall(r'ether (.*)txqueuelen', response)[0]
        self.step.genInfo("MAC: %s" % mac)
        return mac

    def after(self):
        self.restoreDHCP()
        self.restoreStaticInterfaceOnTG(tg=self.tgb, interfaceNO=1)