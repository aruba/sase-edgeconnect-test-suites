import pytest
from api.common.apmgm_dependency import *
from templates.vxoa.system_vrf_packet_flow_temp import SystemVrfPacketFlowTemp

pytestmark = [
    pytest.mark.test_seg_disable_with_old_zbf,
    pytest.mark.pf_seg_dis_old_zbf_l2w,
    pytest.mark.test_tc05_l2w_best_route_local_int_and_route_points_VTI_intf
]
class TestTc05LanToWanBestRouteLocalIntAndRoutePointsVtiIntf(SystemVrfPacketFlowTemp, TestCase):
    """
    VXOA-68969: Add trust zone to lan interface and untrust zone to BIO. Add destination subnet to internal subnet table.
    Disable subnet sharing. Verify that the packet is not sent to peer and instead it tries to find the best route over local interface.
    When the route points the packet through VTI interface, make sure that the lan to VTI zone is permitted.
    Verify that the packet goes out through VTI interface. If the lan to vti zone is deny, verify that the packet is dropped.
    Testplan tc no: 5
    Test steps:
    1. Create IPSec tunnel(IPSEC_VR1) between vr1-g1 and ecva1-lan2 on VR and ecva1
    2. Verify the IPSec tunnel(IPSEC_VR1) is up
    3. Create a VTI interface(vti11) between vr1-g1 and ecva1-lan2 on VR and ecva1
    4. Verify the VTI interface(vti11) is up
    5. Add static route pointing to VTI interface for tga2
    6. Add trust zone to lan0 interface and untrust zone to lan2 int of ecva1.
    7. Add security policy to permit trust to untrust zone traffic to complete the return flow.
    8. Verify the ping traffic from tga1 to tga2 should be successful
    9. Revert testcase specific config in the after method
    Category/group: test_seg_disable_with_old_zbf, pf_seg_dis_old_zbf_l2w
    Supported VXOA version: 9.0.x
    author: mhavda
    Feature: Packet flow - 9.0 segmentation disable with old ZBF
    """

    def init(self):
        self.interfaces_sp1 = [self.apply_vrf_interface1, self.apply_vrf_interface2]  #lan0, lan1
        self.zones = [self.trust_zone, self.untrust_zone]
        self.vr_names = ['autors-VR1']
        self.pt_tun_name = "tunnel1"
        self.ipsec_tun_name = "IPSEC_VR1"
        self.vti_int_name = "vti11"
        self.rx_tunnel = "Passthrough_" + self.dep_interfaces[5]          # Passthrough_lan2
        self.tga2_eth1_subnet = '.'.join(self.tb_params['tga2-eth1'].split(".")[:3]) + ".0/24"

    def test_tc05_l2w_best_route_local_int_and_route_points_VTI_intf(self):
        self.configCryptoVR(vr_session=self.vrs[0]['vr_sess'], local_ip=self.VR1_G1, remote_ip=self.ecva1_lan2,
                            key=self.ipsec_password, isakmp_profile="ecva1")
        self.configIpsecTunnelVR(vr_session=self.vrs[0]['vr_sess'], tunnel_name=self.pt_tun_name,
                                 tunnel_ip=self.vti_ip_vr[0], local_ip=self.VR1_G1, remote_ip=self.ecva1_lan2)

        self.createIpsecTunnelCLI(self.allspsessions[0], tunnel_name=self.ipsec_tun_name, s_ip=self.ecva1_lan2,
                                  d_ip=self.VR1_G1, key=self.ipsec_password)
        self.verifyIpsecTunnelUp(self.allspsessions[0], tunnel=self.ipsec_tun_name)

        self.createVTI(sp=self.sp1, vtidata=None, vti_name=self.vti_int_name, tunnel_name=self.ipsec_tun_name, vti_ip=self.vti_ip_appliance[0],
                       mask=24, side="lan", zone_id=self.untrust_zone_id, label="")
        self.create_static_route(self.sp1, subnet=self.tga2_eth1_subnet, interface=self.vti_int_name)
        time.sleep(25)
        self.verifyVTIInterface(self.allspsessions[0], vti_interface=self.vti_int_name, ip_address=self.vti_ip_appliance[0])

        self.enableSubnetSharing(self.sps, add_local_lan=False, add_local_wan=False)
        self.update_deployment_profile(sp=self.sp1, all_update=False, zone_update=True, interfaces=self.interfaces_sp1,
                                       zones=[self.trust_zone, self.untrust_zone])
        self.addSecurityPolicy(self.sp1, src_zone=self.trust_zone, dst_zone=self.untrust_zone, action="allow",
                               priority='10')
        src_zone = self.trust_zone + " (" + str(self.trust_zone_id) + ")"
        dst_zone = self.untrust_zone + " (" + str(self.untrust_zone_id) + ")"
        map_name = self.trust_zone + " to " + self.untrust_zone + " (" + str(self.trust_zone_id) + "_" + str(self.untrust_zone_id) + ")"
        expected_flow_details_sp1 = [
            {'section': 'General', 'sub_section': 'Security', 'flow_field': 'Action', 'value': 'Allow'},
            {'section': 'General', 'sub_section': 'Security', 'flow_field': 'Reason', 'value': 'Policy'},
            {'section': 'General', 'sub_section': 'Security', 'flow_field': 'Source Zone', 'value': src_zone},
            {'section': 'General', 'sub_section': 'Security', 'flow_field': 'Dest Zone', 'value': dst_zone},
            {'section': 'General', 'sub_section': 'Security', 'flow_field': 'Map Name', 'value': map_name},
            {'section': 'General', 'sub_section': 'Security', 'flow_field': 'Priority in Map', 'value': str(self.security_map_prio)},
            {'section': 'General', 'sub_section': 'Route', 'flow_field': 'Map Name', 'value': 'map1'},
            {'section': 'General', 'sub_section': 'Route', 'flow_field': 'Priority in Map', 'value': 'default'},
            {'section': 'General', 'sub_section': 'Route', 'flow_field': 'Tx Action', 'value': self.ipsec_tun_name},
            {'section': 'General', 'sub_section': 'Route', 'flow_field': 'Rx Action', 'value': self.rx_tunnel}]
        self.step.genStep("Verify that traffic flows after adding security policy")
        time.sleep(10)
        self.sendallTraffic(src=self.traffic_src1, dst=self.traffic_src2, src_ip=self.flow_src_ip1,
                            dst_ip=self.flow_src_ip2, ping=True, tcp_ports=[], udp_ports=[])
        time.sleep(20)
        assert_true(self.verifyFlowDetail(src_ip=self.flow_src_ip1, dst_ip=self.flow_src_ip2, sp=self.sp1, port=0,
                                          multiple_details=True, expected_flow_details=expected_flow_details_sp1))

    def after(self):
        self.deleteSecurityPolicyMap(self.sp1)
        self.delete_static_routes(self.sp1)
        self.deleteVTI(self.sp1, self.vti_int_name)
        self.deleteIpsecTunnelCLI(self.allspsessions[0], tunnel_name=self.ipsec_tun_name)
        self.delete_ipsec_tunnel_VR(vr_session=self.vrs[0]['vr_sess'], tunnel_name=self.pt_tun_name)
        self.delete_crypto_VR(vr_session=self.vrs[0]['vr_sess'], remote_ip=self.ecva1_lan2, key=self.ipsec_password,
                              isakmp_profile="ecva1")
        time.sleep(10)
        self.update_deployment_profile(sp=self.sp1, all_update=False, zone_update=True, interfaces=self.interfaces_sp1,
                                       zones=['Default', 'Default'])
        self.enableSubnetSharing(self.sps, add_local_lan=True, add_local_wan=True)
