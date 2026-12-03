import pytest
from api.common.apmgm_dependency import *
from templates.vxoa.system_vxoa_vrf_dhcpv6_temp import SystemVxoaVrfDHCPv6Temp



pytestmark = [
    pytest.mark.systemtest_vxoa_vrf_ipv6_zbf,
    pytest.mark.test_05_vrf_ipv6_overlay_tunnels_with_ipv6_intra_inter_zone_traffic
]
class Test05VrfIpv6OverlayTunnelsWithIpv6IntraInterZoneTraffic(SystemVxoaVrfDHCPv6Temp,TestCase):
    """
    VXOA-62776: TE-937 IPv6 Overlay Tunnels with Allow/Deny intra/inter ZBF, verify the ipv6 traffic between sites.
    Description: verify the ipv4 traffic between sites..
    Supported Version: <redacted-ip>+
    author: Jkumar

    steps:
        1. Create Zones.
        2.Create the Security policy to allow intra/inter zone traffic.
        3.Build overlay tunnel.
        4.Verify the TCP/UDP/ICMP v6 traffic via ipv6 tunnel.
    """

    def setUp(self):
        self.init()
        self.drive_data = LoadDriveData.getDriveData(os.path.dirname(__file__) + "/drivedata.csv")
        self.flow_ips = self.drive_data['flow_ipv6']
        self.tgs = self.drive_data['tgs']
        #self.app_lan_ips = self.drive_data['app_lan_ips']
        #self.config_dhcpv6_on_appliance_wan1()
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




    def test_05_vrf_ipv6_overlay_tunnels_with_ipv6_intra_inter_zone_traffic(self):
        self.step.genInfo("overlay_tunnels_with_ipv6_intra_inter_zone_traffic")

        self.createBIO(BIOdetail=self.BIOdetail)
        self.applyBIO(sps=self.sps)
        time.sleep(30)
        self.step.genInfo("Create zones accept and deny")
        self.create_zones()

        self.step.genInfo("apply accept zone to lan interfaces")
        self.update_deployment_profile_vrf(
            sp=self.sps[0], all_update=False, zone_update=True,zones=[self.accept_zone], interfaces=["lan0"],
            vrfs=[self.red_segment])
        self.update_deployment_profile_vrf(
            sp=self.sps[1], all_update=False,zone_update=True, zones=[self.accept_zone], interfaces=["lan0"],
            vrfs=[self.red_segment])
        time.sleep(120)
        self.step.genInfo("send traffic and verfiy the intra zone traffic bwt ecva/ecvb")
        self.sendallIPv6Traffic(src=self.tgs[0], dst=self.tgs[1], tcp_ports=self.ports[:1],src_ip=self.flow_ips[0], dst_ip=self.flow_ips[1],
                            udp_ports=self.ports[-1:])
        time.sleep(30)
        self.verfiy_inter_zone_flow_accepted(src_ip=self.flow_ips[0], dst_ip=self.flow_ips[1])

        self.abortv6Traffic()
        self.resetFlows(spsessions=self.spsessions)
        time.sleep(30)

        self.step.genInfo("Rebooting the Appliance and verfiying the persistency")
        self.spsessions[0].execute("reboot")
        time.sleep(180)

        self.spsessions = [ApplianceSession(x) for x in self.sps]

        self.sendallIPv6Traffic(src=self.tgs[0], dst=self.tgs[1], tcp_ports=self.ports[:1], src_ip=self.flow_ips[0],
                                dst_ip=self.flow_ips[1],
                                udp_ports=self.ports[-1:])
        time.sleep(30)
        self.verfiy_inter_zone_flow_accepted(src_ip=self.flow_ips[0], dst_ip=self.flow_ips[1])

        self.abortv6Traffic()
        self.resetFlows(spsessions=self.spsessions)
        time.sleep(30)

        self.step.genInfo("apply accept zone to sp1 lan interface and deny zone to sp2 lan interface")
        self.update_deployment_profile_vrf(
            sp=self.sps[0], all_update=False, zone_update=True, zones=[self.accept_zone], interfaces=["lan0"],
            vrfs=[self.red_segment])
        self.update_deployment_profile_vrf(
            sp=self.sps[1], all_update=False, zone_update=True, zones=[self.deny_zone], interfaces=["lan0"],
            vrfs=[self.red_segment])
        time.sleep(120)
        self.step.genInfo("send traffic and verfiy the inter zone traffic fails with default config")
        self.sendallIPv6Traffic(src=self.tgs[0], dst=self.tgs[1], tcp_ports=self.ports[:1], src_ip=self.flow_ips[0],
                                dst_ip=self.flow_ips[1],
                                udp_ports=self.ports[-1:])
        time.sleep(30)
        self.verify_inter_flow_denied(src_ip=self.flow_ips[0], dst_ip=self.flow_ips[1])

        self.abortv6Traffic()
        self.resetFlows(spsessions=self.spsessions)
        time.sleep(30)

        self.step.genInfo("Allow inter zone traffic by editing the sec policies")

        self.config_to_allow_inter_zone_traffic(self.red_segment, self.accept_zone, self.deny_zone)
        time.sleep(120)
        self.sendallIPv6Traffic(src=self.tgs[0], dst=self.tgs[1], tcp_ports=self.ports[:1], src_ip=self.flow_ips[0],
                            dst_ip=self.flow_ips[1],
                            udp_ports=self.ports[-1:])
        time.sleep(30)
        self.verfiy_inter_zone_flow_accepted(src_ip=self.flow_ips[0], dst_ip=self.flow_ips[1])
        self.abortv6Traffic()
        self.resetFlows(spsessions=self.spsessions)
        time.sleep(30)

        self.step.genInfo("Rebooting the Appliance and verfiying the persistency")
        self.spsessions[0].execute("reboot")
        time.sleep(180)
        self.spsessions = [ApplianceSession(x) for x in self.sps]
        self.sendallIPv6Traffic(src=self.tgs[0], dst=self.tgs[1], tcp_ports=self.ports[:1], src_ip=self.flow_ips[0],
                                dst_ip=self.flow_ips[1],
                                udp_ports=self.ports[-1:])
        time.sleep(30)
        self.verfiy_inter_zone_flow_accepted(src_ip=self.flow_ips[0], dst_ip=self.flow_ips[1])

        self.abortv6Traffic()
        self.resetFlows(spsessions=self.spsessions)
        time.sleep(30)


    def tearDown(self):
        try:
            self.abortv6Traffic()
            self.resetFlows(spsessions=self.spsessions)
            self.removeBIO()
            self.remove_zones()
            list(map(lambda x: x.close(), self.spsessions))
        except Exception as e:
            self.step.genWarning("Exception: %s" % e)

