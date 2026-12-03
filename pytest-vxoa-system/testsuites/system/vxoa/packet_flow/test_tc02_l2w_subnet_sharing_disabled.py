import pytest
from api.common.apmgm_dependency import *
from templates.vxoa.system_vrf_packet_flow_temp import SystemVrfPacketFlowTemp

pytestmark = [
    pytest.mark.test_seg_disable_with_old_zbf,
    pytest.mark.pf_seg_dis_old_zbf_l2w,
    pytest.mark.test_tc02_l2w_subnet_sharing_disabled
]
class TestTc02LanToWanInternalSubnetSharingDisabled(SystemVrfPacketFlowTemp, TestCase):
    """
    VXOA-68967: Add trust zone to lan interface and untrust zone to BIO. Add destination subnet to internal subnet table.
        Disable subnet sharing. Verify that the packet is not sent to peer and instead it tries to find the best route over local interface.
        When the route points the packet through wan interface, make sure that the lan to wan zone is permitted.
        Verify that the packet goes out through overlay tunnel of wan interface. If the lan to wan zone is deny, verify that the packet is dropped.
    Testplan tc no: 3
    Test steps:
    1. Add trust zone to lan0 interface of ecva1 and untrust zone to BIO.
    2. Add destination subnet to internal subnet table.
    3. Disable subnet sharing
    4. Add security policy to permit trust to untrust zone traffic for the destination subnet.
    5. Add security policy to permit untrust to default zone traffic to complete the return flow.
    6. Add static default subnet point to mgmt ip on ecva1
    7. Verify the ping traffic from tga1 to tgb1 should be successful
    8. Add security policy to deny trust to default zone traffic for the destination subnet.
    9. Verify the ping traffic from tga1 to tgb1 should be drop
    10. Revert testcase specific config in the after method
    Category/group: test_seg_disable_with_old_zbf, pf_seg_dis_old_zbf_l2w
    Supported VXOA version: 9.0.x
    author: mhavda
    Feature: Packet flow - 9.0 segmentation disable with old ZBF
    """

    def init(self):
        self.interfaces_sp1 = [self.apply_vrf_interface1]  #lan0
        self.zones = [self.trust_zone]
        self.dst_subnet = '.'.join(self.tb_params['tgb1-eth1'].split(".")[:3]) + ".0/24"

    def test_tc02_l2w_subnet_sharing_disabled(self):
        self.update_deployment_profile(sp=self.sp1, all_update=False, zone_update=True, interfaces=self.interfaces_sp1,
                                       zones=[self.zones[0]])
        BIOdetail = {'name': self.Catchall,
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
        self.enableSubnetSharing(self.sps, add_local_lan=False, add_local_wan=False)
        self.addSecurityPolicy(self.sp1, src_zone=self.trust_zone, dst_zone="Default", action="allow", priority=self.security_map_prio)
        self.addSubnet(self.allspsessions[0], subnet=self.dst_subnet, nexthop=self.internet_ip, metric="30")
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
            {'section': 'General', 'sub_section': 'Route', 'flow_field': 'Priority in Map (ACL)',
             'value': '{} (ACL: {})'.format(self.def_route_map_prio, self.def_acl_prio)},
            {'section': 'General', 'sub_section': 'Route', 'flow_field': 'Overlay', 'value': self.Catchall},
            {'section': 'General', 'sub_section': 'Route', 'flow_field': 'Tx Action', 'value': self.pt_inet1_catchall},
            {'section': 'General', 'sub_section': 'Route', 'flow_field': 'Rx Action', 'value': "None"}]
        self.step.genStep("Verify that traffic flows after adding security policy")
        time.sleep(10)
        self.sendallTraffic(src=self.traffic_src1, dst=self.traffic_dst1, src_ip=self.flow_src_ip1,
                            dst_ip=self.flow_dst_ip1, ping=True, tcp_ports=[], udp_ports=[])
        time.sleep(20)
        assert_true(self.verifyFlowDetail(src_ip=self.flow_src_ip1, dst_ip=self.flow_dst_ip1, sp=self.sp1, port=0,
                                          multiple_details=True, expected_flow_details=expected_flow_details_sp1))

        self.abortTraffic()
        self.resetFlows()
        self.addSecurityPolicy(self.sp1, src_zone=self.trust_zone, dst_zone="Default", action="deny", priority=self.security_map_prio)
        time.sleep(60)
        self.step.genStep("Verify that traffic flows after adding security policy")
        expected_flow_details_sp3 = [
            {'section': 'General', 'sub_section': 'Security', 'flow_field': 'Action', 'value': 'Deny'},
            {'section': 'General', 'sub_section': 'Security', 'flow_field': 'Reason', 'value': 'Policy'},
            {'section': 'General', 'sub_section': 'Security', 'flow_field': 'Source Zone', 'value': src_zone},
            {'section': 'General', 'sub_section': 'Security', 'flow_field': 'Dest Zone', 'value': dst_zone},
            {'section': 'General', 'sub_section': 'Security', 'flow_field': 'Map Name', 'value': map_name},
            {'section': 'General', 'sub_section': 'Security', 'flow_field': 'Priority in Map',
             'value': str(self.security_map_prio)},
            {'section': 'General', 'sub_section': 'Route', 'flow_field': 'Map Name', 'value': 'map1'},
            {'section': 'General', 'sub_section': 'Route', 'flow_field': 'Priority in Map (ACL)',
             'value': '{} (ACL: {})'.format(self.def_route_map_prio, self.def_acl_prio)},
            {'section': 'General', 'sub_section': 'Route', 'flow_field': 'Tx Action', 'value': self.pt_inet1_catchall},
            {'section': 'General', 'sub_section': 'Route', 'flow_field': 'Rx Action', 'value': "None"}]
        self.sendallTraffic(src=self.traffic_src1, dst=self.traffic_dst1, src_ip=self.flow_src_ip1,
                            dst_ip=self.flow_dst_ip1, ping=True, tcp_ports=[], udp_ports=[])
        time.sleep(10)
        assert_true(self.verifyFlowDetail(src_ip=self.flow_src_ip1, dst_ip=self.flow_dst_ip1, sp=self.sp1, port=0,
                                          multiple_details=True, expected_flow_details=expected_flow_details_sp3))

    def after(self):
        self.deleteSecurityPolicyMap(self.sp1)
        self.deleteSecurityPolicyMap(self.sp3)
        self.delSubnet(self.allspsessions[0], subnet=self.dst_subnet, nexthop=self.tb_params['ecva1-wan1'], metric="30")
        self.removeBIO()
        self.update_deployment_profile(sp=self.sp1, all_update=False, zone_update=True, interfaces=self.interfaces_sp1,
                                       zones=['Default'])
        self.enableSubnetSharing(self.sps, add_local_lan=True, add_local_wan=True)
