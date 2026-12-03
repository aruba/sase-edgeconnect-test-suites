import lab_credentials
import pytest
import time

from api.common.apmgm_dependency import *
from api.common.temp_dependency import *
# from templates.vxoa.system_vrf_zone_datapath_temp import SystemVrfZoneDatapathTemp
from templates.vxoa.system_vrf_packet_flow_temp import SystemVrfPacketFlowTemp

pytestmark = [
    pytest.mark.test_seg_disable_with_old_zbf,
    pytest.mark.pf_seg_dis_old_zbf_w2l,
    pytest.mark.test_tc27_w2l_traffic_over_3rd_party_tunnel_ext_sub_local_breakout_hairpin2
]
class TestTc27W2LTrafficOver3rdPartyTunExtSubLocalBreakoutHairpin2(SystemVrfPacketFlowTemp, TestCase):
    """
    VXOA-68983: Send the packet through 3rd party tunnel and make sure that there is no route found on lan interface.
    Configure the subnet as external subnet and make sure that the packet is sent out on wan tunnel through local breakout if the zone is permitted.
    Verify that the flow is hairpin2 flow.
    Testplan tc no: 30
    Test steps:
    1. Create IPSec tunnel(IPSEC_VR4) between vr4-g1 and ecvc-wan2 on VR and ecvc
    2. Verify the IPSec tunnel(IPSEC_VR4) is up
    3. Create a VTI interface(vti41) between vr4-g1 and ecvc-wan2 on VR and ecvc
    4. Verify the VTI interface(vti41) is up
    5. Configure loop back interface on VR4
    6. Add static route pointing to VTI interface for tga2
    7. Configure iBGP between VR4 and ecvc-wan0 and verify it
    8. Add trust zone to lan0 interface and untrust zone to BIO.
    9. Update interface and default firewall mode for all interface on ecvc
    10. Add default route pointing to VR4-G2 on VR4
    11. Add default static route pointing to internet intf on ecvc
    12. Add security policy to permit from untrust to default zone traffic
    13. Verify the ping traffic from tgc2 to tga1, it should be hairpin2 flow
    14. Revert testcase specific config in the after method
    Category/group: test_seg_disable_with_old_zbf, pf_seg_dis_old_zbf_w2l
    Supported VXOA version: 9.0.x
    author: mhavda
    Feature: Packet flow - 9.0 segmentation disable with old ZBF
    """

    def init(self):
        self.interfaces_sp4 = [self.apply_vrf_interface1]  # lan0
        self.all_interfaces_sp4 = [self.dep_interfaces[3], self.dep_interfaces[0], self.dep_interfaces[1],
                                   self.dep_interfaces[2]]
        self.ecvc_ints_ip = [self.tb_params['ecvc-lan0'], self.tb_params['ecvc-wan0'], self.tb_params['ecvc-wan1'],
                             self.tb_params['ecvc-wan2']]
        self.zones = [self.trust_zone]
        self.ecvc_fwmodes = [self.dep_fwmodes[2], self.dep_fwmodes[3], self.dep_fwmodes[1], self.dep_fwmodes[0]]
        self.ecvc_labels = [self.dep_labels[3], self.dep_labels[0], self.dep_labels[1], self.dep_labels[3]]
        self.vr_names = ['autors-VR4']
        self.pt_tun_name = "tunnel1"
        self.ipsec_tun_name = "IPSEC_VR4"
        self.vti_int_name = self.vti_interface[2]
        self.tgc2_eth1_subnet = '.'.join(self.tb_params['tgc2-eth1'].split(".")[:3]) + ".0/24"
        self.static_route = (lab_credentials.get('ip_2468'))
        self.tgc2_sess = createSpecificTgInfos([self.traffic_dst4], 'full')

    def test_tc27_w2l_traffic_over_3rd_party_tunnel_ext_sub_local_breakout_hairpin2(self):
        self.configCryptoVR(vr_session=self.vrs[0]['vr_sess'], local_ip=self.VR4_G1, remote_ip=self.ecvc_wan2,
                            key=self.ipsec_password, isakmp_profile="ecvc")

        self.configIpsecTunnelVR(vr_session=self.vrs[0]['vr_sess'], tunnel_name=self.pt_tun_name,
                                 tunnel_ip=self.vti_ip_vr[2], local_ip=self.VR4_G1, remote_ip=self.ecvc_wan2)
        self.createIpsecTunnelCLI(self.allspsessions[3], tunnel_name=self.ipsec_tun_name, s_ip=self.ecvc_wan2,
                                  d_ip=self.VR4_G1, key=self.ipsec_password)
        self.verifyIpsecTunnelUp(self.allspsessions[3], tunnel=self.ipsec_tun_name)

        self.createVTI(sp=self.sp4, vtidata=None, vti_name=self.vti_int_name, tunnel_name=self.ipsec_tun_name,
                       vti_ip=self.vti_ip_appliance[2], mask=24, side="wan", zone_id=self.untrust_zone_id, label="")
        self.verifyVTIInterface(self.allspsessions[3], vti_interface=self.vti_int_name,
                                ip_address=self.vti_ip_appliance[2])

        self.configVRDisablePaging(self.vrs[0]["vr_sess"])
        self.config_Loopback_VR(self.vrs[0]["vr_sess"])
        self.create_static_route(self.sp4, subnet=self.static_route+"/32", nhop=self.tb_params['VR4-G1'],
                                 interface=self.vti_int_name)

        self.configBGPVR(self.vrs[0]['vr_sess'], neighbor=self.vti_ip_appliance[2], asn=100, remote_asn=100)
        self.configBGPAppliance(self.allspsessions[3], router_id=self.vti_ip_appliance[2], neighbor=self.static_route, asn=100,
                                remote_asn=100, vti_interface=self.vti_int_name)
        self.step.genStep("Check BGP peer state, local IP vti interface IP {}".format(self.vti_ip_appliance[2]))
        self.verifyBgpSession(self.allspsessions[3], vti_ip=self.vti_ip_appliance[2], status="Established")


        self.update_deployment_profile(sp=self.sp4, all_update=False, zone_update=True, interfaces=self.interfaces_sp4,
                                       zones=[self.zones[0]])
        self.update_deployment_profile(sp=self.sp4, all_update=False, ip_update=True, label_update=True,
                                       fwmode_update=True, ips=self.ecvc_ints_ip, interfaces=self.all_interfaces_sp4,
                                       labels=self.ecvc_labels, fwmodes=self.ecvc_fwmodes)
        data = {
            "name": self.BIO1,
            "topology": {"topologyType": 1, "hubs": [], "useRegions": False, "externalHubs": []},
            'zoneId': self.untrust_zone_id,
            'overlayFallbackOption': '1',
            'match': {
                "overlayAcl": "{\"data\":{\"Overlay_Catchall\":{\"entry\":{\"1000\":{\"permit\":true,\"comment\":\"\"}}}},\"options\":{\"merge\":true,\"delDependent\":true}}"},
            "wanPorts": {"primary": [self.MPLS1], "backup": [], "multiCrossConnect": {}, "secondary": []},
            "internetPolicy": {"policyList": ["local_breakout", "backhaul_via_overlay"],
                               "localBreakout": {"primary": [self.INET1], "backup": []}}
        }
        self.createBIO(BIOdetail=data)
        self.applyBIO(sps=[self.sp1, self.sp4])
        self.tgc2_sess[0]['tgsess'].execute("ip route add default via {} dev eth1".format(self.tb_params['VR4-G2']))
        self.create_static_route(self.sp4, subnet=("0.0.0.0/0"), nhop=self.internet_ip,
                                 interface=self.dep_interfaces[1])
        self.addSecurityPolicy(self.sp4, src_zone=self.untrust_zone, dst_zone='Default', action="allow", priority='10')

        self.step.genStep("Verify that traffic flows after adding security policy")
        time.sleep(30)
        self.sendallTraffic(src=self.traffic_dst4, dst=self.traffic_src1, src_ip=self.flow_dst_ip4,
                            dst_ip=self.external_ip, ping=True, tcp_ports=[], udp_ports=[])
        time.sleep(10)
        src_zone = "{} ({})".format(self.untrust_zone, self.untrust_zone_id)
        dst_zone = "{} ({})".format('Default', '0')
        map_name = "{} to Default ({}_0)".format(self.untrust_zone, self.untrust_zone_id)
        expected_flow_details_sp1 = [
            {'section': 'General', 'sub_section': 'Security', 'flow_field': 'Action', 'value': 'Allow'},
            {'section': 'General', 'sub_section': 'Security', 'flow_field': 'Reason', 'value': 'Checked by hairpin flow'},
            {'section': 'General', 'sub_section': 'Security', 'flow_field': 'Source Zone', 'value': src_zone},
            {'section': 'General', 'sub_section': 'Security', 'flow_field': 'Dest Zone', 'value': dst_zone},
            {'section': 'General', 'sub_section': 'Route', 'flow_field': 'Map Name', 'value': 'map1'},
            {'section': 'General', 'sub_section': 'Route', 'flow_field': 'Priority in Map (ACL)',
             'value': '{} (ACL: {})'.format(self.def_route_map_prio, self.def_acl_prio)},
            {'section': 'General', 'sub_section': 'Route', 'flow_field': 'Overlay', 'value': self.Catchall},
            {'section': 'General', 'sub_section': 'Route', 'flow_field': 'Tx Action', 'value': self.ipsec_tun_name},
            {'section': 'General', 'sub_section': 'Route', 'flow_field': 'Rx Action', 'value': self.ipsec_tun_name},
            {'section': 'General', 'sub_section': 'Route', 'flow_field': 'Ingress interface', 'value': 'wan2'},
            {'section': 'General', 'sub_section': 'Route', 'flow_field': 'Egress interface', 'value': ''},
            {'section': 'General', 'sub_section': 'Route', 'flow_field': 'Protocol', 'value': 'icmp'},
            {'section': 'General', 'sub_section': 'Route', 'flow_field': 'Flow Direction', 'value': 'Inbound'},
            {'section': 'General', 'sub_section': 'Route', 'flow_field': 'WAN routing', 'value': self.ipsec_tun_name},
            {'section': 'General', 'sub_section': 'Route', 'flow_field': 'LAN routing', 'value': 'HAIRPIN1'}]
        assert_true(
            self.verifyFlowDetail(src_ip=self.flow_dst_ip4, dst_ip=self.external_ip, sp=self.sp4, port=0,
                                  multiple_details=True, expected_flow_details=expected_flow_details_sp1))
        self.flow_index = 1
        expected_flow_details_sp2 = [
            {'section': 'General', 'sub_section': 'Security', 'flow_field': 'Action', 'value': 'Allow'},
            {'section': 'General', 'sub_section': 'Security', 'flow_field': 'Reason', 'value': 'Policy'},
            {'section': 'General', 'sub_section': 'Security', 'flow_field': 'Source Zone', 'value': src_zone},
            {'section': 'General', 'sub_section': 'Security', 'flow_field': 'Dest Zone', 'value': dst_zone},
            {'section': 'General', 'sub_section': 'Security', 'flow_field': 'Map Name', 'value': map_name},
            {'section': 'General', 'sub_section': 'Security', 'flow_field': 'Priority in Map',
             'value': str(self.security_map_prio)},
            {'section': 'General', 'sub_section': 'Route', 'flow_field': 'Map Name', 'value': 'map1'},
            {'section': 'General', 'sub_section': 'Route', 'flow_field': 'Priority in Map (ACL)',
             'value': '{} (ACL: {})'.format(self.def_route_map_prio, self.def_acl_prio)},
            {'section': 'General', 'sub_section': 'Route', 'flow_field': 'Overlay', 'value': self.Catchall},
            {'section': 'General', 'sub_section': 'Route', 'flow_field': 'Tx Action', 'value': self.pt_inet1_catchall},
            {'section': 'General', 'sub_section': 'Route', 'flow_field': 'Rx Action', 'value': self.pt_inet1_catchall},
            {'section': 'General', 'sub_section': 'Route', 'flow_field': 'Ingress interface', 'value': 'wan2'},
            {'section': 'General', 'sub_section': 'Route', 'flow_field': 'Egress interface', 'value': 'wan1'},
            {'section': 'General', 'sub_section': 'Route', 'flow_field': 'Protocol', 'value': 'icmp'},
            {'section': 'General', 'sub_section': 'Route', 'flow_field': 'Flow Direction', 'value': 'Outbound'},
            {'section': 'General', 'sub_section': 'Route', 'flow_field': 'WAN routing', 'value': '{} ({},wan1)'.format(
                self.pt_inet1_catchall, self.internet_ip)},
            {'section': 'General', 'sub_section': 'Route', 'flow_field': 'LAN routing', 'value': 'HAIRPIN2'}]
        assert_true(
            self.verifyFlowDetail(src_ip=self.flow_dst_ip4, dst_ip=self.external_ip, sp=self.sp4, port=0,
                                  multiple_details=True, expected_flow_details=expected_flow_details_sp2))

    def after(self):
        self.unconfigBGPVR(self.vrs[0]['vr_sess'], asn=100)
        self.unconfigBGPAppliance(self.allspsessions[3], nbr=self.static_route)
        self.delete_static_routes(self.sp4)
        self.deleteVTI(self.sp4, self.vti_int_name)
        self.deleteIpsecTunnelCLI(self.allspsessions[3], tunnel_name=self.ipsec_tun_name)
        self.unconfig_Loopback_VR(self.vrs[0]['vr_sess'])
        self.delete_ipsec_tunnel_VR(vr_session=self.vrs[0]['vr_sess'], tunnel_name=self.pt_tun_name)
        self.delete_crypto_VR(vr_session=self.vrs[0]['vr_sess'], remote_ip=self.ecvc_wan2, key=self.ipsec_password,
                              isakmp_profile="ecvc")
        self.deleteSecurityPolicyMap(self.sp4)
        self.removeBIO()
        self.update_deployment_profile(sp=self.sp4, all_update=False, zone_update=True, interfaces=self.interfaces_sp4,
                                       zones=['Default'])
        self.tgc2_sess[0]['tgsess'].execute("ip route del default via {} dev eth1".format(self.tb_params['VR4-G2']))
