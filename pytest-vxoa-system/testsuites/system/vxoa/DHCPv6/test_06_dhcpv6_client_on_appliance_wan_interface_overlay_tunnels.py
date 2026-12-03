import pytest
from api.common.apmgm_dependency import *
from templates.vxoa.system_vxoa_dhcpv6_temp import SystemVxoaDHCPv6Temp



pytestmark = [
    pytest.mark.systemtest_vxoa_dhcpv6,
    pytest.mark.test_06_dhcpv6_client_on_appliance_wan_interface_overlay_tunnels
]
class Test06DHCPv6WANInterfaceOverlayTunnelsIPv6Traffic(SystemVxoaDHCPv6Temp, TestCase):
    """
    VXOA-62002:TE-890/VXOA-50133 Appliance wan Interface as dhcpv6 client and overlay tunnels on it.
    Description: verfiying the DHCPv6 address recived from the VR1 acting as the DHCPv6 server and tunnel on it.
    Supported Version: <redacted-ip>,<redacted-ip>+
    author: Jkumar

    steps:
        1.Modify the Deployment page to get v6 address on the wan1.
        3.Verfiy that the IPv6 address is recived from the Server.
        3.Build overlay tunnel on the interface.
        4.Verfiy the end to end ping6 by pinging tga->tgb eth1 IPv6 .
        5.Verfoiy the ipv4 traffic via ipv6 tunnel
    """

    def setUp(self):
        self.init()
        self.flow_ips = [self.tb_params["tga-eth1"],self.tb_params["tgb-eth1"]]
        self.tgs = self.drive_data['tgs']
        self.config_dhcpv6_on_appliance_wan1()
        BIOdetail = {'name': "Catchall",
                     'wanPorts': {"primary": ["7"], "backup": ["1"]},
                     'boostTraffic': True,
                     'zoneId': 0,
                     'overlayFallbackOption': '1',
                     'internetPolicy': {"policyList": ["backhaul_via_overlay"],
                                        "localBreakout": {"primary": [], "backup": []}},
                     'match': {
                         "overlayAcl": "{\"data\":{\"Overlay_Catchall\":{\"entry\":{\"1000\":{\"permit\":true,\"comment\":\"\"}}}},\"options\":{\"merge\":true,\"delDependent\":true}}"}}
        self.createBIO(BIOdetail=BIOdetail)
        self.applyBIO(sps=self.sps)

    def test_06_dhcpv6_client_on_appliance_wan_interface_overlay_tunnels(self):

        dhcpv6_address = self.get_dhcpv6_address()
        self.verfiy_dhcpv6_address(dhcpv6_address)


        self.sendallIPv6Traffic(src_ip=self.flow_ips[0], dst_ip=self.flow_ips[1],src=self.tgs[0], dst=self.tgs[1])
        self.validate_ping_traffic()

        self.check_tunnel_status(sp=self.sps[0], tunnel='all')



    def tearDown(self):
        self.abortTraffic(only_source=True)
        self.removeBIO()
        list(map(lambda x: x.close(), self.spsessions))
        self.remove_dhcpv6_config_from_wan1()
        if self.traffic_src_sess:
            self.traffic_src_sess.close()