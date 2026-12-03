import pytest
from api.common.apmgm_dependency import *
from templates.vxoa.system_vxoa_vrf_dhcpv6_temp import SystemVxoaVrfDHCPv6Temp


pytestmark = [
    pytest.mark.systemtest_vxoa_vrf_ipv6_zbf,
    pytest.mark.test_07_vrf_ipv6_lan_to_lan_u_trun_intra_inter_zone_flows
]
class Test07VrfIpv6LanToLanUTrunIntraInterZoneFlows(SystemVxoaVrfDHCPv6Temp,TestCase):
    """
    VXOA-62778: TE-937 IPv6 Overlay Tunnels with Allow/Deny intra/inter ZBF, U-turn LAN flows.
    Description: verify the ipv4 traffic between sites..
    Supported Version: <redacted-ip>+
    author: Jkumar

    steps:
        1. Create Zones.
        2.Create the Security policy to allow intra/inter zone traffic.
        3.Build overlay tunnel.
        4.Verify the TCP/UDP/ICMP v6 traffic via ipv6 tunnel.
        5.Apply inter/intra zone and verfiy the traffic.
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




    def test_07_vrf_ipv6_lan_to_lan_u_trun_intra_inter_zone_flows(self):
        self.step.genInfo("_lan_to_lan_u_trun_intra_inter_zone_flows")
        self.createBIO(BIOdetail=self.BIOdetail)
        self.applyBIO(sps=self.sps)
        time.sleep(30)
        self.create_zones()
        self.step.genInfo("apply accept zone to lan0/ lan2 interfaces")
        self.update_deployment_profile_vrf(
            sp=self.sps[0], all_update=False, zone_update=True,zones=[self.accept_zone,self.accept_zone],
            interfaces=["lan0","lan2"], vrfs=[self.red_segment, self.red_segment])
        time.sleep(180)
        self.step.genInfo("send traffic and verfiy the intra zone traffic ")
        self.sendallIPv6Traffic(src=self.tgs[0], dst=self.tgs[2], tcp_ports=self.ports[:1],src_ip=self.flow_ips[0], dst_ip=self.flow_ips[2],
                            udp_ports=self.ports[-1:])
        time.sleep(30)
        self.verfiy_inter_zone_flow_accepted(src_ip=self.flow_ips[0], dst_ip=self.flow_ips[2])

        self.abortv6Traffic()
        self.resetFlows(spsessions=self.spsessions)
        time.sleep(30)

        self.step.genInfo("apply accept zone to sp1 lan0 interface and deny zone to sp1 lan2 interface")
        self.update_deployment_profile_vrf(
            sp=self.sps[0], all_update=False, zone_update=True, zones=[self.accept_zone, self.deny_zone],
            interfaces=["lan0", "lan2"], vrfs=[self.red_segment, self.red_segment])

        time.sleep(120)
        self.step.genInfo("send traffic and verfiy the inter zone traffic fails with default config")
        self.sendallIPv6Traffic(src=self.tgs[0], dst=self.tgs[2], tcp_ports=self.ports[:1], src_ip=self.flow_ips[0],
                                dst_ip=self.flow_ips[2],
                                udp_ports=self.ports[-1:])
        time.sleep(30)
        self.verify_inter_flow_denied(src_ip=self.flow_ips[0], dst_ip=self.flow_ips[2])

        self.abortv6Traffic()
        self.resetFlows(spsessions=self.spsessions)
        time.sleep(30)

        self.step.genInfo("Allow inter zone traffic by editing the sec policies")

        self.config_to_allow_inter_zone_traffic(self.red_segment, self.accept_zone, self.deny_zone)
        time.sleep(120)
        self.sendallIPv6Traffic(src=self.tgs[0], dst=self.tgs[2], tcp_ports=self.ports[:1], src_ip=self.flow_ips[0],
                                dst_ip=self.flow_ips[2],
                                udp_ports=self.ports[-1:])
        time.sleep(30)
        self.verfiy_inter_zone_flow_accepted(src_ip=self.flow_ips[0], dst_ip=self.flow_ips[2])



    def tearDown(self):
        try:
            self.spsessions[0].execute("no interface wan1 shutdown")
            time.sleep(60)
            self.abortv6Traffic()
            self.resetFlows(spsessions=self.spsessions)
            self.removeBIO()
            self.remove_zones()
            list(map(lambda x: x.close(), self.spsessions))
        except Exception as e:
            self.step.genWarning("Exception: %s" % e)
        
