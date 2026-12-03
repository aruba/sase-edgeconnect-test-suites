import pytest
from api.common.apmgm_dependency import *
from templates.vxoa.system_vxoa_dhcpv6_temp import SystemVxoaDHCPv6Temp


pytestmark = [
    pytest.mark.systemtest_vxoa_dhcpv6,
    pytest.mark.test_04_dhcpv6_client_on_appliance_wan_interface_fw_mode_statefull_snat
]
class Test04DHCPv6ApplianceWANInterfaceModeSNAT(SystemVxoaDHCPv6Temp,TestCase,):
    """
    VXOA-62000:TE-890/VXOA-50133 DHCPv6_client on appliance wan interface fw_mode statefull SNAT
    Description: verfiying the DHCPv6 address recived from the VR1 acting as the DHCPv6 server.
    Supported Version: <redacted-ip>,<redacted-ip>+
    author: Jkumar

    steps:
        1.Configure the DHCPv6 server on VR1.
        2.Modify the Deployment page to get v6 address on the wan1 with fw mode as statefull SNAT.
        3.Verfiy that the IPv6 address is recived from the Server.
        4. verfiy the DHCPv6 address persistency by shutdown interface.

    """

    def setUp(self):
        self.init()
        self.config_dhcpv6_on_appliance_wan1(fw_mode="Statefull+SNAT")


    def test_04_dhcpv6_client_on_appliance_wan_interface_fw_mode_statefull_sant(self):

        dhcpv6_address = self.get_dhcpv6_address()
        self.verfiy_dhcpv6_address(dhcpv6_address)
        self.step.genInfo("shutting down the Appliance DHCPv6 interface and verfiying the persistency")
        self.spsessions[0].execute("interface wan1 shutdown")
        time.sleep(60)
        show_interface_shut = self.spsessions[0].execute("show interfaces wan1 brief")
        self.step.genInfo(re.findall(dhcpv6_address, show_interface_shut))
        assert_false(re.search(dhcpv6_address, show_interface_shut),"No IPv6 address when the interface shutdown")
        self.spsessions[0].execute("no interface wan1 shutdown")
        time.sleep(60)
        self.verfiy_dhcpv6_address(dhcpv6_address)


    def tearDown(self):
        self.spsessions[0].execute("no interface wan1 shutdown")
        list(map(lambda x: x.close(), self.spsessions))
        self.remove_dhcpv6_config_from_wan1()


