import pytest
import time

from api.common.apmgm_dependency import *
from api.common.temp_dependency import *
# from templates.vxoa.system_vrf_zone_datapath_temp import SystemVrfZoneDatapathTemp
from templates.vxoa.system_vrf_packet_flow_temp import SystemVrfPacketFlowTemp

pytestmark = [
    pytest.mark.test_seg_disable_with_old_zbf,
    pytest.mark.pf_seg_dis_old_zbf_l2w_ext,
    pytest.mark.test_tc011_l2w_external_subnet
]
class TestTc11LanToWanExternalSubnet(SystemVrfPacketFlowTemp, TestCase):
    """
    VXOA-68972: Add trust zone to lan interface and untrust zone to BIO. Make sure the subnet is not an internal subnet.
    Share peer routes using subnet sharing. Configure backhaul via overlay option as preferred policy.
    Make sure route lookup shows route belongs to peer. Send packet to peer if zone is permitted else drop the packet.
    Testplan tc no: 11
    Test steps:
    1. Add trust zone to lan0 interface and untrust zone to BIO.
    2. Create and apply BIO
    3. Enable subnet sharing
    4. Add static default route point to internet interface on ecvb
    5. Add static default route point to vrrp interface on tga1
    6. Add security policy to permit trust to untrust zone traffic to complete the return flow on ecva1.
    7. Add security policy to permit untrust to default zone traffic to allow out of internet intf on ecvb
    8. Verify the ping traffic from tga1 to <redacted-ip> should be successful
    9. Abort traffic and reset the flows
    10. Deny security policy from trust to untrust zone traffic to drop at source.
    11. Verify the ping traffic from tga1 to <redacted-ip> should be denied at source
    12. Revert testcase specific config in the after method
    Category/group: test_seg_disable_with_old_zbf, pf_seg_dis_old_zbf_l2w_ext
    Supported VXOA version: 9.0.x
    author: mhavda
    Feature: Packet flow - 9.0 segmentation disable with old ZBF
    """

    def init(self):
        self.interfaces_sp1 = [self.apply_vrf_interface1]  # lan0
        self.zones = [self.trust_zone]

    def test_tc011_l2w_external_subnet(self):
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
        self.addSubnets(self.sp3)
        self.tgs[0]['tgsess'].execute("ip route add default via {} dev eth1".format(self.tb_params['VRRP_AB-IP']))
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
            {'section': 'General', 'sub_section': 'Security', 'flow_field': 'Priority in Map', 'value': str(self.security_map_prio)},
            {'section': 'General', 'sub_section': 'Route', 'flow_field': 'Map Name', 'value': 'map1'},
            {'section': 'General', 'sub_section': 'Route', 'flow_field': 'Priority in Map (ACL)', 'value': '{} (ACL: {})'.format(self.def_route_map_prio, self.def_acl_prio)},
            {'section': 'General', 'sub_section': 'Route', 'flow_field': 'Overlay', 'value': self.Catchall},
            {'section': 'General', 'sub_section': 'Route', 'flow_field': 'Tx Action', 'value': self.ol_ecvb_catchall},
            {'section': 'General', 'sub_section': 'Route', 'flow_field': 'Rx Action', 'value': self.ol_ecvb_catchall},
            {'section': 'General', 'sub_section': 'Route', 'flow_field': 'Internet flow', 'value': 'Yes'},
            {'section': 'General', 'sub_section': 'Route', 'flow_field': 'WAN routing', 'value': self.ol_ecvb_catchall},
            {'section': 'General', 'sub_section': 'Route', 'flow_field': 'LAN routing', 'value': 'lan0'}]

        src_zone = self.untrust_zone + " (" + str(self.untrust_zone_id) + ")"
        dst_zone = "Default (0)"
        map_name = self.untrust_zone + " to Default" + " (" + str(self.untrust_zone_id) + "_0" + ")"
        expected_flow_details_sp2_hp1 = [
            {'section': 'General', 'sub_section': 'Security', 'flow_field': 'Action', 'value': 'Allow'},
            {'section': 'General', 'sub_section': 'Security', 'flow_field': 'Reason', 'value': 'Checked by hairpin flow'},
            {'section': 'General', 'sub_section': 'Security', 'flow_field': 'Source Zone', 'value': src_zone},
            {'section': 'General', 'sub_section': 'Security', 'flow_field': 'Dest Zone', 'value': dst_zone},
            {'section': 'General', 'sub_section': 'Route', 'flow_field': 'Map Name', 'value': 'Built-in Policy'},
            {'section': 'General', 'sub_section': 'Route', 'flow_field': 'Priority in Map',
             'value': 'Enforce Overlay ({})'.format(self.Catchall)},
            {'section': 'General', 'sub_section': 'Route', 'flow_field': 'Overlay', 'value': self.Catchall},
            {'section': 'General', 'sub_section': 'Route', 'flow_field': 'Tx Action', 'value': self.ol_ecva1_catchall},
            {'section': 'General', 'sub_section': 'Route', 'flow_field': 'Rx Action', 'value': self.ol_ecva1_catchall},
            {'section': 'General', 'sub_section': 'Route', 'flow_field': 'WAN routing', 'value': self.ol_ecva1_catchall},
            {'section': 'General', 'sub_section': 'Route', 'flow_field': 'LAN routing', 'value': 'HAIRPIN1'}]
        expected_flow_details_sp2_hp2 = [
            {'section': 'General', 'sub_section': 'Security', 'flow_field': 'Action', 'value': 'Allow'},
            {'section': 'General', 'sub_section': 'Security', 'flow_field': 'Reason', 'value': 'Policy'},
            {'section': 'General', 'sub_section': 'Security', 'flow_field': 'Source Zone', 'value': src_zone},
            {'section': 'General', 'sub_section': 'Security', 'flow_field': 'Dest Zone', 'value': dst_zone},
            {'section': 'General', 'sub_section': 'Security', 'flow_field': 'Map Name', 'value': map_name},
            {'section': 'General', 'sub_section': 'Security', 'flow_field': 'Priority in Map',
             'value': str(self.security_map_prio)},
            {'section': 'General', 'sub_section': 'Route', 'flow_field': 'Map Name', 'value': 'Built-in Policy'},
            {'section': 'General', 'sub_section': 'Route', 'flow_field': 'Priority in Map',
             'value': 'Enforce Overlay ({})'.format(self.Catchall)},
            {'section': 'General', 'sub_section': 'Route', 'flow_field': 'Overlay', 'value': self.Catchall},
            {'section': 'General', 'sub_section': 'Route', 'flow_field': 'Tx Action', 'value': self.pt_inet1_catchall},
            {'section': 'General', 'sub_section': 'Route', 'flow_field': 'Rx Action', 'value': self.pt_inet1_catchall},
            {'section': 'General', 'sub_section': 'Route', 'flow_field': 'Internet flow', 'value': 'Yes'},
            {'section': 'General', 'sub_section': 'Route', 'flow_field': 'WAN routing',
             'value': '{} ({},wan1)'.format(self.pt_inet1_catchall, self.internet_ip )},
            {'section': 'General', 'sub_section': 'Route', 'flow_field': 'LAN routing', 'value': 'HAIRPIN2'}]
        self.step.genStep("Verify that traffic flows after adding security policy")
        time.sleep(30)
        self.sendallTraffic(src=self.traffic_src1, dst=self.traffic_dst1, src_ip=self.flow_src_ip1,
                            dst_ip=self.external_ip, ping=True, tcp_ports=[], udp_ports=[])
        assert_true(self.verifyFlowDetail(src_ip=self.flow_src_ip1, dst_ip=self.external_ip, sp=self.sp1, port=0,
                                          multiple_details=True, expected_flow_details=expected_flow_details_sp1))
        assert_true(self.verifyFlowDetail(src_ip=self.flow_src_ip1, dst_ip=self.external_ip, sp=self.sp3, port=0,
                                          multiple_details=True, expected_flow_details=expected_flow_details_sp2_hp1))
        self.flow_index = 1
        assert_true(self.verifyFlowDetail(src_ip=self.flow_src_ip1, dst_ip=self.external_ip, sp=self.sp3, port=0,
                                          multiple_details=True, expected_flow_details=expected_flow_details_sp2_hp2))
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
                            dst_ip=self.external_ip, ping=True, tcp_ports=[], udp_ports=[])
        self.flow_index = 0
        assert_true(self.verifyFlowDetail(src_ip=self.flow_src_ip1, dst_ip=self.external_ip, sp=self.sp1, port=0,
                                          multiple_details=True, expected_flow_details=expected_flow_details_sp3))

    def after(self):
        self.update_deployment_profile(sp=self.sp1, all_update=False, zone_update=True, interfaces=self.interfaces_sp1,
                                       zones=['Default'])
        self.removeBIO()
        self.deleteSecurityPolicyMap(self.sp1)
        self.deleteSecurityPolicyMap(self.sp3)
        self.tgs[0]['tgsess'].execute("ip route del default via {} dev eth1".format(self.tb_params['VRRP_AB-IP']))
        self.delSubnets(self.allspsessions[2])
