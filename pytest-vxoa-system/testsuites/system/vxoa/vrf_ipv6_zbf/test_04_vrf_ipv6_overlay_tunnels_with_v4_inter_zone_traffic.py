import pytest
from api.common.apmgm_dependency import *
from templates.vxoa.system_vxoa_vrf_dhcpv6_temp import SystemVxoaVrfDHCPv6Temp



pytestmark = [
    pytest.mark.systemtest_vxoa_vrf_ipv6_zbf,
    pytest.mark.test_04_vrf_ipv6_overlay_tunnels_with_v4_inter_zone_traffic
]
class Test04VrfIPv6OverlayTunnelsWithV4InterzoneTraffic(SystemVxoaVrfDHCPv6Temp, TestCase):
    """
    VXOA-62775: TE-937 IPv6 Overlay Tunnels with Allow inter ZBF, verify the ipv4 traffic between sites.
    Description: verify the ipv4 traffic between sites..
    Supported Version: <redacted-ip>+
    author: Jkumar

    steps:
        1.Create the Security policy to allow inter zone traffic.
        2.Change the deployment page to accept the ipv4 traffic.
        3.Build overlay tunnel.
        4.Verify the TCP/UDP/ICMP traffic via ipv6 tunnel.
    """

    def setUp(self):
        self.init()
        self.drive_data = LoadDriveData.getDriveData(os.path.dirname(__file__) + "/drivedata.csv")
        self.flow_ips = self.drive_data['flow_ipv4']
        self.tgs = self.drive_data['tgs']
        self.app_lan_ips = self.drive_data['app_lan_ips']
        self.flow_count = 1
        self.flow_index = 0
        self.rest = GmsRest()
        self.BIOdetail = {'name': "Catchall",
                     'wanPorts': {"primary": ["1"], "backup": []},
                     'boostTraffic': True,
                     'zoneId': 0,
                     'overlayFallbackOption': '1',
                     'internetPolicy': {"policyList": ["backhaul_via_overlay"],
                                        "localBreakout": {"primary": [], "backup": []}},
                     'match': {
                         "overlayAcl": "{\"data\":{\"Overlay_Catchall\":{\"entry\":{\"1000\":{\"permit\":true,\"comment\":\"\"}}}},\"options\":{\"merge\":true,\"delDependent\":true}}"}}


        self.netpk1 = self.rest.getAppliancesNepk(self.sps[0]['name'])
        self.ports = self.drive_data["ports"]




    def test_04_vrf_ipv6_overlay_tunnels_with_v4_inter_zone_traffic(self):
        self.step.genInfo("Change the deployment page to have ipv4 on lan interfaces on both appliances")
        self.config_ipv4_on_lan_interfaces()
        self.createBIO(BIOdetail=self.BIOdetail)
        self.applyBIO(sps=self.sps)
        time.sleep(30)
        self.step.genInfo("Create zones accept and deny")
        self.create_zones()

        self.step.genInfo("apply accept and deny  zone to lan interfaces")
        self.update_deployment_profile_vrf(
            sp=self.sps[0], all_update=False, zone_update=True, zones=[self.accept_zone], interfaces=["lan0"],
            vrfs=[self.red_segment])
        self.update_deployment_profile_vrf(
            sp=self.sps[1], all_update=False,zone_update=True, zones=[self.deny_zone], interfaces=["lan0"],
            vrfs=[self.red_segment])
        time.sleep(80)
        self.step.genInfo("send traffic and verfiy the inter zone traffic fails with default config")
        self.sendallTraffic(src=self.tgs[0], dst=self.tgs[1], tcp_ports=self.ports[:1],src_ip=self.flow_ips[0], dst_ip=self.flow_ips[1],
                            udp_ports=self.ports[-1:])
        #self.sendallTraffic(src=self.tgs[0], dst=self.tgs[1], tcp_ports=self.ports[:1],ping=False,src_ip=self.flow_ips[0], dst_ip=self.flow_ips[1])

        self.verify_inter_flow_denied(ipv4=True,src_ip=self.flow_ips[0], dst_ip=self.flow_ips[1])
        self.abortTraffic()
        time.sleep(30)
        self.resetFlows(spsessions=self.spsessions)


        self.step.genInfo("Allow inter zone traffic by editing the sec policies")

        self.config_to_allow_inter_zone_traffic(self.red_segment, self.accept_zone, self.deny_zone)

        self.sendallTraffic(src=self.tgs[0], dst=self.tgs[1], tcp_ports=self.ports[:1], src_ip=self.flow_ips[0],
                            dst_ip=self.flow_ips[1],
                            udp_ports=self.ports[-1:])

        self.verfiy_inter_zone_flow_accepted(ipv4=True,src_ip=self.flow_ips[0], dst_ip=self.flow_ips[1])


    def tearDown(self):
        try:
            self.step.genInfo("Restore settings")
            self.remove_ipv4_config_lan_intefaces()
            self.abortTraffic()
            self.resetFlows(spsessions=self.spsessions)
            self.removeBIO()
            self.remove_zones()
            time.sleep(120)
            list(map(lambda x: x.close(), self.spsessions))
        except Exception as e:
            self.step.genWarning("Exception: %s" % e)


