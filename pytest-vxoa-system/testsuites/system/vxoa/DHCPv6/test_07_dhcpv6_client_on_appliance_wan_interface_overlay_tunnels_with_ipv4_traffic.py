import pytest
from api.common.apmgm_dependency import *
from templates.vxoa.system_vxoa_dhcpv6_temp import SystemVxoaDHCPv6Temp


pytestmark = [
    pytest.mark.systemtest_vxoa_dhcpv6,
    pytest.mark.test_07_dhcpv6_client_on_appliance_wan_interface_overlay_tunnels_with_ipv4_traffic
]
class Test07DHCPv6WANInterfaceIPv4Traffic(SystemVxoaDHCPv6Temp, TestCase):
    """
    VXOA-62002:TE-890/VXOA-50133 Appliance wan Interface as dhcpv6 client and overlay tunnels on it and ipv4 traffic .
    Description: verfiying the DHCPv6 address recived from the VR1 acting as the DHCPv6 server and tunnel on it.
    Supported Version: <redacted-ip>,<redacted-ip>+
    author: Jkumar

    steps:
        1.Modify the Deployment page to get v6 address on the wan1.
        3.Verfiy that the IPv6 address is recived from the Server.
        3.Build overlay tunnel on the interface.
        4.Verfiy the ipv4 traffic via ipv6 tunnel
    """

    def setUp(self):
        self.init()
        self.flow_ips = [self.tb_params["tga-eth1-ipv4"],self.tb_params["tgb-eth1-ipv4"]]
        self.tgs = self.drive_data['tgs']
        self.app_lan_ips = [self.tb_params["ecva-lan0-ipv4"],self.tb_params["ecvb-lan0-ipv4"]]
        self.config_dhcpv6_on_appliance_wan1()
        self.flow_count = 1
        self.flow_index = 0
        BIOdetail = {'name': "Catchall",
                     'wanPorts': {"primary": ["7"], "backup": []},
                     'boostTraffic': True,
                     'zoneId': 0,
                     'overlayFallbackOption': '1',
                     'internetPolicy': {"policyList": ["backhaul_via_overlay"],
                                        "localBreakout": {"primary": [], "backup": []}},
                     'match': {
                         "overlayAcl": "{\"data\":{\"Overlay_Catchall\":{\"entry\":{\"1000\":{\"permit\":true,\"comment\":\"\"}}}},\"options\":{\"merge\":true,\"delDependent\":true}}"}}

        app1_deployment = applianceGetBySp(RestURL.DEPLOYMENT, self.sps[0])
        app1_deployment["modeIfs"][0]["applianceIPs"][0]['mask'] = 24
        app1_deployment["modeIfs"][0]["applianceIPs"][0]['ip'] = self.app_lan_ips[0]

        app2_deployment = applianceGetBySp(RestURL.DEPLOYMENT, self.sps[1])
        self.deep_app2_deployment = copy.deepcopy(app2_deployment)
        app2_deployment["modeIfs"][0]["applianceIPs"][0]['mask'] = 24
        app2_deployment["modeIfs"][0]["applianceIPs"][0]['ip'] = self.app_lan_ips[1]

        appliancePostBySp(RestURL.DEPLOYMENT, app1_deployment, self.sps[0])
        appliancePostBySp(RestURL.DEPLOYMENT, app2_deployment, self.sps[1])
        time.sleep(80)

        self.createBIO(BIOdetail=BIOdetail)
        self.applyBIO(sps=self.sps)
        time.sleep(30)

    def test_07_dhcpv6_client_on_appliance_wan_interface_overlay_tunnels_with_ipv4_traffic(self):

        dhcpv6_address = self.get_dhcpv6_address()
        self.verfiy_dhcpv6_address(dhcpv6_address)


        self.sendallTraffic(src_ip=self.flow_ips[0], dst_ip=self.flow_ips[1],src=self.tgs[0], dst=self.tgs[1])

        expected_flow_details = [
                                {'section' : 'General',
                                 'sub_section' : 'Route',
                                 'flow_field' : 'Overlay',
                                 'value' : 'Catchall'
                                }]


        #verfiy flow details
        self.verifyFlowDetail(src_ip=self.flow_ips[0], dst_ip=self.flow_ips[1],port="0", sp=self.sps[0], multiple_details=True,
                         expected_flow_details=expected_flow_details)

        self.validate_ping_traffic()

    def tearDown(self):
        self.abortTraffic(only_source=True)
        self.removeBIO()
        list(map(lambda x: x.close(), self.spsessions))
        self.remove_dhcpv6_config_from_wan1()
        appliancePostBySp(RestURL.DEPLOYMENT, self.deep_app2_deployment, self.sps[1])
        if self.traffic_src_sess:
            self.traffic_src_sess.close()