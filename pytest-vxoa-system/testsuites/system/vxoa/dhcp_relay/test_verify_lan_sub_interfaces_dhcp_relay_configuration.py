import pytest
from api.common.apmgm_dependency import *
from api.common.temp_dependency import *

pytestmark = [
    pytest.mark.systest_dhcp,
    pytest.mark.dhcp_relay,
    pytest.mark.test_verify_lan_sub_interfaces_dhcp_relay_configuration
]
class TestVerifyLanSubInterfacesDhcpRelayConfiguration(SystemVxoaDhcpRelayTemp, TestCase):
    """
    dhcp-relay_02:Verification of DHCP relay configuration on the LAN sub-interfaces of appliance
    author: Roxanne
    """
    def init(self):
        self.dhcpserver = [self.tb_para["TG1_DPIP"], self.tb_para["TG3_DPIP"]]
        self.vlan0 = self.tb_para['ecvb-lan0-vlan-ip']
        self.vlan0_id = "10"
        self.vlan1 = self.tb_para['ecvb-lan1-vlan-ip']
        self.vlan1_id = "11"
        self.subinterfaceNO = 1

    def test_verify_lan_sub_interfaces_dhcp_relay_configuration(self):
        #configure dhcp relay on lan0 sub-interface
        self.changeDeployment()
        self.setupDHCPRelay(self.interfaceNO, self.subinterfaceNO, self.dhcpserver, self.policy[0])
        self.verifyDHCPRelayConfigurationByCLI()

        self.restoreDHCP()

        #configure dhcp relay on lan1 sub-interface
        self.dhcpserver = [self.tb_para["TG2_DPIP"], self.tb_para["TG4_DPIP"]]
        self.interfaceNO = 1
        self.setupDHCPRelay(self.interfaceNO, self.subinterfaceNO, self.dhcpserver, self.policy[1])
        self.verifyDHCPRelayConfigurationByCLI()

    def restoreDHCP(self):
        self.step.genStep("Set dhcp relay on spb to none.")
        json_data = applianceGet(RestURL.DEPLOYMENT, other_app="yes")
        self.step.genInfo(json_data)
        json_data["modeIfs"][self.interfaceNO]["applianceIPs"][self.subinterfaceNO]["dhcpd"]["type"] = "none"
        appliancePost(RestURL.DEPLOYMENT, json_data, other_app="yes")

    def changeDeployment(self):
        self.step.genStep("Create LAN sub-interfaces with VLANs on Appliance.")
        self.spsessions[1].execute("system router rtr1 ip %s /24 nexthop 0.0.0.0 vlan %s" % (self.vlan0, self.vlan0_id))
        self.spsessions[1].execute("system router rtr2 ip %s /24 nexthop 0.0.0.0 vlan %s" % (self.vlan1, self.vlan1_id))

    def restoreDeployment(self):
        self.step.genStep("Restore appliance deployment.")
        cmds = ["no system router rtr1", "no system router rtr2"] + [x for x in self.sps[1]['init_script'].splitlines() if 'rtr1' in x or 'rtr2' in x]
        for cmd in cmds: self.spsessions[1].execute(cmd)