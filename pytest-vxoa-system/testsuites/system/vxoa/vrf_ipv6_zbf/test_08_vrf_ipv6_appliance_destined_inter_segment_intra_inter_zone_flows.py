import pytest
import time

from api.common.apmgm_dependency import *
from templates.vxoa.system_vxoa_vrf_dhcpv6_temp import SystemVxoaVrfDHCPv6Temp
import ipaddress

pytestmark = [
    pytest.mark.systemtest_vxoa_vrf_ipv6_zbf,
    pytest.mark.test_08_vrf_ipv6_appliance_destined_inter_segment_intra_inter_zone_flows
]
class Test08VrfIpv6ApplianceDestinedInterSegmentIntraInterZoneFlows(SystemVxoaVrfDHCPv6Temp,TestCase):
    """
    VXOA-62779: TE-937 IPv6 Overlay Tunnels with Allow/Deny intra/inter ZBF, verify appliance_destined flows.
    Description: verify the ipv4 traffic between sites..
    Supported Version: <redacted-ip>+
    author: Jkumar

    steps:
        1. Create Zones.
        2.Create the Security policy to allow intra/inter zone traffic.
        3.Build overlay tunnel.
        4.Verify the TCP/UDP/ICMP traffic via ipv6 tunnel.
        5.TG -> ecvb wan0 interface.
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
                     'wanPorts': {"primary": ["1"], "backup": ["7"]},
                     'boostTraffic': True,
                     'zoneId': 0,
                     'overlayFallbackOption': '1',
                     'internetPolicy': {"policyList": ["backhaul_via_overlay"],
                                        "localBreakout": {"primary": [], "backup": []}},
                     'match': {
                         "overlayAcl": "{\"data\":{\"Overlay_Catchall\":{\"entry\":{\"1000\":{\"permit\":true,\"comment\":\"\"}}}},\"options\":{\"merge\":true,\"delDependent\":true}}"}}


        self.netpk1 = self.rest.getAppliancesNepk(self.sps[0]['name'])
        self.ports = self.drive_data["ports"]




    def test_08_vrf_ipv6_appliance_destined_inter_segment_intra_inter_zone_flows(self):
        self.step.genInfo("appliance_destined_intra_inter_zone_flows")

        self.createBIO(BIOdetail=self.BIOdetail)
        self.applyBIO(sps=self.sps)
        time.sleep(30)
        self.step.genInfo("Create zones accept and deny")
        self.create_zones()
        self.step.genInfo("Flows with Default zone")
        network = ipaddress.IPv6Network(self.tb_params['ecvb-wan0'], strict=False)
        subnet = network.network_address
        dnat_dst_ip = subnet.compressed + '0/64'
        self.addIntersegment_DNAT(src_segment=self.red_segment, dst_segment=self.default_segment, dst_ip=dnat_dst_ip)

        self.addSecurityPolicy_vrf(src_zone="Default", dst_zone="Default", src_segment=self.red_segment,
                                  dst_segment=self.default_segment, priority='14000')
        time.sleep(60)
        self.sendallIPv6Traffic(dst_type='sp',src=self.tgs[0], dst=self.sps[1], tcp_ports=self.ports[:1], src_ip=self.flow_ips[0],
                                dst_ip=self.flow_ips[3],
                                udp_ports=self.ports[-1:])
        time.sleep(30)
        self.verfiy_inter_zone_flow_accepted(src_ip=self.flow_ips[0], dst_ip=self.flow_ips[3])

        self.abortv6Traffic()
        self.resetFlows(spsessions=self.spsessions)
        time.sleep(30)

        self.step.genInfo("apply accept zone to ECVA lan0/ wan0 of ECVB interfaces")
        self.update_deployment_profile_vrf(
            sp=self.sps[0], all_update=False, zone_update=True,zones=[self.accept_zone], interfaces=["lan0"],
            vrfs=[self.red_segment])
        self.update_deployment_profile_vrf(
            sp=self.sps[1], all_update=False,zone_update=True, zones=[self.accept_zone], interfaces=["wan0"],
            vrfs=[self.default_segment])
        self.addSecurityPolicy_vrf(src_zone=self.accept_zone, dst_zone=self.accept_zone, src_segment=self.red_segment,
                                   dst_segment=self.default_segment, priority='15000')
        time.sleep(120)
        self.step.genInfo("send traffic and verfiy the intra zone traffic ")
        self.sendallIPv6Traffic(dst_type='sp',src=self.tgs[0], dst=self.sps[1], tcp_ports=self.ports[:1], src_ip=self.flow_ips[0],
                                        dst_ip=self.flow_ips[3],
                                        udp_ports=self.ports[-1:])
        time.sleep(30)
        self.verfiy_inter_zone_flow_accepted(src_ip=self.flow_ips[0], dst_ip=self.flow_ips[3])

        self.abortv6Traffic()
        self.resetFlows(spsessions=self.spsessions)
        time.sleep(30)

        self.step.genInfo("apply accept zone to sp1 lan0 interface and deny zone to sp2 wan0 interface")
        self.update_deployment_profile_vrf(
            sp=self.sps[1], all_update=False, zone_update=True, zones=[self.deny_zone], interfaces=["wan0"],
            vrfs=[self.default_segment])

        time.sleep(120)
        self.step.genInfo("send traffic and verfiy the inter zone traffic fails with default config")
        self.sendallIPv6Traffic(dst_type='sp', src=self.tgs[0], dst=self.sps[1], tcp_ports=self.ports[:1],
                                src_ip=self.flow_ips[0],
                                dst_ip=self.flow_ips[3],
                                udp_ports=self.ports[-1:])
        time.sleep(30)
        self.verify_inter_flow_denied(src_ip=self.flow_ips[0], dst_ip=self.flow_ips[3])

        self.abortv6Traffic()
        self.resetFlows(spsessions=self.spsessions)
        time.sleep(30)

        self.step.genInfo("Allow inter zone traffic by editing the sec policies")

        #self.config_to_allow_inter_zone_traffic()
        self.addSecurityPolicy_vrf(src_zone=self.accept_zone, dst_zone=self.deny_zone, src_segment=self.red_segment,
                                   dst_segment=self.default_segment, priority='16000')
        time.sleep(120)
        self.sendallIPv6Traffic(dst_type='sp', src=self.tgs[0], dst=self.sps[1], tcp_ports=self.ports[:1],
                                src_ip=self.flow_ips[0],
                                dst_ip=self.flow_ips[3],
                                udp_ports=self.ports[-1:])
        time.sleep(30)
        self.verfiy_inter_zone_flow_accepted(src_ip=self.flow_ips[0], dst_ip=self.flow_ips[3])



    def tearDown(self):
        try:
            self.abortv6Traffic()
            self.resetFlows(spsessions=self.spsessions)
            self.removeBIO()
            smap = {"data": {"map1": {}}, "options": {"merge": False, "templateApply": False}}
            list(map(lambda x: appliancePostBySp(RestURL.SECURITY_MAPS, smap, x), self.sps))
            self.remove_zones()

            list(map(lambda x: x.close(), self.spsessions))
        except Exception as e:
            self.step.genWarning("Exception: %s" % e)



