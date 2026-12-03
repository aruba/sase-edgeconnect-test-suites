import pytest
from api.common.apmgm_dependency import *
from templates.vxoa.system_vrf_packet_flow_temp import SystemVrfPacketFlowTemp

pytestmark = [
    pytest.mark.test_seg_disable_with_old_zbf,
    pytest.mark.pf_seg_dis_old_zbf_l2w_ext,
    pytest.mark.test_tc14_l2w_ext_sub_config_pref_policy_local_brekaout
]
class TestTc14L2WExtSubConfigPrefPolicyLocalBreakout(SystemVrfPacketFlowTemp, TestCase):
    """
    VXOA-68975: Add trust zone to lan interface and untrust zone to BIO. Make sure the subnet is not an internal subnet.
    Configure local breakout option as preferred policy. Permit the zone and verify that the packet is sent through passthrough wan tunnel
    Testplan tc no: 17
    Test steps:
    1. Add trust zone to lan0 interface and untrust zone to BIO.
    2. Create with internet pref policy is local breakout and apply BIO to all appliances
    5. Add static default route point to vrrp interface on tga1
    7. Add security policy to permit trust to default zone traffic to allow out of internet intf on ecvb
    8. Verify the ping traffic from tga1 to <redacted-ip> should be sucessful and breakout traffic locally
    12. Revert testcase specific config in the after method
    Category/group: test_seg_disable_with_old_zbf, pf_seg_dis_old_zbf_l2w_ext
    Supported VXOA version: 9.0.x
    author: mhavda
    Feature: Packet flow - 9.0 segmentation disable with old ZBF
    """

    def init(self):
        self.interfaces_sp1 = [self.apply_vrf_interface1]  #lan0
        self.zones = [self.trust_zone]

    def test_tc14_l2w_ext_sub_config_pref_policy_local_brekaout(self):
        self.update_deployment_profile(sp=self.sp1, all_update=False, zone_update=True, interfaces=self.interfaces_sp1,
                                       zones=[self.zones[0]])
        self.step.genStep("Create a BIO and Apply")
        BIOdetail = {'name': self.BIO1,
                     'wanPorts': {"primary": [self.MPLS1], "backup": []},
                     'boostTraffic': True,
                     'zoneId': self.untrust_zone_id,
                     'overlayFallbackOption': '1',
                     'internetPolicy': {"policyList": ["local_breakout"],
                                        "localBreakout": {"primary": [self.INET1], "backup": []}},
                     'match': {
                         "overlayAcl": "{\"data\":{\"Overlay_Catchall\":{\"entry\":{\"1000\":{\"permit\":true,\"comment\":\"\"}}}},\"options\":{\"merge\":true,\"delDependent\":true}}"}}
        self.createBIO(BIOdetail)
        self.applyBIO()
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
            {'section': 'General', 'sub_section': 'Route', 'flow_field': 'Tx Action', 'value': self.pt_inet1_catchall},
            {'section': 'General', 'sub_section': 'Route', 'flow_field': 'Rx Action', 'value': self.pt_inet1_catchall},
            {'section': 'General', 'sub_section': 'Route', 'flow_field': 'Internet flow', 'value': 'Yes'},
            {'section': 'General', 'sub_section': 'Route', 'flow_field': 'WAN routing', 'value': '{} ({},wan1)'.format(self.pt_inet1_catchall, self.internet_ip)}]

        self.step.genStep("Verify that traffic flows after adding security policy")
        time.sleep(30)
        self.sendallTraffic(src=self.traffic_src1, dst=self.traffic_dst1, src_ip=self.flow_src_ip1,
                            dst_ip=self.external_ip, ping=True, tcp_ports=[], udp_ports=[])
        assert_true(self.verifyFlowDetail(src_ip=self.flow_src_ip1, dst_ip=self.external_ip, sp=self.sp1, port=0,
                                          multiple_details=True, expected_flow_details=expected_flow_details_sp1))

    def after(self):
        self.removeBIO()
        self.deleteSecurityPolicyMap(self.sp1)
        self.update_deployment_profile(sp=self.sp1, all_update=False, zone_update=True, interfaces=self.interfaces_sp1,
                                       zones=['Default'])
        self.tgs[0]['tgsess'].execute("ip route del default via {} dev eth1".format(self.tb_params['VRRP_AB-IP']))
