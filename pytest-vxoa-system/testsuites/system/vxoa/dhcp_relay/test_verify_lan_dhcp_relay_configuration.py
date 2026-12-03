import pytest
from api.common.apmgm_dependency import *
from api.common.temp_dependency import *

pytestmark = [
    pytest.mark.systest_dhcp,
    pytest.mark.dhcp_relay,
    pytest.mark.test_verify_lan_dhcp_relay_configuration
]
class TestVerifyLanDhcpRelayConfiguration(SystemVxoaDhcpRelayTemp, TestCase):
    """
    dhcp-relay_01:Verification of DHCP relay configuration on the LAN interfaces of appliance
    author: Roxanne
    """
    def init(self):
        self.dhcpserver = [self.tb_para["TG1_DPIP"], self.tb_para["TG3_DPIP"]]

    def test_verify_lan_dhcp_relay_configuration(self):
        self.setupDHCPRelay(self.interfaceNO, self.subinterfaceNO, self.dhcpserver, self.policy[0])
        self.verifyDHCPRelayConfigurationByCLI()

        self.restoreDHCPConfiguration()

        self.dhcpserver = [self.tb_para["TG2_DPIP"], self.tb_para["TG4_DPIP"]]
        self.interfaceNO = 1
        self.setupDHCPRelay(self.interfaceNO, self.subinterfaceNO, self.dhcpserver, self.policy[0])
        self.verifyDHCPRelayConfigurationByCLI()