import pytest
from api.common.apmgm_dependency import *
from templates.vxoa.system_vxoa_dhcpv6_temp import SystemVxoaDHCPv6Temp


pytestmark = [
    pytest.mark.systemtest_vxoa_dhcpv6,
    pytest.mark.test_02_dhcpv6_client_on_appliance_wan_sub_interface
]
class Test01DHCPv6ApplianceWANSubInterface(SystemVxoaDHCPv6Temp,TestCase,):
    """
    VXOA-61998:TE-890/VXOA-50133 Appliance WAN Interface/Sub INterface as dhcpv6 client
    Description: verfiying the DHCPv6 address recived from the VR1 acting as the DHCPv6 server.
    Supported Version: <redacted-ip>,<redacted-ip>+
    author: Jkumar

    steps:
        1.Configure the DHCPv6 server on VR1.
        2.Modify the Deployment page to get v6 address on the wan1 and wan1 sub interface.
        3.Verfiy that the IPv6 address is recived from the Server.
        4. verfiy the DHCPv6 address persistency by shutdown interface.
        5. verfiy the DHCPv6 address persistency by rebooting appliance.

    """

    def setUp(self):
        self.init()
        self.sub_ipv6_address = "2002:1111:1111:1111"
        self.config_dhcpv6_on_appliance_wan1(sub_interface=True)
        time.sleep(60)


    def test_02_dhcpv6_client_on_appliance_wan_sub_interface(self):
        dhcpv6_address = self.get_dhcpv6_address()
        dhcpv6_sub_int_address = self.get_dhcpv6_address(sub_ipv6_address=self.sub_ipv6_address)
        self.verfiy_dhcpv6_address(dhcpv6_address)
        self.verfiy_dhcpv6_address(dhcpv6_sub_int_address,intf_name = "wan1.100")
        self.step.genInfo("shutting down the Appliance DHCPv6 sub interface and verfiying the persistency")
        self.spsessions[0].execute("interface wan1.100 shutdown")
        time.sleep(60)
        show_interface_shut = self.spsessions[0].execute("show interfaces wan1.100 brief")
        self.step.genInfo(re.findall(dhcpv6_address, show_interface_shut))
        assert_false(re.search(dhcpv6_sub_int_address, show_interface_shut),"No IPv6 address when the interface shutdown")
        self.spsessions[0].execute("no interface wan1.100 shutdown")
        time.sleep(60)
        self.verfiy_dhcpv6_address(dhcpv6_address)
        self.verfiy_dhcpv6_address(dhcpv6_sub_int_address, intf_name="wan1.100")
        self.step.genInfo("Rebooting the Appliance and verfiying the persistency")
        self.spsessions[0].execute("reboot")
        time.sleep(220)
        self.spsessions = [ApplianceSession(x) for x in self.sps]
        self.verfiy_dhcpv6_address(dhcpv6_address)
        self.verfiy_dhcpv6_address(dhcpv6_sub_int_address, intf_name="wan1.100")




    def tearDown(self):
        self.spsessions[0].execute("no interface wan1 shutdown")
        list(map(lambda x: x.close(), self.spsessions ))
        self.remove_dhcpv6_config_from_wan1()

