import pytest
from api.common.apmgm_dependency import *
from api.common.temp_dependency import *

pytestmark = [
    pytest.mark.systest_dhcp,
    pytest.mark.dhcp_relay,
    pytest.mark.test_verify_lan_dhcp_relay_reboot_after_configuration
]
class TestVerifyLanDhcpRelayRebootAfterConfiguration(SystemVxoaDhcpRelayTemp, TestCase):
    """
    dhcp-relay_03:Verification of DHCP Relay configuration when appliance is rebooted after saving the configuration
    author: Roxanne
    """
    def init(self):
        self.dhcpserver = [self.tb_para["TG1_DPIP"], self.tb_para["TG3_DPIP"]]
        self.vlan0 = self.tb_para['ecvb-lan0-vlan-ip']
        self.vlan0_id = "10"
        self.vlan1 = self.tb_para['ecvb-lan1-vlan-ip']
        self.vlan1_id = "11"
        self.subinterfaceNO = 1

    def test_verify_lan_dhcp_relay_reboot_after_configuration(self):
        self.changeDeployment()
        self.setupDHCPRelay(self.interfaceNO, self.subinterfaceNO, self.dhcpserver, self.policy[0])
        self.interfaceNO = 1
        self.setupDHCPRelay(self.interfaceNO, self.subinterfaceNO, self.dhcpserver, self.policy[0])
        self.verifyDHCPRelayConfigurationByCLI()

        self.reboot_appliance()
        self.verifyDHCPRelayConfigurationByCLI()

    def changeDeployment(self):
        self.step.genStep("Create LAN sub-interfaces with VLANs on Appliance.")
        self.spsessions[1].execute("system router rtr1 ip %s /24 nexthop 0.0.0.0 vlan %s" % (self.vlan0, self.vlan0_id))
        self.spsessions[1].execute("system router rtr2 ip %s /24 nexthop 0.0.0.0 vlan %s" % (self.vlan1, self.vlan1_id))

    def restoreDeployment(self):
        self.step.genStep("Restore appliance deployment.")
        cmds = ["no system router rtr1", "no system router rtr2"] + [x for x in self.sps[1]['init_script'].splitlines() if 'rtr1' in x or 'rtr2' in x]
        for cmd in cmds: self.spsessions[1].execute(cmd)

