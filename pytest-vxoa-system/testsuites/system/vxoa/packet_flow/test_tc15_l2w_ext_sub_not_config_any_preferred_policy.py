import pytest
from api.common.apmgm_dependency import *
from templates.vxoa.system_vrf_packet_flow_temp import SystemVrfPacketFlowTemp

pytestmark = [
    pytest.mark.test_seg_disable_with_old_zbf,
    pytest.mark.pf_seg_dis_old_zbf_l2w_ext,
    pytest.mark.test_tc15_l2w_ext_sub_not_config_any_preferred_policy
]
class TestTc15L2WExtSubNotConfigPreferredPolicy(SystemVrfPacketFlowTemp, TestCase):
    """
    VXOA-68976: Add trust zone to lan interface and untrust zone to BIO. Make sure the subnet is not an internal subnet.
    Do not configure any preferred policy and verify that the packet is dropped
    Testplan tc no: 19
    Test steps:
    1. Add trust zone to lan0 interface and untrust zone to BIO.
    2. Create BIO with no internet pref policy and apply BIO to all appliances
    3. Add static default route point to vrrp interface on tga1
    4. Verify the ping traffic from tga1 to <redacted-ip> should be policy drop
    5. Revert testcase specific config in the after method
    Category/group: test_seg_disable_with_old_zbf, pf_seg_dis_old_zbf_l2w_ext
    Supported VXOA version: 9.0.x
    author: mhavda
    Feature: Packet flow - 9.0 segmentation disable with old ZBF
    """

    def init(self):
        self.interfaces_sp1 = [self.apply_vrf_interface1]  #lan0
        self.zones = [self.trust_zone]

    def test_tc15_l2w_ext_sub_not_config_any_preferred_policy(self):
        self.update_deployment_profile(sp=self.sp1, all_update=False, zone_update=True, interfaces=self.interfaces_sp1,
                                       zones=[self.zones[0]])
        self.step.genStep("Create a BIO and Apply")
        BIOdetail = {'name': self.BIO1,
                     'wanPorts': {"primary": [self.MPLS1], "backup": []},
                     'boostTraffic': True,
                     'zoneId': self.untrust_zone_id,
                     'overlayFallbackOption': '1',
                     'internetPolicy': {"policyList": []},
                     'match': {
                         "overlayAcl": "{\"data\":{\"Overlay_Catchall\":{\"entry\":{\"1000\":{\"permit\":true,\"comment\":\"\"}}}},\"options\":{\"merge\":true,\"delDependent\":true}}"}}
        self.createBIO(BIOdetail)
        self.applyBIO()
        self.tgs[0]['tgsess'].execute("ip route add default via {} dev eth1".format(self.tb_params['VRRP_AB-IP']))
        expected_flow_details_sp1 = [
            {'section': 'General', 'sub_section': 'Route', 'flow_field': 'Map Name', 'value': 'map1'},
            {'section': 'General', 'sub_section': 'Route', 'flow_field': 'Priority in Map (ACL)', 'value': '{} (ACL: {})'.format(self.def_route_map_prio, self.def_acl_prio)},
            {'section': 'General', 'sub_section': 'Route', 'flow_field': 'Overlay', 'value': self.Catchall},
            {'section': 'General', 'sub_section': 'Route', 'flow_field': 'Configured Tx Action', 'value': 'Policy Drop'},
            {'section': 'General', 'sub_section': 'Route', 'flow_field': 'Tx Action', 'value': 'Policy Drop'},
            {'section': 'General', 'sub_section': 'Route', 'flow_field': 'Rx Action', 'value': 'None'},
            {'section': 'General', 'sub_section': 'Route', 'flow_field': 'Tx Reason', 'value': 'Drop action hit in Preferred Policy Order'},
            {'section': 'General', 'sub_section': 'Route', 'flow_field': 'Internet flow', 'value': 'Yes'},
            {'section': 'General', 'sub_section': 'Route', 'flow_field': 'WAN routing', 'value': 'Policy Drop'}]

        self.step.genStep("Verify that traffic flows after adding security policy")
        time.sleep(30)
        self.sendallTraffic(src=self.traffic_src1, dst=self.traffic_dst1, src_ip=self.flow_src_ip1,
                            dst_ip=self.external_ip, ping=True, tcp_ports=[], udp_ports=[])
        assert_true(self.verifyFlowDetail(src_ip=self.flow_src_ip1, dst_ip=self.external_ip, sp=self.sp1, port=0,
                                          multiple_details=True, expected_flow_details=expected_flow_details_sp1))

    def after(self):
        self.update_deployment_profile(sp=self.sp1, all_update=False, zone_update=True, interfaces=self.interfaces_sp1,
                                       zones=['Default'])
        self.removeBIO()
        self.tgs[0]['tgsess'].execute("ip route del default via {} dev eth1".format(self.tb_params['VRRP_AB-IP']))
