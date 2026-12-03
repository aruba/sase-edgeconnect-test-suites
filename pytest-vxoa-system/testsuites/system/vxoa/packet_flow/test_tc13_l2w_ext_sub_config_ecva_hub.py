import pytest
from api.common.apmgm_dependency import *
from templates.vxoa.system_vrf_packet_flow_temp import SystemVrfPacketFlowTemp

pytestmark = [
    pytest.mark.test_seg_disable_with_old_zbf,
    pytest.mark.pf_seg_dis_old_zbf_l2w_ext,
    pytest.mark.test_tc13_l2w_ext_sub_config_ecva_hub
]
class TestTc13L2WExtSubconfigEcvaHub(SystemVrfPacketFlowTemp, TestCase):
    """
    VXOA-68974: Add trust zone to lan interface and untrust zone to BIO. Make sure the subnet is not an internal subnet.
    Configure backhaul via overlay option as preferred policy. Route lookup does not point to peer.
    Configure appliance as hub and ‘use branch setting’ option is checked.
    Check if the route points to lan interface. Make sure packet is sent out of lan interface passthrough tunnel if zone is permitted.
    14. Check if the route points to wan interface. Make sure packet is sent out of wan interface passthrough tunnel if zone is permitted.
    15. Check if the route points to VTI interface. Make sure packet is sent out of VTI interface passthrough tunnel if zone is permitted.
    16. Check if no route found for destination subnet. Packet will go out through system generated default route through wan interface if the zone is permitted
    Testplan tc no: 13, 14, 15, 16
    Test steps:
    1. Add trust zone to lan0 interface and untrust zone to BIO.
    2. Create and apply BIO to ecva1 and ecvb with HUB(ecva1)
    3. Enable subnet sharing
    4. Add static default route point to VR1-G1 interface on ecva1
    5. Add static default route point to vrrp interface on tga1
    6. Add security policy to permit trust to default zone traffic to allow out of internet intf on ecvb
    7. Verify the ping traffic from tga1 to <redacted-ip> should be successful
    8. Abort traffic and reset the flows
    9. Delete static default route and add new static default route point to wan1 interface on ecva1
    10. Verify the ping traffic from tga1 to <redacted-ip> should be successful
    11. Abort traffic and reset the flows
    12. Delete static default route
    13. Add security policy to permit trust to untrust zone traffic to allow out of internet intf on ecvb
    14. Create IPSec tunnel(IPSEC_VR1) between vr1-g1 and ecva1-lan2 on VR and ecva1
    15. Verify the IPSec tunnel(IPSEC_VR1) is up
    16. Create a VTI interface(vti11) between vr1-g1 and ecva1-lan2 on VR and ecva1
    17. Verify the VTI interface(vti11) is up
    18. Add static route pointing to VTI interface for tga2
    19. Add static default route point to vti11 interface on ecva1
    20. Verify the ping traffic from tga1 to <redacted-ip> should be successful
    21. Delete static default route pointing to vti11 intf
    22. Add security policy to permit trust to default zone traffic to allow out of internet intf on ecva
    23. Verify the ping traffic from tga1 to <redacted-ip> should be successful
    24. Revert testcase specific config in the after method
    Category/group: test_seg_disable_with_old_zbf, pf_seg_dis_old_zbf_l2w_ext
    Supported VXOA version: 9.0.x
    author: mhavda
    Feature: Packet flow - 9.0 segmentation disable with old ZBF
    """

    def init(self):
        self.interfaces_sp1 = [self.apply_vrf_interface1]  #lan0
        self.zones = [self.trust_zone]
        self.vr_names = ['autors-VR1']
        self.pt_tun_name = "tunnel1"
        self.ipsec_tun_name = "IPSEC_VR1"
        self.vti_int_name = "vti11"
        self.tga2_eth1_subnet = '.'.join(self.tb_params['tga2-eth1'].split(".")[:3]) + ".0/24"  # self.t

    def test_tc13_l2w_ext_sub_config_ecva_hub(self):
        self.update_deployment_profile(sp=self.sp1, all_update=False, zone_update=True, interfaces=self.interfaces_sp1,
                                       zones=[self.zones[0]])
        self.step.genStep("Create a BIO and Apply")
        data = {
            "name": self.BIO1,
            "topology": {"topologyType": 2, "hubs": [], "useRegions": False, "externalHubs": []},
            'zoneId': self.untrust_zone_id,
            'overlayFallbackOption': '1',
            'match': {
                "overlayAcl": "{\"data\":{\"Overlay_Catchall\":{\"entry\":{\"1000\":{\"permit\":true,\"comment\":\"\"}}}},\"options\":{\"merge\":true,\"delDependent\":true}}"},
            "wanPorts": {"primary": [self.MPLS1, self.INET1], "backup": [], "multiCrossConnect": {}, "secondary": []},
            "internetPolicy": {"policyList": ["backhaul_via_overlay"],
                               "localBreakout": {"primary": [], "backup": []}}
        }
        self.createBIO(BIOdetail=data)
        self.applyOverlayWithHub(sps=[self.sp1, self.sp3], bio=self.BIO1, hub_nepk=self.nepk1)
        data1 = {"prefix": {("0.0.0.0/0"): {"nhop": {self.tb_params['VR1-G1']: {"interface": {self.dep_interfaces[5]: {"dir": "ANY", "metric": 50}}}}}}}
        self.addSubnets(self.sp1, data=data1)
        self.tgs[0]['tgsess'].execute("ip route add default via {} dev eth1".format(self.tb_params['VRRP_AB-IP']))
        self.addSecurityPolicy(self.sp1, src_zone=self.trust_zone, dst_zone='Default', action="allow", priority='10')
        src_zone = self.trust_zone + " (" + str(self.trust_zone_id) + ")"
        dst_zone = "Default (0)"
        map_name = self.trust_zone + " to Default" + " (" + str(self.trust_zone_id) + "_0" + ")"
        expected_flow_details_sp1 = [
            {'section': 'General', 'sub_section': 'Security', 'flow_field': 'Action', 'value': 'Allow'},
            {'section': 'General', 'sub_section': 'Security', 'flow_field': 'Reason', 'value': 'Policy'},
            {'section': 'General', 'sub_section': 'Security', 'flow_field': 'Source Zone', 'value': src_zone},
            {'section': 'General', 'sub_section': 'Security', 'flow_field': 'Dest Zone', 'value': dst_zone},
            {'section': 'General', 'sub_section': 'Security', 'flow_field': 'Map Name', 'value': map_name},
            {'section': 'General', 'sub_section': 'Security', 'flow_field': 'Priority in Map', 'value': str(self.security_map_prio)},
            {'section': 'General', 'sub_section': 'Route', 'flow_field': 'Map Name', 'value': 'map1'},
            {'section': 'General', 'sub_section': 'Route', 'flow_field': 'Priority in Map (ACL)', 'value': '{} (ACL: {})'.format(self.def_route_map_prio, self.def_acl_prio)},
            {'section': 'General', 'sub_section': 'Route', 'flow_field': 'Overlay', 'value': self.Catchall},
            {'section': 'General', 'sub_section': 'Route', 'flow_field': 'Tx Action', 'value': 'pass-through-unshaped'},
            {'section': 'General', 'sub_section': 'Route', 'flow_field': 'Rx Action', 'value': 'None'},
            {'section': 'General', 'sub_section': 'Route', 'flow_field': 'Internet flow', 'value': 'Yes'},
            {'section': 'General', 'sub_section': 'Route', 'flow_field': 'WAN routing', 'value': 'pass-through-unshaped ({},lan2)'.format(self.tb_params['VR1-G1'])}]

        self.step.genStep("Verify that traffic flows after adding security policy")
        time.sleep(30)
        self.sendallTraffic(src=self.traffic_src1, dst=self.traffic_dst1, src_ip=self.flow_src_ip1,
                            dst_ip=self.external_ip, ping=True, tcp_ports=[], udp_ports=[])
        assert_true(self.verifyFlowDetail(src_ip=self.flow_src_ip1, dst_ip=self.external_ip, sp=self.sp1, port=0,
                                          multiple_details=True, expected_flow_details=expected_flow_details_sp1))
        self.abortTraffic()
        self.resetFlows()
        data = [("no subnet 0.0.0.0/0  segment Default nexthop {} interface lan2").format(self.tb_params['VR1-G1'])]
        self.delSubnets(self.allspsessions[2], data=data)

        data1 = {"prefix": {("0.0.0.0/0"): {
            "nhop": {self.internet_ip: {"interface": {self.dep_interfaces[1]: {"dir": "ANY", "metric": 50}}}}}}}
        self.addSubnets(self.sp1, data=data1)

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
            {'section': 'General', 'sub_section': 'Route', 'flow_field': 'Internet flow', 'value': 'Yes'},
            {'section': 'General', 'sub_section': 'Route', 'flow_field': 'WAN routing',
             'value': '{} ({},wan1)'.format(self.pt_inet1_catchall, self.internet_ip)}]

        self.step.genStep("Verify that traffic flows after adding security policy")
        time.sleep(30)
        self.sendallTraffic(src=self.traffic_src1, dst=self.traffic_dst1, src_ip=self.flow_src_ip1,
                            dst_ip=self.external_ip, ping=True, tcp_ports=[], udp_ports=[])
        assert_true(self.verifyFlowDetail(src_ip=self.flow_src_ip1, dst_ip=self.external_ip, sp=self.sp1, port=0,
                                          multiple_details=True, expected_flow_details=expected_flow_details_sp2))

        self.abortTraffic()
        self.resetFlows()
        data = [("no subnet 0.0.0.0/0  segment Default nexthop {} interface wan1").format(self.internet_ip)]
        self.delSubnets(self.allspsessions[2], data=data)

        self.addSecurityPolicy(self.sp1, src_zone=self.trust_zone, dst_zone=self.untrust_zone, action="allow",
                               priority='10')

        self.step.genStep("############ Configuring Crypto for ipsec tunnel on VR1 ############")
        self.configCryptoVR(vr_session=self.vrs[0]['vr_sess'], local_ip=self.VR1_G1, remote_ip=self.ecva1_lan2,
                            key=self.ipsec_password, isakmp_profile="ecva1")
        self.step.genStep("############ Configuring IPSEC_VR1 tunnel on VR1 ############")
        self.configIpsecTunnelVR(vr_session=self.vrs[0]['vr_sess'], tunnel_name=self.pt_tun_name,
                                 tunnel_ip=self.vti_ip_vr[0], local_ip=self.VR1_G1, remote_ip=self.ecva1_lan2)

        self.step.genStep("############ Configuring IPSEC_VR1 on ECVA1 ############")
        self.createIpsecTunnelCLI(self.allspsessions[0], tunnel_name=self.ipsec_tun_name, s_ip=self.ecva1_lan2,
                                  d_ip=self.VR1_G1, key=self.ipsec_password)
        self.verifyIpsecTunnelUp(self.allspsessions[0], tunnel=self.ipsec_tun_name)

        self.step.genStep("############ Configuring VTI11 on ECVA1 ############")
        self.createVTI(sp=self.sp1, vtidata=None, vti_name=self.vti_int_name, tunnel_name=self.ipsec_tun_name,
                       vti_ip=self.vti_ip_appliance[0],
                       mask=24, side="lan", zone_id=self.untrust_zone_id, label="")
        self.create_static_route(self.sp1, subnet=self.tga2_eth1_subnet, interface=self.vti_int_name)
        time.sleep(25)
        self.step.genStep("######### Verifing VTI11 on ECVA #########")
        self.verifyVTIInterface(self.allspsessions[0], vti_interface=self.vti_int_name,
                                ip_address=self.vti_ip_appliance[0])
        data2 = {"prefix": {("0.0.0.0/0"): {
            "nhop": {self.vti_ip_appliance[0]: {"interface": {"vti11": {"dir": "ANY", "metric": 50}}}}}}}
        self.addSubnets(self.sp1, data=data2)

        src_zone = self.trust_zone + " (" + str(self.trust_zone_id) + ")"
        dst_zone = self.untrust_zone + " (" + str(self.untrust_zone_id) + ")"
        map_name = self.trust_zone + " to " + self.untrust_zone + " (" + str(self.trust_zone_id) + "_" + str(
            self.untrust_zone_id) + ")"
        expected_flow_details_sp3 = [
            {'section': 'General', 'sub_section': 'Security', 'flow_field': 'Action', 'value': 'Allow'},
            {'section': 'General', 'sub_section': 'Security', 'flow_field': 'Reason', 'value': 'Policy'},
            {'section': 'General', 'sub_section': 'Security', 'flow_field': 'Source Zone', 'value': src_zone},
            {'section': 'General', 'sub_section': 'Security', 'flow_field': 'Dest Zone', 'value': dst_zone},
            {'section': 'General', 'sub_section': 'Security', 'flow_field': 'Map Name', 'value': map_name},
            {'section': 'General', 'sub_section': 'Security', 'flow_field': 'Priority in Map', 'value': str(self.security_map_prio)},
            {'section': 'General', 'sub_section': 'Route', 'flow_field': 'Map Name', 'value': 'map1'},
            {'section': 'General', 'sub_section': 'Route', 'flow_field': 'Priority in Map (ACL)',
             'value': '{} (ACL: {})'.format(self.def_route_map_prio, self.def_acl_prio)},
            {'section': 'General', 'sub_section': 'Route', 'flow_field': 'Overlay', 'value': self.Catchall},
            {'section': 'General', 'sub_section': 'Route', 'flow_field': 'Configured Tx Action', 'value': self.ipsec_tun_name},
            {'section': 'General', 'sub_section': 'Route', 'flow_field': 'Tx Action', 'value': self.ipsec_tun_name},
            {'section': 'General', 'sub_section': 'Route', 'flow_field': 'Rx Action', 'value': "None"},
            {'section': 'General', 'sub_section': 'Route', 'flow_field': 'Internet flow', 'value': 'Yes'},
            {'section': 'General', 'sub_section': 'Route', 'flow_field': 'WAN routing', 'value': self.ipsec_tun_name}]

        self.step.genStep("Verify that traffic flows after adding security policy")
        time.sleep(30)
        self.sendallTraffic(src=self.traffic_src1, dst=self.traffic_dst1, src_ip=self.flow_src_ip1,
                            dst_ip=self.external_ip, ping=True, tcp_ports=[], udp_ports=[])
        assert_true(self.verifyFlowDetail(src_ip=self.flow_src_ip1, dst_ip=self.external_ip, sp=self.sp1, port=0,
                                          multiple_details=True, expected_flow_details=expected_flow_details_sp3))

        self.abortTraffic()
        self.resetFlows()
        data = [("no subnet 0.0.0.0/0 segment Default nexthop {} interface vti11").format(self.vti_ip_appliance[0])]
        self.delSubnets(self.allspsessions[0], data=data)
        self.addSecurityPolicy(self.sp1, src_zone=self.trust_zone, dst_zone="Default", action="allow",
                               priority='10')

        src_zone = self.trust_zone + " (" + str(self.trust_zone_id) + ")"
        dst_zone = "Default (0)"
        map_name = self.trust_zone + " to Default" + " (" + str(self.trust_zone_id) + "_0" + ")"
        expected_flow_details_sp4 = [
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
            {'section': 'General', 'sub_section': 'Route', 'flow_field': 'Tx Action', 'value': self.pt_mpls1_catchall},
            {'section': 'General', 'sub_section': 'Route', 'flow_field': 'Rx Action', 'value': "None"},
            {'section': 'General', 'sub_section': 'Route', 'flow_field': 'Internet flow', 'value': 'Yes'},
            {'section': 'General', 'sub_section': 'Route', 'flow_field': 'WAN routing',
             'value': '{} ({},wan0)'.format(self.pt_mpls1_catchall, self.ecva_wanem_eth1)}]

        self.step.genStep("Verify that traffic flows after adding security policy")
        time.sleep(30)
        self.sendallTraffic(src=self.traffic_src1, dst=self.traffic_dst1, src_ip=self.flow_src_ip1,
                            dst_ip=self.external_ip, ping=True, tcp_ports=[], udp_ports=[])
        assert_true(self.verifyFlowDetail(src_ip=self.flow_src_ip1, dst_ip=self.external_ip, sp=self.sp1, port=0,
                                          multiple_details=True, expected_flow_details=expected_flow_details_sp4))

    def after(self):
        self.update_deployment_profile(sp=self.sp1, all_update=False, zone_update=True, interfaces=self.interfaces_sp1,
                                       zones=['Default'])
        self.removeBIO()
        self.deleteSecurityPolicyMap(self.sp1)
        self.tgs[0]['tgsess'].execute("ip route del default via {} dev eth1".format(self.tb_params['VRRP_AB-IP']))
        data = [("no subnet 0.0.0.0/0  segment Default nexthop {} interface lan2").format(self.tb_params['VR1-G1']),
                ("no subnet 0.0.0.0/0  segment Default nexthop {} interface wan1").format(self.internet_ip),
                ("no subnet 0.0.0.0/0  segment Default nexthop {} interface vti11").format(self.vti_ip_appliance[0])]
        self.delSubnets(self.allspsessions[0], data=data)
        list(map(lambda id: postGmsRestSession(GmsRestURL.APPLIANCE_NETWORKROLEANDSITE % id,
                                               {"id": id, "networkRole": 0}), self.nepks))
        self.delete_static_routes(self.sp1)
        self.deleteVTI(self.sp1, self.vti_int_name)
        self.deleteIpsecTunnelCLI(self.allspsessions[0], tunnel_name=self.ipsec_tun_name)
        self.delete_ipsec_tunnel_VR(vr_session=self.vrs[0]['vr_sess'], tunnel_name=self.pt_tun_name)
        time.sleep(10)
        self.delete_crypto_VR(vr_session=self.vrs[0]['vr_sess'], remote_ip=self.ecva1_lan2, key=self.ipsec_password,
                              isakmp_profile="ecva1")
        time.sleep(10)
