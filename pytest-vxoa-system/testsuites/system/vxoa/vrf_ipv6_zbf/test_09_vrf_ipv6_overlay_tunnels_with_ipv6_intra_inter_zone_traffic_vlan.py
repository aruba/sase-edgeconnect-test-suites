import lab_credentials
import pytest
from api.common.apmgm_dependency import *
from templates.vxoa.system_vxoa_vrf_dhcpv6_temp import SystemVxoaVrfDHCPv6Temp



pytestmark = [
    pytest.mark.systemtest_vxoa_vrf_ipv6_zbf,
    pytest.mark.test_09_vrf_ipv6_overlay_tunnels_with_ipv6_intra_inter_zone_traffic_vlan
]
class Test09VrfIpv6OverlayTunnelsWithIpv6IntraInterZoneTrafficVlan(SystemVxoaVrfDHCPv6Temp,TestCase):
    """
    VXOA-62780: TE-937 IPv6 Overlay Tunnels with Allow/Deny intra/inter ZBF, verify the ipv6 traffic between sites with VLAN on LAN side.
    Description: verify the ipv4 traffic between sites..
    Supported Version: <redacted-ip>+
    author: Jkumar

    steps:
        1. Create Zones.
        2.Create the Security policy to allow intra/inter zone traffic.
        3.Build overlay tunnel.
        4.Verify the TCP/UDP/ICMP traffic via ipv6 tunnel.
    """

    def setUp(self):
        self.init()
        self.drive_data = LoadDriveData.getDriveData(os.path.dirname(__file__) + "/drivedata.csv")
        self.flow_ips = self.drive_data['flow_vlan_ips']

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
        tgs = createSpecificTgInfos(self.tgs, 'full')
        self.src_tg = tgs[0]['tgsess']
        self.dst_tg = tgs[1]['tgsess']
        self.app1_deployment = applianceGetBySp(RestURL.DEPLOYMENT, self.sps[0])
        self.deep_app1_deployment = copy.deepcopy(self.app1_deployment)
        self.app2_deployment = applianceGetBySp(RestURL.DEPLOYMENT, self.sps[1])
        self.deep_app2_deployment = copy.deepcopy(self.app2_deployment)



    def configVlanOnTGS(self):
        self.step.genStep("Create sub-interfaces with VLANs on TGS.")
        commands1 = self.drive_data["tga_sub_int"]
        list(map(lambda x: self.src_tg.execute(x),commands1))
        commands2 = self.drive_data["tgb_sub_int"]
        list(map(lambda x: self.dst_tg.execute(x), commands2))

    def removeVlanOnTGS(self):
        self.step.genStep("remove vlan config on TGS")
        self.src_tg.execute("ip link del link eth1  eth1.100 type vlan id 100")
        self.dst_tg.execute("ip link del link eth1  eth1.200 type vlan id 200")



    def test_09_vrf_ipv6_overlay_tunnels_with_ipv6_intra_inter_zone_traffic_vlan(self):
        self.step.genInfo("overlay_tunnels_with_ipv6_intra_inter_zone_traffic")

        self.createBIO(BIOdetail=self.BIOdetail)
        self.applyBIO(sps=self.sps)
        time.sleep(30)
        self.configVlanOnTGS()
        self.step.genInfo("Create zones accept and deny")
        self.create_zones()
        # all_zones = applianceGetBySp(RestURL.ALL_ZONES, self.sps[0])
        # zone_ids = []
        # for zone in self.all_zones:
        #     if zone == "Default":
        #         zone_ids.append(0)
        #     else:
        #         for zone_id, zone_data in list(all_zones.items()):
        #             if zone == zone_data["name"]:
        #                 zone_ids.append(zone_id)
        #                 break
        accept_zone_id = str(self.get_zone_id_vrf(self.red_segment, self.accept_zone))
        deny_zone_id = str(self.get_zone_id_vrf(self.red_segment, self.deny_zone))
        red_segment_id = self.get_segment_id(self.red_segment)
        self.step.genInfo("Creting lan side sub interfaces on ECVA/B")
        self.configureSubInterfaceFromAppliancev6(sp=self.sps[0],json_data=self.app1_deployment, interface_name="lan0",
                                                  vlan_ip=(lab_credentials.get('ip6_0190')), vlan_id=100, zone_id=accept_zone_id,
                                                  vrf_id=red_segment_id)
        self.configureSubInterfaceFromAppliancev6(sp=self.sps[1],json_data=self.app2_deployment, interface_name="lan0",
                                                  vlan_ip=(lab_credentials.get('ip6_0196')), vlan_id=200, zone_id=accept_zone_id,
                                                  vrf_id=red_segment_id)
        time.sleep(60)
        self.step.genInfo("send traffic and verfiy the intra zone traffic btw ecva/ecvb")
        self.sendallIPv6Traffic(src=self.tgs[0], dst=self.tgs[1], tcp_ports=self.ports[:1],src_ip=self.flow_ips[0], dst_ip=self.flow_ips[1],
                            udp_ports=self.ports[-1:])
        time.sleep(30)
        self.verfiy_inter_zone_flow_accepted(src_ip=self.flow_ips[0], dst_ip=self.flow_ips[1])

        self.abortv6Traffic()
        self.resetFlows(spsessions=self.spsessions)
        time.sleep(30)

        self.step.genInfo("apply deny zone to ECVB lan interfaces")
        #self.spsessions[0].execute("system router rtr1 ip <redacted-ip> zone %s" % zone_ids[1])
        self.spsessions[1].execute(("system router rtr1 ip " + lab_credentials.get('ip6_0196') + " zone %s") % deny_zone_id)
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


    def tearDown(self):
        try:
            self.step.genInfo("Restore Default config on ECVA/B")
            appliancePostBySp(RestURL.DEPLOYMENT, self.deep_app1_deployment, self.sps[0])
            appliancePostBySp(RestURL.DEPLOYMENT, self.deep_app2_deployment, self.sps[1])
            self.abortv6Traffic()
            self.resetFlows(spsessions=self.spsessions)
            self.removeBIO()
            self.remove_zones()
            self.removeVlanOnTGS()
            time.sleep(90)
            list(map(lambda x: x.close(), self.spsessions))
        except Exception as e:
            self.step.genWarning("Exception: %s" % e)
       
