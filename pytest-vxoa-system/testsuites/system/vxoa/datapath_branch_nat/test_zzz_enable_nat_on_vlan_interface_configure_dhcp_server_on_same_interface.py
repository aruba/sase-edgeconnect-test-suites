import lab_credentials
import pytest
# coding=utf-8
from api.common.apmgm_dependency import *
from api.common.temp_dependency import *
import ipaddress

pytestmark = [
    pytest.mark.systemtest_vxoa_branch_nat,
    pytest.mark.datapath_branch_nat,
    pytest.mark.test_enable_nat_on_vlan_interface_configure_dhcp_server_on_same_interface
]
class TestEnableNATOnVlanInterfaceConfigureDHCPServerOnSameInterface(SystemVxoaBranchNatTemp, TestCase):
    """
    VXOA-53384: Enable NAT on vlan interface and configure DHCP server on the same LAN interface
    author: Roxanne
    """
    def init(self):
        self.tgb_vlan = (lab_credentials.get('ip_2291'))
        self.lan_vlan = (lab_credentials.get('ip_2290'))
        self.vlan_subnet = (lab_credentials.get('ip_2289'))
        self.dst_subnet = self.tga['datapath_ip'] + '/32'
        self.trans_src = (lab_credentials.get('ip_2396') + "/32")
        self.vlan_id = 100

    def test_enable_nat_on_vlan_interface_configure_dhcp_server_on_same_interface(self):
        self.createTunnels()
        self.configSubnetSharing()
        self.addStaticRoute()

        self.configureVlan()
        self.setupDHCPServerOnLanInterfaces()
        self.enableDHCPInterfaceOnTG(tg=self.tgb, interfaceNO='1.100')
        dhcp_ip = self.verifyIPAllocationOnTG(tg=self.tgb, interfaceNO='1.100', ipaddr=self.tgb_vlan)
        self.src_subnet = dhcp_ip + '/32'

        self.configNATRule(self.sps[0])
        self.checkRuleCreatedByTunbug(self.spsessions[0])
        self.sendTraffic()
        self.checkNatTranslationByTunbug()
        self.verifyFlow()

    def setupDHCPServerOnLanInterfaces(self):
        self.step.genStep("Configure DHCP Server on Lan Interfaces")
        json_data = applianceGetBySp(RestURL.DEPLOYMENT, self.sps[0])
        self.step.genInfo(json_data)
        json_data["modeIfs"][0]["applianceIPs"][1]["dhcpd"] = {}
        json_data["modeIfs"][0]["applianceIPs"][1]["dhcpd"]["type"] = "server"
        json_data["modeIfs"][0]["applianceIPs"][1]["dhcpd"]["server"] = {}
        json_data["modeIfs"][0]["applianceIPs"][1]["dhcpd"]["relay"] = {}

        json_data["modeIfs"][0]["applianceIPs"][1]["dhcpd"]["server"]["prefix"] = self.vlan_subnet + "/24"
        json_data["modeIfs"][0]["applianceIPs"][1]["dhcpd"]["server"]["ipStart"] = self.tgb_vlan
        json_data["modeIfs"][0]["applianceIPs"][1]["dhcpd"]["server"]["ipEnd"] = (lab_credentials.get('ip_2292'))

        self.step.genInfo(json_data)
        appliancePostBySp(RestURL.DEPLOYMENT, json_data, self.sps[0])

    def restoreDHCP(self):
        self.step.genStep("Set dhcp server on appliance to none.")
        json_data = applianceGet(RestURL.DEPLOYMENT, self.sps[0])
        self.step.genInfo(json_data)
        json_data["modeIfs"][0]["applianceIPs"][1]["dhcpd"]["type"] = "none"
        json_data["modeIfs"][0]["applianceIPs"][1]["dhcpd"]["server"] = {}
        appliancePostBySp(RestURL.DEPLOYMENT, json_data, self.sps[0])

    def configureVlan(self):
        self.step.genStep("Configure vlan for lan interface on appliance")
        self.spsessions[0].execute(("system router rtr1 ip  %s /24 nexthop 0.0.0.0 vlan 100") % self.lan_vlan)

    def after(self):
        self.restoreDHCP()
        self.spsessions[0].execute("no system router rtr1")
        self.spsessions[0].execute("system router rtr1 create interface lan0 lan")
        self.spsessions[0].execute(("system router rtr1 ip %s /24 nexthop 0.0.0.0 vlan 0") % self.tb_para['ecvb-lan0-ip'])
        self.restoreStaticInterfaceOnTG(tg=self.tgb, interfaceNO="1.100")

    def restoreStaticInterfaceOnTG(self, tg, interfaceNO):
        self.step.genStep("Restore eth%s on tgb back to static ip configuration." % interfaceNO)
        response = tg['tgsess'].execute("ifconfig")
        self.step.genInfo(response)
        tg['tgsess'].execute("ifdown eth%s" % interfaceNO)
        res = tg['tgsess'].execute("cp /etc/sysconfig/network-scripts/ifcfg-eth1.bak /etc/sysconfig/network-scripts/ifcfg-eth1")
        if res == "cp: overwrite '/etc/sysconfig/network-scripts/ifcfg-eth1'? ":
            tg['tgsess'].execute("yes")
        tg['tgsess'].execute("ifdown eth1")
        time.sleep(10)
        tg['tgsess'].execute("ifup eth1")
        time.sleep(10)
        response = tg['tgsess'].execute("ifconfig")
        self.step.genInfo(response)