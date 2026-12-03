import pytest
from api.common.apmgm_dependency import *
from templates.vxoa.system_vrf_packet_flow_temp import SystemVrfPacketFlowTemp

pytestmark = [
    pytest.mark.test_seg_disable_with_old_zbf,
    pytest.mark.pf_seg_dis_old_zbf_l2w,
    pytest.mark.test_tc01_l2w_traffic_with_internal_subnet
]
class TestTc01LanToWanInternalSubnet(SystemVrfPacketFlowTemp, TestCase):
    """
    VXOA-68966: Add trust zone to lan interface and untrust zone to BIO. Add destination subnet to internal subnet table.
            Share peer routes using subnet sharing. Permit trust to untrust zone traffic for the destination subnet.
            When the packet comes make sure that the route is found, and policy is permitted.
            The packet should be sent to peer
    Testplan tc no: 1, 2
    Test steps:
    1. Add trust zone to lan0 interface of ecva1 and untrust zone to BIO.
    2. Add destination subnet to internal subnet table.
    3. Share peer routes using subnet sharing.
    4. Add security policy to permit trust to untrust zone traffic for the destination subnet.
    5. Add security policy to permit untrust to default zone traffic to complete the return flow.
    6. Verify the ping traffic from tga1 to tgb1 should be successful
    7. Add security policy to deny trust to untrust zone traffic for the destination subnet.
    8. Verify the ping traffic from tga1 to tgb1 should be drop
    9. Revert testcase specific config in the after method
    Category/group: test_seg_disable_with_old_zbf, pf_seg_dis_old_zbf_l2w
    Supported VXOA version: 9.0.x
    author: mhavda
    Feature: Packet flow - 9.0 segmentation disable with old ZBF
    """

    def init(self):
        self.interfaces_sp1 = [self.apply_vrf_interface1]  #lan0
        self.zones = [self.trust_zone]

    def test_tc01_l2w_traffic_with_internal_subnet(self):
        self.update_deployment_profile(sp=self.sp1, all_update=False, zone_update=True, interfaces=self.interfaces_sp1,
                                       zones=[self.zones[0]])
        BIOdetail = {'name': "Catchall",
                     'wanPorts': {"primary": [self.MPLS1, self.INET1], "backup": []},
                     'boostTraffic': True,
                     'zoneId': self.untrust_zone_id,
                     'overlayFallbackOption': '1',
                     'internetPolicy': {"policyList": ["backhaul_via_overlay", "local_breakout"],
                                        "localBreakout": {"primary": [self.INET1], "backup": []}},
                     'match': {
                         "overlayAcl": "{\"data\":{\"Overlay_Catchall\":{\"entry\":{\"1000\":{\"permit\":true,\"comment\":\"\"}}}},\"options\":{\"merge\":true,\"delDependent\":true}}"}}
        self.createBIO(BIOdetail)
        self.applyBIO()
        self.enableSubnetSharing_vrf(self.sps)
        self.addSecurityPolicy(self.sp1, src_zone=self.trust_zone, dst_zone=self.untrust_zone, action="allow", priority='10')
        self.addSecurityPolicy(self.sp3, src_zone=self.untrust_zone, dst_zone='Default', action="allow", priority='10')

        src_zone = self.trust_zone + " (" + str(self.trust_zone_id) + ")"
        dst_zone = self.untrust_zone + " (" + str(self.untrust_zone_id) + ")"
        map_name = self.trust_zone + " to " + self.untrust_zone + " (" + str(self.trust_zone_id) + "_" + str(self.untrust_zone_id) + ")"
        expected_flow_details_sp1 = [
            {'section': 'General', 'sub_section': 'Security', 'flow_field': 'Action', 'value': 'Allow'},
            {'section': 'General', 'sub_section': 'Security', 'flow_field': 'Reason', 'value': 'Policy'},
            {'section': 'General', 'sub_section': 'Security', 'flow_field': 'Source Zone', 'value': src_zone},
            {'section': 'General', 'sub_section': 'Security', 'flow_field': 'Dest Zone', 'value': dst_zone},
            {'section': 'General', 'sub_section': 'Security', 'flow_field': 'Map Name', 'value': map_name},
            {'section': 'General', 'sub_section': 'Security', 'flow_field': 'Priority in Map',
             'value': str(self.security_map_prio)}]

        src_zone = self.untrust_zone + " (" + str(self.untrust_zone_id) + ")"
        dst_zone = "Default (0)"
        map_name = self.untrust_zone + " to Default" + " (" + str(self.untrust_zone_id) + "_0" + ")"
        expected_flow_details_sp2 = [
            {'section': 'General', 'sub_section': 'Security', 'flow_field': 'Action', 'value': 'Allow'},
            {'section': 'General', 'sub_section': 'Security', 'flow_field': 'Reason', 'value': 'Policy'},
            {'section': 'General', 'sub_section': 'Security', 'flow_field': 'Source Zone', 'value': src_zone},
            {'section': 'General', 'sub_section': 'Security', 'flow_field': 'Dest Zone', 'value': dst_zone},
            {'section': 'General', 'sub_section': 'Security', 'flow_field': 'Map Name', 'value': map_name},
            {'section': 'General', 'sub_section': 'Security', 'flow_field': 'Priority in Map',
             'value': str(self.security_map_prio)}]
        self.step.genStep("Verify that traffic flows after adding security policy")
        time.sleep(30)
        self.sendallTraffic(src=self.traffic_src1, dst=self.traffic_dst1, src_ip=self.flow_src_ip1,
                            dst_ip=self.flow_dst_ip1, ping=True, tcp_ports=[], udp_ports=[])
        assert_true(self.verifyFlowDetail(src_ip=self.flow_src_ip1, dst_ip=self.flow_dst_ip1, sp=self.sp1, port=0,
                                          multiple_details=True, expected_flow_details=expected_flow_details_sp1))
        assert_true(self.verifyFlowDetail(src_ip=self.flow_src_ip1, dst_ip=self.flow_dst_ip1, sp=self.sp3, port=0,
                                          multiple_details=True, expected_flow_details=expected_flow_details_sp2))

        self.abortTraffic()
        self.resetFlows()
        self.addSecurityPolicy(self.sp1, src_zone=self.trust_zone, dst_zone=self.untrust_zone, action="deny", priority='10')
        time.sleep(60)
        self.step.genStep("Verify that traffic flows after adding security policy")
        src_zone = self.trust_zone + " (" + str(self.trust_zone_id) + ")"
        dst_zone = self.untrust_zone + " (" + str(self.untrust_zone_id) + ")"
        map_name = self.trust_zone + " to " + self.untrust_zone + " (" + str(self.trust_zone_id) + "_" + str(
            self.untrust_zone_id) + ")"
        expected_flow_details_sp3 = [
            {'section': 'General', 'sub_section': 'Security', 'flow_field': 'Action', 'value': 'Deny'},
            {'section': 'General', 'sub_section': 'Security', 'flow_field': 'Reason', 'value': 'Policy'},
            {'section': 'General', 'sub_section': 'Security', 'flow_field': 'Source Zone', 'value': src_zone},
            {'section': 'General', 'sub_section': 'Security', 'flow_field': 'Dest Zone', 'value': dst_zone},
            {'section': 'General', 'sub_section': 'Security', 'flow_field': 'Map Name', 'value': map_name},
            {'section': 'General', 'sub_section': 'Security', 'flow_field': 'Priority in Map',
             'value': str(self.security_map_prio)}]
        self.sendallTraffic(src=self.traffic_src1, dst=self.traffic_dst1, src_ip=self.flow_src_ip1,
                            dst_ip=self.flow_dst_ip1, ping=True, tcp_ports=[], udp_ports=[])
        assert_true(self.verifyFlowDetail(src_ip=self.flow_src_ip1, dst_ip=self.flow_dst_ip1, sp=self.sp1, port=0,
                                          multiple_details=True, expected_flow_details=expected_flow_details_sp3))

    def after(self):
        self.update_deployment_profile(sp=self.sp1, all_update=False, zone_update=True, interfaces=self.interfaces_sp1,
                                       zones=['Default'])
        self.removeBIO()
        self.deleteSecurityPolicyMap(self.sp1)
        self.deleteSecurityPolicyMap(self.sp3)
